"""Pydantic schemas for the Ask QuickCart personal shopping assistant."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class SituationUnderstanding(BaseModel):
    """Parsed understanding of a user's situation."""

    raw_query: str
    situation: str
    intent_category: str
    duration_days: Optional[int] = None
    destination: Optional[str] = None
    trip_purpose: Optional[str] = None
    num_people: Optional[int] = None
    budget_inr: Optional[float] = None
    specific_problems: list[str] = Field(default_factory=list)
    shopping_requirements: list[str] = Field(default_factory=list)
    safety_reminders: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class ProductRecommendation(BaseModel):
    """A single recommended product with matching context."""

    id: int | str
    name: str
    brand: str
    price: float
    category: str
    pack_size: str
    availability: str
    image_url: str
    source: str
    similarity: float
    ranking_score: float
    match_explanation: str
    matching_method: str
    why_recommended: str
    suggested_quantity: Optional[int] = None
    confidence_tier: str


class AskQuickCartRequest(BaseModel):
    """Request body for the Ask QuickCart endpoint."""

    query: str = Field(min_length=1, max_length=1000, description="Natural language situation description")


class AskQuickCartResponse(BaseModel):
    """Full response for a personal shopping request."""

    request_id: str
    understanding: SituationUnderstanding
    recommendations: list[ProductRecommendation]
    unavailable_requirements: list[str] = Field(default_factory=list)
    low_confidence_requirements: list[str] = Field(default_factory=list)
    safety_notes: list[str] = Field(default_factory=list)
    estimated_total: float = 0.0
    travel_checklist: Optional[dict] = Field(
        default=None,
        description="Sectioned travel checklist (travel essentials, personal care, beach essentials, safety items) for travel intents.",
    )


class AddToBasketRequest(BaseModel):
    """Request to add a recommended product to the basket."""

    product_id: int | str
    product_name: str
    price: float
    quantity: int = Field(default=1, ge=1)
    category: str = ""
    image_url: str = ""
    pack_size: str = ""
    source: str = "sample"