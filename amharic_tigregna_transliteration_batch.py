import requests
import time
import json
import os
import sys 
import pandas as pd # Import the pandas library for DataFrame operations
# Import the comprehensive Fidel map and the new compound prefix map
from fidel_map_data import _FIDEL_MAP, _COMPOUND_PREFIX_MAP

# --- Configuration ---

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAEgRiOfpM2mFbZo4rbLwokiU1UAptfcewA") 
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
LANG_AMHARIC = "Amharic (Fidel/Ge'ez script)"
LANG_TIGRINYA = "Tigrinya (Fidel/Ge'ez script)"
TARGET_SCRIPT = "Latin (English) Alphabet"

BATCH_SIZE = 1000 # Define the batch size for API calls
INPUT_FILEPATH = 'Mizan list of Members_Transliterated.xlsx' # Define the input file name

# --- Data Reading Function (Using Pandas) ---

def read_names_from_file(filepath=INPUT_FILEPATH):
    """
    Reads the 'full_name' column from a CSV file using pandas.
    """
    try:
        # Read the CSV file, specifying 'utf-8' encoding for Fidel characters
        df = pd.read_excel(filepath)
        
        # Check if the mandatory column exists
        if 'Full_Name' not in df.columns:
            print(f"[ERROR] CSV file '{filepath}' is missing the mandatory 'Full_Name' column.")
            sys.exit(1)
            
        # Extract the column data as a Python list
        names_list = df['Full_Name'].astype(str).tolist()
        
        if not names_list:
            print(f"[WARNING] File '{filepath}' was read, but no names were found (excluding header).")
            
        print(f"[DATA READ] Successfully read {len(names_list)} names from '{filepath}' using pandas.")
        return names_list
        
    except FileNotFoundError:
        print(f"[ERROR] Input file '{filepath}' not found. Please ensure it is in the same directory.")
        # Instructions for the user to install pandas
        print("NOTE: You may need to install pandas: pip install pandas")
        sys.exit(1)
    except ImportError:
        print("[ERROR] The 'pandas' library is not installed. Please install it using: pip install pandas")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] An unexpected error occurred while reading the CSV with pandas: {e}")
        sys.exit(1)

# --- Robust Local Fallback Transliteration (Rule-Based) ---
# (This remains unchanged)

def _perform_local_fallback_transliteration(text):
    """
    Performs batch processing for the rule-based transliterator.
    It first handles known compound name prefixes, then splits the text 
    by word/space, transliterates, and applies capitalization.
    """
    
    processed_text = text
    for fidel_prefix, roman_replacement in _COMPOUND_PREFIX_MAP.items():
        processed_text = processed_text.replace(fidel_prefix, roman_replacement)
        
    transcribed_words = []
    normalized_text = ' '.join(processed_text.split())

    for word in normalized_text.split():
        romanized_word = ""
        
        for c in word:
            if c.isalpha(): 
                romanized_word += c
            else:
                romanized_word += _FIDEL_MAP.get(c, c)
        
        if romanized_word:
            transcribed_words.append(romanized_word[0].upper() + romanized_word[1:])
        
    result = ' '.join(transcribed_words).replace(' .', '.').replace(' ,', ',').strip()
    return result

class Transliterate:
    """Class wrapper for the rule-based transliterator, used for local fallback."""
    def __init__(self, text, symbol=False, auto_correct=False):
        self.text = text
        self.symbol = symbol
        self.auto_correct = auto_correct
        
    def reverse_transliterate(self):
        """Calls the local rule-based logic for fallback."""
        return _perform_local_fallback_transliteration(self.text)


# --- API Batch Transliteration Function ---
# (This remains unchanged)

def call_gemini_api_for_transliteration_batch(texts_to_transliterate: list, source_lang):
    """
    Phonetically transcribes a batch of texts using the LLM API with structured JSON output.
    Uses the local rule-based fallback upon total API failure.
    """
    
    if not GEMINI_API_KEY:
        print("   [WARNING] API Key Missing. Using local fallback for this batch...")
        return [
            Transliterate(t, symbol=True, auto_correct=True).reverse_transliterate()
            for t in texts_to_transliterate
        ]

    headers = {'Content-Type': 'application/json'}
    
    compound_rules_str = "\n".join([f"- {k} -> {v}" for k, v in _COMPOUND_PREFIX_MAP.items()])

    system_prompt = (
        f"You are a professional transliterator. Your task is to receive a list of {source_lang} texts (in Fidel/Ge'ez script), "
        f"process them, and return ONLY a JSON array of strings containing the phonetic transcription of each text in the {TARGET_SCRIPT}. "
        f"Crucially, for compound names separated by a slash (e.g., 'ገ/እግዚኣብሄር'), you MUST transliterate the entire compound as a single, combined word (e.g., 'Gebreegziabher'). "
        f"Use the following specific compound prefix rules to ensure accurate, single-word transliterations for these common prefixes:\n"
        f"{compound_rules_str}\n"
        f"Do not translate, and do not add any explanation or text outside of the JSON array. "
        f"The Romanized spelling must strictly adhere to standard conventional forms used for Ethiopian and Eritrean names and places (e.g., 'ts' for ፀ or ጸ, 'ch' for ቸ). "
        f"The output array must have the exact same number of elements as the input list, preserving the original order."
    )
    
    formatted_texts = [f"- {t}" for t in texts_to_transliterate]
    user_query = "Transcribe the following list of texts:\n" + "\n".join(formatted_texts)

    response_schema = {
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

    max_retries = 5
    retry_delay = 1

    for attempt in range(max_retries):
        try:
            response = requests.post(f"{GEMINI_API_URL}?key={GEMINI_API_KEY}", 
                                     headers=headers, 
                                     data=json.dumps(payload),
                                     timeout=45)
            
            response.raise_for_status() 
            
            result = response.json()
            
            json_text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text')
            
            if not json_text:
                raise ValueError("API returned no JSON content in the expected format.")

            # Safely parse the JSON string, handling potential double-encoding
            transliterated_list = json.loads(json.dumps(json_text)) 
            
            if not isinstance(transliterated_list, list):
                transliterated_list = json.loads(transliterated_list) 
                if not isinstance(transliterated_list, list):
                    raise TypeError("API response was not a valid JSON list (e.g., array of strings).")

            return transliterated_list
            
        except requests.exceptions.HTTPError as e:
            if response.status_code in [429, 500, 503] and attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"   [ERROR] HTTP Error: {e}")
                break
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print(f"   [ERROR] Network Request Error: {e}")
                break
        except (json.JSONDecodeError, TypeError, ValueError) as e:
            print(f"   [ERROR] Invalid JSON or Model Output: {e}")
            break
        except Exception as e:
            print(f"   [ERROR] An unexpected error occurred: {e}")
            break
            
    # --- FAILURE RETURN & FALLBACK MECHANISM ---
    print("   [CRITICAL FAILURE] API call failed after max retries. Using local fallback for this batch...")
    
    local_results = [
        Transliterate(t, symbol=True, auto_correct=True).reverse_transliterate()
        for t in texts_to_transliterate
    ]
    return local_results


# --- Batch Processing Function with 2-Second Delay ---

def process_names_in_batches(names_list, language_name):
    """
    Processes a large list of names in defined batches, adding a 2-second 
    delay between API calls to prevent rate limiting.
    """
    total_names = len(names_list)
    all_transliterated_names = []
    
    print(f"\n--- Starting Batch Processing ({total_names} Names in {language_name}) ---")
    
    start_time = time.time()
    
    # Calculate total number of batches
    total_batches = (total_names + BATCH_SIZE - 1) // BATCH_SIZE

    # Iterate through the names list in chunks of BATCH_SIZE
    for batch_num, i in enumerate(range(0, total_names, BATCH_SIZE), 1):
        batch = names_list[i:i + BATCH_SIZE]
        
        print(f"-> Processing Batch {batch_num}/{total_batches}: Names {i + 1} to {i + len(batch)} ({len(batch)} names)...")
        
        # Call the API for the current batch
        batch_results = call_gemini_api_for_transliteration_batch(batch, language_name)
        
        # Append the results to the master list
        all_transliterated_names.extend(batch_results)
        
        # MANDATORY: Add 2-second delay between batches, unless it's the final batch
        if batch_num < total_batches:
             print("-> Delaying for 2 seconds to respect API rate limits...")
             time.sleep(2) 
             
    end_time = time.time()
    
    print("-" * 60)
    print(f"Total Names Processed: {len(all_transliterated_names)}")
    print(f"Total Execution Time: {round(end_time - start_time, 2)} seconds")
    print("-" * 60)
    
    return all_transliterated_names


# --- Main Execution Block ---

def main():
    """
    Demonstrates the batch processing of a large list of names read from a file.
    """
    
    print("--- Setup and Batch Transliteration Demonstration ---")
    print(f"Reading names from '{INPUT_FILEPATH}' using pandas and processing in batches of {BATCH_SIZE} with a 2s delay.")
    print("NOTE: Ensure you have installed pandas ('pip install pandas') and have the 'names_data.csv' file available.")
    print("-----------------------------------------------------")
    
    # 1. Read the 'full_name' column from the CSV file
    full_names_fidel = read_names_from_file(INPUT_FILEPATH)
    
    if not full_names_fidel:
        print("No data to process. Exiting.")
        return

    # 2. Process the data in batches and get the transliterated results
    # We assume the source language is Tigrinya for this batch example.
    transliterated_names = process_names_in_batches(full_names_fidel, LANG_TIGRINYA)
    
    # 3. Conceptual step: Create the new 'transliterated_full_name' column
    # In a real application, you would load the original DataFrame and append this list:
    df = pd.read_excel(INPUT_FILEPATH)
    df['transliterated_full_name'] = transliterated_names
    
    df.to_excel('Transliterated_Names_Output.xlsx', index=False)
    print("\n--- Sample of Original and Transliterated Data (First 10 Rows) ---")
    # Show the first 10 rows to verify the output
    for i in range(min(10, len(full_names_fidel))):
        print(f"Row {i+1}: {full_names_fidel[i]:<20} -> {transliterated_names[i]}")

    print(f"\n... (Showing {len(full_names_fidel) - 20} more rows)")
    
    # # Show the last 10 rows to check the end of the final batch
    # print("\n--- Last 10 Rows ---")
    # for i in range(max(0, len(full_names_fidel) - 10), len(full_names_fidel)):
    #     print(f"Row {i+1}: {full_names_fidel[i]:<20} -> {transliterated_names[i]}")

    # print("---------------------------------------------------")


if __name__ == "__main__":
    main()