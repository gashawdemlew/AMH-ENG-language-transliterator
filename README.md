# Local Language Transliterator

FastAPI service and batch script for transliterating Amharic and Tigrinya names from Fidel/Ge'ez script into Latin script.

The project uses Gemini for high-quality transliteration when an API key is available, and falls back to a local rule-based Fidel map when keys are missing or the API is unavailable.

## Features

- Single-name transliteration API
- Batch transliteration API with chunking and pause between requests
- Local fallback transliteration using a built-in Fidel map
- Optional Gemini key rotation for higher throughput
- Spreadsheet-based batch processing for Excel files
- Dockerized runtime

## Project Structure

```text
.
├── app/
│   ├── main.py
│   └── fidel_map_data.py
├── amharic_tigregna_transliteration_batch.py
├── requirements.txt
├── dockerfile
└── README.md
```

## Prerequisites

- Python 3.9+
- `pip`
- A Gemini API key if you want cloud-based transliteration
- Optional for the batch Excel script: `pandas` and `openpyxl`

## Installation

Install the core API dependencies:

```bash
pip install -r requirements.txt
```

If you want to use the batch Excel script, install its extra dependencies too:

```bash
pip install pandas openpyxl requests
```

## Environment Variables

The API can use one or more Gemini API keys.

- `GEMINI_API_KEYS`: comma-separated list of API keys
- `GEMINI_API_KEY`: fallback single key if `GEMINI_API_KEYS` is not set

If no key is provided, the service automatically uses the local rule-based transliterator.

## Running the API Locally

The FastAPI app imports `fidel_map_data.py` as a top-level module, so the simplest local workflow is to run it from the `app/` directory:

```bash
cd app
uvicorn main:app --host 0.0.0.0 --port 8015
```

Then open:

- `http://127.0.0.1:8015/`
- `http://127.0.0.1:8015/docs`

## API Endpoints

### `GET /`

Health-style root response with a welcome message.

### `POST /transliterate/single`

Transliterates one name.

Example:

```bash
curl -X POST "http://127.0.0.1:8015/transliterate/single" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ገ/እግዚኣብሄር",
    "source_lang": "Tigrinya"
  }'
```

### `POST /transliterate/batch`

Transliterates a list of names. The service processes names in batches of 500 and pauses between batches.

Example:

```bash
curl -X POST "http://127.0.0.1:8015/transliterate/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "names": ["ሀብቶም", "ዮሴፍ", "ተስፋይ"],
    "source_lang": "Tigrinya"
  }'
```

## Response Shape

Single transliteration:

```json
{
  "original_name": "ገ/እግዚኣብሄር",
  "transliterated_name": "Ge/egziabher"
}
```

Batch transliteration:

```json
{
  "results": [
    {
      "original_name": "ሀብቶም",
      "transliterated_name": "Habtom"
    }
  ],
  "total_processed": 1
}
```

## Batch Excel Script

`amharic_tigregna_transliteration_batch.py` reads an Excel file, transliterates the `Full_Name` column, and writes the results to `Transliterated_Names_Output.xlsx`.

Default input file:

```text
Mizan list of Members_Transliterated.xlsx
```

Run it with:

```bash
PYTHONPATH=app python amharic_tigregna_transliteration_batch.py
```

Notes:

- The input workbook must contain a `Full_Name` column.
- Install `pandas`, `openpyxl`, and `requests` before running this script.
- If you prefer, you can also run it from an environment where `app/` is already on the Python import path.
- Like the API, this script uses Gemini when a key is available and falls back to the local map otherwise.

## Docker

The repository includes a Dockerfile that builds the API image and runs Uvicorn on port `8015`.

Build:

```bash
docker build -t local-language-transliterator -f dockerfile .
```

Run:

```bash
docker run --rm -p 8015:8015 \
  -e GEMINI_API_KEYS="your_key_here" \
  local-language-transliterator
```

If you do not set a Gemini key, the container still works with the local fallback transliteration logic.

## How It Works

- The service tries Gemini first when keys are available.
- If Gemini is unavailable, it falls back to a local Fidel-to-Latin mapping.
- The fallback preserves common punctuation and handles several compound prefixes.
- The API supports both Amharic and Tigrinya source text.

## Troubleshooting

- If imports fail locally, make sure you are running the API from the `app/` directory.
- If the batch script cannot find `fidel_map_data`, add `app/` to your Python path or run it in an environment where that module is importable.
- If Excel output is not created, confirm that the input workbook exists and contains a `Full_Name` column.

## License

No license file is included yet. Add one if you want to publish or distribute the project.
