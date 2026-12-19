"""Pydantic schemas for the QuickCart AI Event & Celebration Planner.

The event planner turns an event description (occasion, guest count, duration,
event type, food preferences, dietary requirements, menu choices, snacks,
beverages, budget, indoor/outdoor setting, existing supplies, live retailer
search preference and selected platforms) into a realistic, personalised
shopping list matched against the sample catalogue or live retailer catalogues
(Blinkit, Zepto, Swiggy Instamart via QuickCommerceAPI).

All monetary values are floats in INR. Quantities are calculated from first
principles based on guest count and event context; nothing is hardcoded to any
specific occasion.
"""

from __future__ import annotations

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


SUPPORTED_EVENT_TYPES = (
    "birthday",
    "party",
    "dinner",
    "barbecue",
    "picnic",
    "cocktail",
    "wedding",
    "anniversary",
    "baby_shower",
    "house_warming",
    "other",
)

SUPPORTED_FOOD_PREFERENCES = ("mixed", "vegetarian", "non_vegetarian", "vegan")

SUPPORTED_INDOOR_OUTDOOR = ("indoor", "outdoor", "mixed")

SUPPORTED_LIVE_PLATFORMS = ("blinkit", "zepto", "instamart")

SUPPORTED_SELECTED_CATEGORIES = ("snacks", "beverages", "dessert", "dinnerware")


def _snake_token(value: object) -> str:
    """Normalise a user-facing token like 'Non-Vegetarian' to 'non_vegetarian'."""
    text = str(value or "").strip().lower()
    for separator in ("-", "/", " "):
        text = text.replace(separator, "_")
    while "__" in text:
        text = text.replace("__", "_")
    return text.strip("_")


_EVENT_TYPE_ALIASES = {
    "bbq": "barbecue",
    "barbeque": "barbecue",
    "housewarming": "house_warming",
    "baby_shower": "baby_shower",
}

_FOOD_PREFERENCE_ALIASES = {
    "veg": "vegetarian",
    "nonveg": "non_vegetarian",
    "non_veg": "non_vegetarian",
    "nonvegetarian": "non_vegetarian",
    "any": "mixed",
    "all": "mixed",
}

_INDOOR_OUTDOOR_ALIASES = {
    "indoor_outdoor": "mixed",
    "both": "mixed",
    "inside": "indoor",
    "outside": "outdoor",
}

_PLATFORM_ALIASES = {
    "blink_it": "blinkit",
    "swiggy": "instamart",
    "swiggy_instamart": "instamart",
    "instamart": "instamart",
    "zepto": "zepto",
    "blinkit": "blinkit",
}


class EventPlanRequest(BaseModel):
    """Request payload for the event & celebration planner."""

    occasion: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Name of the event, e.g. 'Suhas's 20th Birthday'",
    )
    num_guests: int = Field(
        default=10, ge=1, le=500, description="Number of guests"
    )
    event_type: str = Field(
        default="party",
        description=(
            "birthday, party, dinner, barbecue, picnic, cocktail, wedding, "
            "anniversary, baby_shower, house_warming, or other"
        ),
    )
    duration_hours: float = Field(
        default=3.0, ge=0.5, le=24.0, description="Event duration in hours"
    )
    food_preferences: str = Field(
        default="mixed",
        description="mixed, vegetarian, non_vegetarian, or vegan",
    )
    dietary_requirements: List[str] = Field(
        default_factory=list,
        description="e.g. ['no_nuts', 'gluten_free', 'dairy_free', 'jain']",
    )
    menu_choices: List[str] = Field(
        default_factory=list,
        description="Specific dishes the host wants, e.g. ['paneer_tikka', 'biryani']",
    )
    selected_categories: List[str] = Field(
        default_factory=list,
        description=(
            "Shopping categories selected by the user: snacks, beverages, "
            "dessert, dinnerware. When provided, these override the individual "
            "include_* flags."
        ),
    )
    include_snacks: bool = Field(
        default=True, description="Include snacks and finger foods"
    )
    include_beverages: bool = Field(
        default=True, description="Include soft drinks, juices, water"
    )
    include_dessert: bool = Field(
        default=True, description="Include cake or dessert"
    )
    include_dinnerware: bool = Field(
        default=True, description="Include plates, cups, napkins, cutlery"
    )
    budget_inr: Optional[float] = Field(
        default=None, ge=0, description="Maximum budget in INR (optional ceiling)"
    )
    indoor_outdoor: str = Field(
        default="indoor",
        description="indoor, outdoor, or mixed",
    )
    existing_supplies: List[str] = Field(
        default_factory=list,
        description="Items the host already has, e.g. ['plates', 'cups']",
    )
    use_live: bool = Field(
        default=False,
        description="Attempt live retailer search via QuickCommerceAPI",
    )
    live_platforms: List[str] = Field(
        default_factory=list,
        description=(
            "Retailer platforms to search: blinkit, zepto, instamart. "
            "Empty list searches all supported platforms when use_live is true."
        ),
    )

    @field_validator("occasion")
    @classmethod
    def _validate_occasion(cls, value: str) -> str:
        cleaned = str(value or "").strip()
        if not cleaned:
            raise ValueError("Occasion is required")
        if len(cleaned) > 200:
            raise ValueError("Occasion must be 200 characters or fewer")
        return cleaned

    @field_validator("event_type")
    @classmethod
    def _validate_event_type(cls, value: str) -> str:
        token = _snake_token(value)
        token = _EVENT_TYPE_ALIASES.get(token, token)
        if token not in SUPPORTED_EVENT_TYPES:
            raise ValueError(
                f"Unsupported event_type '{value}'. Supported values: "
                f"{', '.join(SUPPORTED_EVENT_TYPES)}"
            )
        return token

    @field_validator("food_preferences")
    @classmethod
    def _validate_food_preferences(cls, value: str) -> str:
        token = _snake_token(value)
        token = _FOOD_PREFERENCE_ALIASES.get(token, token)
        if token not in SUPPORTED_FOOD_PREFERENCES:
            raise ValueError(
                f"Unsupported food_preferences '{value}'. Supported values: "
                f"{', '.join(SUPPORTED_FOOD_PREFERENCES)}"
            )
        return token

    @field_validator("indoor_outdoor")
    @classmethod
    def _validate_indoor_outdoor(cls, value: str) -> str:
        token = _snake_token(value)
        token = _INDOOR_OUTDOOR_ALIASES.get(token, token)
        if token not in SUPPORTED_INDOOR_OUTDOOR:
            raise ValueError(
                f"Unsupported indoor_outdoor '{value}'. Supported values: "
                f"{', '.join(SUPPORTED_INDOOR_OUTDOOR)}"
            )
        return token

    @field_validator("dietary_requirements", "menu_choices")
    @classmethod
    def _normalise_choice_list(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        for value in values:
            token = _snake_token(value)
            if token and token not in cleaned:
                cleaned.append(token)
        return cleaned

    @field_validator("selected_categories")
    @classmethod
    def _validate_selected_categories(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        for value in values:
            token = _snake_token(value)
            if token not in SUPPORTED_SELECTED_CATEGORIES:
                raise ValueError(
                    f"Unsupported shopping category '{value}'. Supported values: "
                    f"{', '.join(SUPPORTED_SELECTED_CATEGORIES)}"
                )
            if token not in cleaned:
                cleaned.append(token)
        return cleaned

    @field_validator("existing_supplies")
    @classmethod
    def _clean_existing_supplies(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        for value in values:
            item = str(value or "").strip()
            if item and item not in cleaned:
                cleaned.append(item)
        return cleaned

    @field_validator("live_platforms")
    @classmethod
    def _validate_live_platforms(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        for value in values:
            token = _snake_token(value)
            token = _PLATFORM_ALIASES.get(token, token)
            if token not in SUPPORTED_LIVE_PLATFORMS:
                raise ValueError(
                    f"Unsupported live platform '{value}'. Supported values: "
                    f"{', '.join(SUPPORTED_LIVE_PLATFORMS)}"
                )
            if token not in cleaned:
                cleaned.append(token)
        return cleaned


class EventRequirement(BaseModel):
    """A single generated requirement before product matching."""

    key: str = Field(..., description="Internal requirement key")
    name: str = Field(..., description="Human-readable requirement name")
    quantity: float = Field(..., description="Required quantity")
    unit: str = Field(..., description="Unit of measurement (kg, L, pieces, pack, etc.)")
    category: str = Field(..., description="Product category for matching")
    reason: str = Field(..., description="How the quantity was calculated")
    per_guest: bool = Field(
        default=False, description="Whether the quantity scales per guest"
    )


class EventLineItem(BaseModel):
    """A single matched, priced, quantity-calculated basket line."""

    id: str
    requirement_key: str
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
    platform: str = "sample_catalogue"
    tags: List[str] = Field(default_factory=list)
    deeplink: str = ""
    retailer: str = "Sample Catalogue"


class EventBasketCategory(BaseModel):
    """A group of event basket lines under one heading."""

    category: str
    items: List[EventLineItem] = Field(default_factory=list)
    category_total: float = 0.0


class EventBudgetInfo(BaseModel):
    """Budget handling: maximum budget, not a target to spend."""

    max_budget: Optional[float] = None
    estimated_grocery_spend: float = 0.0
    remaining_budget: Optional[float] = None
    budget_note: Optional[str] = None
    currency: str = "INR"


class EventPlanResponse(BaseModel):
    """Full response for an event planning request."""

    request_id: str
    occasion: str
    num_guests: int
    event_type: str
    duration_hours: float
    food_preferences: str = "mixed"
    dietary_requirements: List[str] = Field(default_factory=list)
    menu_choices: List[str] = Field(default_factory=list)
    selected_categories: List[str] = Field(default_factory=list)
    indoor_outdoor: str = "indoor"
    existing_supplies: List[str] = Field(default_factory=list)
    use_live: bool = False
    requirements: List[EventRequirement] = Field(default_factory=list)
    basket: List[EventBasketCategory] = Field(default_factory=list)
    estimated_total: float = 0.0
    budget: EventBudgetInfo
    unavailable_items: List[str] = Field(default_factory=list)
    retailer_comparison: List[dict] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)
    price_basis_note: str = (
        "Prices are illustrative catalogue estimates, not live retailer prices; "
        "no real order is placed."
    )
    demo_mode: bool = True
    live_search_attempted: bool = False
    live_search_status: str = "disabled"
    live_search_message: Optional[str] = None
    live_platforms: List[str] = Field(default_factory=list)


class RetailerProduct(BaseModel):
    """A single product from a specific retailer for comparison."""

    platform: str
    retailer: str
    name: str
    brand: str
    pack_size: str
    price: float
    availability: str
    image_url: str = ""
    deeplink: str = ""
    source: str = "live"


class RequirementRetailerMatch(BaseModel):
    """Retailer comparison for a single requirement."""

    requirement_key: str
    requirement_name: str
    required_quantity: str
    required_unit: str
    products_by_retailer: List[RetailerProduct] = Field(default_factory=list)
    best_price_retailer: Optional[str] = None
    best_price: Optional[float] = None
