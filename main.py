"""
main.py - FastAPI Application & Sample Runner for QUICKCART AI (Input Intelligence).

This file demonstrates two ways to use the Input Intelligence module:
1. As a FastAPI service (run with: `uvicorn main:app --reload`).
2. As a standalone Python script showing sample inputs and structured JSON outputs
   (run with: `python main.py`).

Team Integration Tip:
Other team members building the main QUICKCART AI backend can import `router`
from this file and mount it into the shared FastAPI app:
    from main import router as input_router
    app.include_router(input_router, prefix="/api/v1")
"""

from typing import Dict, List

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from parser import GroceryInputParser
from schemas import ParseRequest, ParsedGroceryResponse

# Create a single reusable parser instance
grocery_parser = GroceryInputParser()

# Modular APIRouter so other team members can plug this into a larger FastAPI app
router = APIRouter(tags=["Input Intelligence"])


@router.get("/health", summary="Health Check")
def health_check() -> Dict[str, str]:
    """Verify that the Input Intelligence service is running."""
    return {"status": "ok", "module": "input-intelligence"}


@router.get("/recipes", response_model=List[str], summary="List Supported Built-in Recipes")
def list_recipes() -> List[str]:
    """Return all dish names available in the built-in recipe catalog."""
    return grocery_parser.get_supported_recipes()


@router.post("/parse", response_model=ParsedGroceryResponse, summary="Parse Grocery or Recipe Input")
def parse_input(payload: ParseRequest) -> ParsedGroceryResponse:
    """
    Convert a natural language grocery request or recipe input into structured JSON.

    - Validates input using `ParseRequest`.
    - Extracts product names, quantities, and normalized units.
    - Scales recipe ingredients when a known dish and serving count are provided.
    """
    try:
        return grocery_parser.parse(
            text=payload.text,
            default_servings=payload.default_servings,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# Standalone FastAPI application
app = FastAPI(
    title="QUICKCART AI - Input Intelligence API",
    description="Parses natural language grocery lists and recipe requests into structured JSON.",
    version="1.0.0",
)
# Allow requests from local frontends and Swagger UI (e.g., localhost vs 127.0.0.1)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/", summary="Service Overview")
def root() -> Dict[str, object]:
    """Provide quick links when opening the server root URL in a browser."""
    return {
        "service": "QUICKCART AI - Input Intelligence API",
        "docs": "/docs",
        "endpoints": {
            "health": "GET /health",
            "recipes": "GET /recipes",
            "parse": "POST /parse",
        },
    }


# Sample inputs demonstrating all supported capabilities
SAMPLE_INPUTS: List[str] = [
    "Add 2 liters of milk, 1 dozen eggs, and 500g paneer",
    "Buy 1.5 kg tomatoes, half kg onions, two packets of Maggi, and a loaf of bread",
    "I want to make pasta for 4 people",
    (
        "Recipe: Chocolate Pancakes (4 servings)\n"
        "- 2 cups all purpose flour\n"
        "- 2 eggs\n"
        "- 1 1/2 cups milk\n"
        "- 3 tbsp cocoa powder"
    ),
]


def run_sample_demo() -> None:
    """Run sample inputs through the parser and print structured JSON outputs."""
    print("=" * 70)
    print("QUICKCART AI - Input Intelligence Demo")
    print("=" * 70)

    for index, sample_text in enumerate(SAMPLE_INPUTS, start=1):
        print(f"\n--- Sample {index} ---")
        print(f"Input:\n{sample_text}\n")
        result = grocery_parser.parse(sample_text)
        print("Structured JSON Output:")
        print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    run_sample_demo()
