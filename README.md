# QUICKCART AI

QUICKCART AI is an AI-powered grocery shopping and basket optimization project. It is designed to turn natural language grocery requests into structured data that other backend modules can use for product understanding, basket planning, and optimization.

## Input Intelligence Module (Suhas)

This repository currently contains the **Input Intelligence** module (branch: `feature/input-intelligence`).

The module is responsible for:

- Accepting natural language grocery input
- Extracting product names, quantities, and units
- Handling multiple grocery items in one message
- Recognizing recipe-based requests and expanding them into ingredient lists
- Scaling known recipes by serving count
- Returning structured JSON output for downstream QUICKCART AI modules
- Validating requests and responses with Pydantic

### Main files

- `main.py` - FastAPI application and local demo runner
- `parser.py` - Core parsing logic (grocery lists and recipes)
- `schemas.py` - Pydantic request/response models
- `test_parser.py` - Automated tests
- `requirements.txt` - Python dependencies

## Installation

### Prerequisites

- Python 3.10+ (tested with Python 3.12)
- `pip`

### Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Required Dependencies

The module uses:

- `pydantic` - data validation and JSON schemas
- `fastapi` - API framework
- `uvicorn` - ASGI server for running FastAPI
- `pytest` - automated testing
- `httpx` - HTTP client used by FastAPI TestClient

See `requirements.txt` for version ranges.

## How to Run the FastAPI App

From the project folder:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload
```

The API will start locally (default):

- API root: `http://127.0.0.1:8000/`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Swagger Documentation URL

After starting the server, open:

`http://127.0.0.1:8000/docs`

## API Endpoints

- `GET /health` - health check
- `GET /recipes` - list built-in supported recipes
- `POST /parse` - parse grocery or recipe input into structured JSON

## Example API Request and Response

### Request

`POST /parse`

```json
{
  "text": "I want ingredients for paneer butter masala for 4 people.",
  "default_servings": 2
}
```

### Response (example)

```json
{
  "raw_input": "I want ingredients for paneer butter masala for 4 people.",
  "input_type": "recipe",
  "recipe": {
    "recipe_name": "paneer butter masala",
    "servings": 4,
    "source": "catalog"
  },
  "items": [
    {
      "name": "paneer",
      "quantity": 500.0,
      "unit": "g",
      "raw_text": "paneer butter masala (4 servings)"
    },
    {
      "name": "tomatoes",
      "quantity": 8.0,
      "unit": "piece",
      "raw_text": "paneer butter masala (4 servings)"
    }
  ],
  "total_items": 6,
  "warnings": []
}
```

Note: the actual response includes all recipe ingredients (the example above shows a shortened `items` list for readability).

## How to Run Pytest

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

## Local Demo (No Server)

You can also run the built-in sample demo:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

## Notes

- This module is intentionally scoped to Input Intelligence only.
- The JSON response structure is kept stable for team integration.
- `.venv/`, `__pycache__/`, and `.pytest_cache/` are ignored by Git.
- Do not commit secrets or local environment files.
