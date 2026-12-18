"""FastAPI route handlers for Ask QuickCart."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.personal_shopping.recommendation import process_ask_quickcart
from app.personal_shopping.schemas import (
    AddToBasketRequest,
    AskQuickCartRequest,
    AskQuickCartResponse,
)

router = APIRouter(prefix="/api/v1/ask-quickcart", tags=["ask-quickcart"])


@router.post(
    "",
    response_model=AskQuickCartResponse,
    summary="Understand a situation and get personal shopping recommendations",
)
async def ask_quickcart(request: AskQuickCartRequest) -> AskQuickCartResponse:
    """Process a natural language shopping situation.

    Accepts a free-text description of a real-world situation and returns:
    - Situation understanding (category, duration, people, budget, problems)
    - Structured shopping requirements
    - Product recommendations matched to the sample catalogue
    - Safety notes where relevant
    - Estimated total cost

    Never fabricates products, prices, or availability. Unavailable items
    are reported explicitly.
    """
    query = (request.query or "").strip()
    if not query:
        raise HTTPException(status_code=422, detail="Query is required")

    try:
        return process_ask_quickcart(query)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Ask QuickCart failed: {str(exc)}",
        )


@router.post(
    "/add-to-basket",
    summary="Add a recommended product to the shopping basket",
)
async def add_to_basket(request: AddToBasketRequest) -> dict:
    """Add a personal-shopping product to the existing basket.

    This acknowledges the request; the frontend persists it in its basket
    store (preserving the existing recipe-to-cart workflow).
    """
    return {
        "status": "added",
        "product_id": request.product_id,
        "product_name": request.product_name,
        "quantity": request.quantity,
        "price": request.price,
        "message": f"Added {request.product_name} x{request.quantity} to basket.",
    }
