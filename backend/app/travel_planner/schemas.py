"""Pydantic schemas for the QuickCart AI Travel Grocery Planner.

The planner turns a trip description (destination, duration, travellers,
meals per day, budget, accommodation and travel context) into a realistic,
personalised grocery basket plus a day-by-day meal plan.

Monetary values are plain floats (INR) for simplicity; all quantity math is
done with integers/floats and rounded for presentation.
"""

from __future__ import annotations

from typing import Optional, List
from pydantic import BaseModel, Field


class AccommodationContext(BaseModel):
    """Details about where the travellers stay and how they travel."""

    accommodation_type: str = Field(
        default="hotel",
        description="hotel, resort, hostel, self_catering or other.",
    )
    has_kitchen: bool = Field(
        default=False,
        description="Whether travellers can cook raw ingredients themselves.",
    )
    has_refrigeration: bool = Field(
        default=True,
        description="Whether perishable items can be stored.",
    )
    meals_provided: bool = Field(
        default=False,
        description="Whether the accommodation provides some meals.",
    )
    transport_mode: str = Field(
        default="road",
        description="road, train, flight or other.",
    )


class TripPlanRequest(BaseModel):
    """Request payload for the travel grocery planner."""

    destination: str
    duration_days: int = 1
    travellers: int = 1
    meals_per_day: int = 3
    budget_inr: Optional[float] = None
    accommodation: AccommodationContext = Field(default_factory=AccommodationContext)
    food_arrangement: str = "mixed"


class DayMealPlan(BaseModel):
    """Meal suggestions for a single day of the trip."""

    day: int
    breakfast: List[str] = Field(default_factory=list)
    lunch: List[str] = Field(default_factory=list)
    evening_snack: List[str] = Field(default_factory=list)
    dinner: List[str] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)


class TripLineItem(BaseModel):
    """A single priced, quantity-calculated basket line."""

    id: str
    name: str
    brand: str
    category: str
    pack_size: str
    required_quantity: str
    required_unit: str
    packs_needed: int
    unit_price: float
    estimated_total: float
    reason: str
    availability: str
    source: str = "sample"
    price_basis: str = "illustrative"  # illustrative | live_estimate
    image_url: str = ""
    tags: List[str] = Field(default_factory=list)


class BasketCategory(BaseModel):
    """A group of basket lines under one heading."""

    category: str
    items: List[TripLineItem] = Field(default_factory=list)
    category_total: float = 0.0


class TripSummary(BaseModel):
    """High-level summary of the planned trip."""

    destination: str
    duration_days: int
    travellers: int
    meals_per_day: int
    total_meals: int
    accommodation_type: str
    has_kitchen: bool
    has_refrigeration: bool
    meals_provided: bool
    transport_mode: str
    food_arrangement: str
    total_meals: int


class BudgetInfo(BaseModel):
    """Budget handling: maximum budget, not a target to spend."""

    max_budget: Optional[float] = None
    estimated_grocery_spend: float = 0.0
    remaining_budget: Optional[float] = None
    budget_note: Optional[str] = None
    currency: str = "INR"
    excludes: List[str] = Field(
        default_factory=lambda: [
            "Accommodation",
            "Transport",
            "Restaurant meals",
            "Activities",
        ],
    )


class TripPlanResponse(BaseModel):
    """Full response for a travel grocery planning request."""

    request_id: str
    summary: TripSummary
    meal_plan: List[DayMealPlan]
    water: dict  # drinking vs accommodation/travel water
    basket: List[BasketCategory]
    estimated_total: float
    budget: BudgetInfo
    unavailable_items: List[str] = Field(default_factory=list)
    low_confidence_items: List[str] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)
    price_basis_note: str = (
        "Prices are illustrative catalogue estimates, not live retailer prices; "
        "no real order is placed."
    )
