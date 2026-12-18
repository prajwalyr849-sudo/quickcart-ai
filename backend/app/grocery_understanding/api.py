from fastapi import FastAPI, HTTPException
import sys
import os
# Ensure the grocery_understanding package is importable
sys.path.insert(0, os.path.dirname(__file__))

from app.grocery_understanding.schemas import NormalizeRequest, NormalizeResponse
from app.grocery_understanding.quantity_normalizer import calculate_purchase_quantity

app = FastAPI(
    title="QuickCart AI - Grocery Understanding API",
    description="Normalizes grocery quantities, deducts pantry stock, and calculates pack requirements.",
    version="1.0.0",
)


@app.get("/health")
def health():
    return {"status": "ok", "module": "grocery-understanding"}


@app.post("/normalize", response_model=NormalizeResponse)
def normalize(request: NormalizeRequest):
    try:
        result = calculate_purchase_quantity(
            required_quantity=request.required_quantity,
            required_unit=request.required_unit,
            pantry_quantity=request.pantry_quantity,
            pantry_unit=request.pantry_unit,
            pack_quantity=request.pack_quantity,
            pack_unit=request.pack_unit,
        )
        return {"item_name": request.item_name, **result}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
