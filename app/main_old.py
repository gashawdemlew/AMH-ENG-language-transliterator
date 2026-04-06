import os
import sys
import json
import asyncio
from typing import List, Dict, Any, Union
from fastapi.middleware.cors import CORSMiddleware

# Install dependencies: pip install fastapi uvicorn pydantic httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import httpx # Asynchronous HTTP requests
import uvicorn

from fidel_map_data import _FIDEL_MAP

# --- Configuration ---

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAEgRiOfpM2FbZo4rbLwokiU1UAptfcewA") 
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
LANG_AMHARIC = "Amharic"
LANG_TIGRINYA = "Tigrinya"
TARGET_SCRIPT = "Latin (English) Alphabet"

BATCH_SIZE = 200 # Define the batch size for API calls

# --- Pydantic Models for API Input/Output ---

class TransliterationRequest(BaseModel):
    """Model for a single name transliteration request."""
    name: str = Field(..., description="The single name in Fidel script (Amharic/Tigrinya) to transliterate.")
    source_lang: str = Field(LANG_AMHARIC, description="The source language (Amharic or Tigrinya). Defaults to Tigrinya.")

class BatchTransliterationRequest(BaseModel):
    """Model for a batch of names transliteration request."""
    names: List[str] = Field(..., description="A list of names in Fidel script (Amharic/Tigrinya) to transliterate.")
    source_lang: str = Field(LANG_AMHARIC, description="The source language (Amharic or Tigrinya). Defaults to Tigrinya.")

class TransliterationResponse(BaseModel):
    """Model for a single transliteration response."""
    original_name: str
    transliterated_name: str

class BatchTransliterationResponse(BaseModel):
    """Model for a batch transliteration response."""
    results: List[TransliterationResponse]
    total_processed: int
    
# --- Core Transliteration Logic ---

def _perform_local_fallback_transliteration(text: str) -> str:
    """
    Performs rule-based transliteration using the Fidel map.
    Handles capitalization and preserves non-Fidel characters like '/'.
    """
    
    # 1. Normalize text (removes redundant spaces)
    normalized_text = ' '.join(text.split())

    transcribed_words = []
    
    for word in normalized_text.split():
        romanized_word = ""
        
        # 2. Transliterate all characters. Characters not in the map (like '/') are passed through.
        for c in word:
            romanized_word += _FIDEL_MAP.get(c, c)
        
        if romanized_word:
            # 3. Apply capitalization to the first word
            if romanized_word and romanized_word[0].isalpha():
                 transcribed_words.append(romanized_word[0].upper() + romanized_word[1:])
            else:
                 transcribed_words.append(romanized_word) # Handle case where word starts with '/'
        
    result = ' '.join(transcribed_words).replace(' .', '.').replace(' ,', ',').strip()
    return result

# Simple class to wrap fallback logic for consistency
class Transliterate:
    def __init__(self, text):
        self.text = text
        
    def reverse_transliterate(self):
        return _perform_local_fallback_transliteration(self.text)


async def call_gemini_api_for_transliteration_batch(texts_to_transliterate: List[str], source_lang: str) -> List[str]:
    """
    Phonetically transcribes a batch of texts using the LLM API with structured JSON output.
    Uses httpx for async requests and implements exponential backoff.
    The LLM is instructed to perform literal transliteration, preserving the slash (/).
    """
    
    if not GEMINI_API_KEY:
        print("   [WARNING] API Key Missing. Using local fallback for this batch...")
        return [Transliterate(t).reverse_transliterate() for t in texts_to_transliterate]

    headers = {'Content-Type': 'application/json'}
    
    system_prompt = (
        f"You are a professional transliterator. Your task is to receive a list of {source_lang} texts (in Fidel/Ge'ez script), "
        f"process them, and return ONLY a JSON array of strings containing the phonetic transcription of each text in the {TARGET_SCRIPT}. "
        f"Perform standard phonetic transliteration. If a compound name uses a slash (e.g., 'ገ/እግዚኣብሄር'), preserve the slash in the output "
        f"to separate the transliterated parts (e.g., 'Ge/egziabher'). "
        f"Do not translate, and do not add any explanation or text outside of the JSON array. "
        f"The Romanized spelling must strictly adhere to standard conventional forms used for Ethiopian and Eritrean names and places (e.g., 'ts' for ፀ or ጸ, 'ch' for ቸ). "
        f"The output array must have the exact same number of elements as the input list, preserving the original order."
    )
    
    formatted_texts = [f"- {t}" for t in texts_to_transliterate]
    user_query = "Transcribe the following list of texts:\n" + "\n".join(formatted_texts)

    response_schema: Dict[str, Any] = {
        "type": "ARRAY",
        "items": { "type": "STRING" }
    }

    payload = {
        "contents": [{"parts": [{"text": user_query}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": response_schema
        }
    }

    max_retries = 2
    retry_delay = 5

    async with httpx.AsyncClient(timeout=60) as client:
        for attempt in range(max_retries):
            try:
                response = await client.post(
                    f"{GEMINI_API_URL}?key={GEMINI_API_KEY}", 
                    headers=headers, 
                    data=json.dumps(payload)
                )
                
                response.raise_for_status() 
                
                result = response.json()
                
                json_text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text')
                
                if not json_text:
                    raise ValueError("API returned no JSON content in the expected format.")

                # Safely parse the JSON string, handling potential double-encoding
                # json.dumps(json_text) handles if json_text is a string representation of a list (i.e. '"[\"name\"]"')
                transliterated_list: Union[List[str], str] = json.loads(json.dumps(json_text)) 
                
                if not isinstance(transliterated_list, list):
                    # Try parsing again in case the model returned a raw JSON string
                    transliterated_list = json.loads(transliterated_list) 
                    if not isinstance(transliterated_list, list):
                        raise TypeError("API response was not a valid JSON list (e.g., array of strings).")

                return transliterated_list
                
            except httpx.HTTPError as e:
                # Handle 429 (Too Many Requests), 500, 503 (Server Errors)
                if response.status_code in [429, 500, 503] and attempt < max_retries - 1:
                    print(f"   [INFO] Retrying after HTTP error {response.status_code}...")
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    # UPDATED: Log the error and break instead of raising, to trigger fallback logic below
                    print(f"   [ERROR] HTTP Error: {e}. Falling back to local transliteration.")
                    break 
            except (json.JSONDecodeError, TypeError, ValueError) as e:
                print(f"   [ERROR] Invalid JSON or Model Output: {e}. Falling back to local transliteration.")
                break 
            except Exception as e:
                print(f"   [ERROR] An unexpected error occurred: {e}. Falling back to local transliteration.")
                break
                
    # --- FAILURE RETURN & FALLBACK MECHANISM ---
    print("   [CRITICAL FAILURE] API call failed after max retries or due to invalid output. Using local fallback...")
    
    local_results = [
        Transliterate(t).reverse_transliterate()
        for t in texts_to_transliterate
    ]
    return local_results


# --- FastAPI Application Setup ---

app = FastAPI(
    title="Amharic/Tigrinya Transliteration API",
    description="API for phonetic transliteration from Fidel (Ge'ez) script to Latin (English) alphabet using Gemini 2.5 Flash."
)

# Allow CORS for front-end communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root() -> Dict[str, str]:
    """Root endpoint with system information."""
    return {
        "message": "Welcome to ethiopic language transliterator Service",
    }
    
@app.post("/transliterate/single", response_model=TransliterationResponse)
async def transliterate_single(request: TransliterationRequest):
    """
    Transliterates a single name from Fidel to Latin script.
    """
    try:
        # The single request uses the batch function for consistency, but with a batch size of 1
        result = await call_gemini_api_for_transliteration_batch([request.name], request.source_lang)
        
        if not result:
            raise HTTPException(status_code=500, detail="Transliteration failed to return a result.")

        return TransliterationResponse(
            original_name=request.name,
            transliterated_name=result[0]
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error processing single request: {e}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


@app.post("/transliterate/batch", response_model=BatchTransliterationResponse)
async def transliterate_batch(request: BatchTransliterationRequest):
    """
    Transliterates a list of names from Fidel to Latin script, applying a 2-second delay between batches of 1000 names.
    """
    names_list = request.names
    total_names = len(names_list)
    all_transliterated_names: List[str] = []
    
    # Calculate total number of batches
    total_batches = (total_names + BATCH_SIZE - 1) // BATCH_SIZE

    print(f"[INFO] Starting batch transliteration for {total_names} names in {total_batches} batches.")

    # Iterate through the names list in chunks of BATCH_SIZE
    for batch_num, i in enumerate(range(0, total_names, BATCH_SIZE), 1):
        batch = names_list[i:i + BATCH_SIZE]
        
        # Call the API for the current batch
        batch_results = await call_gemini_api_for_transliteration_batch(batch, request.source_lang)
        
        # Append the results to the master list
        all_transliterated_names.extend(batch_results)
        
        # MANDATORY: Add 2-second delay between batches, unless it's the final batch
        if batch_num < total_batches:
             print(f"[INFO] Batch {batch_num}/{total_batches} completed. Delaying for 2 seconds...")
             await asyncio.sleep(2) 
             
    # Format the response
    response_results = [
        TransliterationResponse(original_name=names_list[i], transliterated_name=all_transliterated_names[i])
        for i in range(total_names)
    ]

    return BatchTransliterationResponse(
        results=response_results,
        total_processed=total_names
    )

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)