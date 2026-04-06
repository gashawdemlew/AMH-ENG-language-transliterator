import os
import sys
import json
import asyncio
from typing import List, Dict, Any, Union

# Install dependencies: pip install fastapi uvicorn pydantic httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import httpx  # Asynchronous HTTP requests
from fidel_map_data import _FIDEL_MAP
from fastapi.middleware.cors import CORSMiddleware

# API Key Rotation Setup
# Provide keys as a comma-separated string in the environment variable GEMINI_API_KEYS
API_KEYS_STR = os.environ.get(
    "GEMINI_API_KEYS",
    "AIzaSyAEgRiOfpM2mFbZo4rbLwokiU1UAptfcewA, AIzaSyATN8Q9dnBAjuJhvZ7mtupwgl_iY0yZ4VG0, AIzaSyArp5ALnNAMDnjQvOI3jFhG-e4bLwYMNNC84"
)
GEMINI_API_KEYS = [k.strip() for k in API_KEYS_STR.split(",") if k.strip()]

# Fallback to single key if the list is empty
if not GEMINI_API_KEYS:
    single_key = os.environ.get(
        "GEMINI_API_KEY", "AIzaSyATNss8Q9dBAjuJhvZ7mtupwgl_iY0yZ4VG0"
    )
    if single_key:
        GEMINI_API_KEYS = [single_key]

# Model Rotation Setup
# We rotate through these models to increase total Requests Per Day (RPD)
SUPPORTED_MODELS = [
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash-preview-09-2025",
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite-preview",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemma-3-27b",
    "gemma-3-12b",
    "gemma-3-4b"
]

BASE_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"
LANG_AMHARIC = "Amharic"
LANG_TIGRINYA = "Tigrinya"
TARGET_SCRIPT = "Latin (English) Alphabet"

# Logic processing limit per API call
BATCH_SIZE = 500

# --- Pydantic Models for API Input/Output ---


class TransliterationRequest(BaseModel):
    name: str = Field(
        ..., description="The single name in Fidel script to transliterate."
    )
    source_lang: str = Field(LANG_TIGRINYA, description="Source language.")


class BatchTransliterationRequest(BaseModel):
    names: List[str] = Field(
        ..., description="List of names in Fidel script to transliterate."
    )
    source_lang: str = Field(LANG_TIGRINYA, description="Source language.")


class TransliterationResponse(BaseModel):
    original_name: str
    transliterated_name: str


class BatchTransliterationResponse(BaseModel):
    results: List[TransliterationResponse]
    total_processed: int


# --- Core Transliteration Logic ---


def _perform_local_fallback_transliteration(text: str) -> str:
    """
    Performs phonetic transliteration using the local Fidel map.
    Preserves literal characters not in the map (like slashes).
    """
    normalized_text = " ".join(text.split())
    transcribed_words = []

    for word in normalized_text.split():
        romanized_word = "".join([_FIDEL_MAP.get(c, c) for c in word])
        if romanized_word:
            if romanized_word[0].isalpha():
                transcribed_words.append(romanized_word[0].upper() + romanized_word[1:])
            else:
                transcribed_words.append(romanized_word)

    return " ".join(transcribed_words).strip()


class Transliterate:
    def __init__(self, text):
        self.text = text

    def reverse_transliterate(self):
        return _perform_local_fallback_transliteration(self.text)


async def call_gemini_api_for_transliteration_batch(
    texts_to_transliterate: List[str], source_lang: str
) -> List[str]:
    """
    Transcribes a batch of texts using LLM API.
    Implements BOTH API key rotation and Model rotation to maximize throughput.
    """
    if not GEMINI_API_KEYS:
        print("   [WARNING] No API Keys provided. Using local fallback.")
        return [
            Transliterate(t).reverse_transliterate() for t in texts_to_transliterate
        ]

    headers = {"Content-Type": "application/json"}
    system_prompt = (
        f"You are a professional transliterator. Your task is to receive a list of {source_lang} texts (in Fidel/Ge'ez script), "
        f"process them, and return ONLY a JSON array of strings containing the phonetic transcription of each text in the {TARGET_SCRIPT}. "
        f"Perform standard phonetic transliteration. If a compound name uses a slash (e.g., 'ገ/እግዚኣብሄር'), preserve the slash in the output "
        f"to separate the transliterated parts (e.g., 'Ge/egziabher'). "
        f"Do not translate, and do not add any explanation or text outside of the JSON array. "
        f"The Romanized spelling must strictly adhere to standard conventional forms used for Ethiopian and Eritrean names and places (e.g., 'ts' for ፀ or ጸ, 'ch' for ቸ). "
        f"The output array must have the exact same number of elements as the input list, preserving the original order."
    )

    user_query = "Transcribe:\n" + "\n".join([f"- {t}" for t in texts_to_transliterate])
    payload = {
        "contents": [{"parts": [{"text": user_query}]}],
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "generationConfig": {"responseMimeType": "application/json"},
    }

    async with httpx.AsyncClient(timeout=60) as client:
        # Rotation Logic: Try keys and models
        # We try each model for each key if necessary
        for key_index, api_key in enumerate(GEMINI_API_KEYS):
            for model_name in SUPPORTED_MODELS:
                max_retries = 1  # Retries per key/model combination
                retry_delay = 5
                api_url = f"{BASE_API_URL}/{model_name}:generateContent?key={api_key}"

                for attempt in range(max_retries):
                    try:
                        response = await client.post(
                            api_url, headers=headers, json=payload
                        )

                        if response.status_code in [429, 500, 503]:
                            if attempt < max_retries - 1:
                                await asyncio.sleep(retry_delay)
                                retry_delay *= 2
                                continue
                            else:
                                print(
                                    f"   [INFO] Key {key_index+1} with {model_name} failed. Trying next model/key..."
                                )
                                break  # Move to next model

                        response.raise_for_status()
                        result = response.json()
                        json_text = result["candidates"][0]["content"]["parts"][0][
                            "text"
                        ]
                        return json.loads(json_text)

                    except Exception as e:
                        print(
                            f"   [ERROR] Key {key_index+1}/{model_name} Error: {str(e)[:50]}. Skipping to next combo..."
                        )
                        break

    print("   [CRITICAL] All Keys and Models exhausted. Executing local fallback.")
    return [Transliterate(t).reverse_transliterate() for t in texts_to_transliterate]


# --- FastAPI Setup ---

app = FastAPI(
    title="Amharic/Tigrinya Transliteration API",
    description="API for phonetic transliteration from Fidel (Ge'ez) script to Latin (English) alphabet using Gemini 2.5 Flash.",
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
    result = await call_gemini_api_for_transliteration_batch(
        [request.name], request.source_lang
    )
    return TransliterationResponse(
        original_name=request.name, transliterated_name=result[0]
    )


@app.post("/transliterate/batch", response_model=BatchTransliterationResponse)
async def transliterate_batch(request: BatchTransliterationRequest):
    names_list = request.names
    all_results = []
    total_batches = (len(names_list) + BATCH_SIZE - 1) // BATCH_SIZE

    for batch_num, i in enumerate(range(0, len(names_list), BATCH_SIZE), 1):
        batch = names_list[i : i + BATCH_SIZE]
        batch_results = await call_gemini_api_for_transliteration_batch(
            batch, request.source_lang
        )
        all_results.extend(batch_results)

        if batch_num < total_batches:
            await asyncio.sleep(2)

    response_results = [
        TransliterationResponse(
            original_name=names_list[idx], transliterated_name=all_results[idx]
        )
        for idx in range(len(names_list))
    ]
    return BatchTransliterationResponse(
        results=response_results, total_processed=len(names_list)
    )
