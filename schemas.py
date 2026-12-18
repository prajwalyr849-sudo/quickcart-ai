"""
schemas.py - Data models and validation schemas for QUICKCART AI (Input Intelligence).

This module defines the Pydantic models used for:
1. Validating incoming natural language grocery/recipe requests.
2. Representing extracted grocery items (name, quantity, unit).
3. Structuring the final JSON response for downstream modules and FastAPI endpoints.
"""

from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class InputType(str, Enum):
    """Identifies whether the user provided a standard grocery list or a recipe request."""

    GROCERY_LIST = "grocery_list"
    RECIPE = "recipe"


class GroceryItem(BaseModel):
    """Represents one extracted grocery product with its quantity and unit."""

    name: str = Field(
        ...,
        min_length=1,
        description="Normalized product name (e.g., 'milk', 'paneer', 'olive oil').",
    )
    quantity: float = Field(
        default=1.0,
        gt=0,
        description="Numeric quantity requested (must be greater than 0).",
    )
    unit: Optional[str] = Field(
        default=None,
        description="Normalized unit of measurement (e.g., 'kg', 'liter', 'packet'), or None if unstated.",
    )
    raw_text: Optional[str] = Field(
        default=None,
        description="Original text fragment from which this item was extracted.",
    )

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        """Trim extra whitespace and normalize product name to lowercase."""
        cleaned = " ".join(value.strip().lower().split())
        if not cleaned:
            raise ValueError("Product name cannot be empty.")
        return cleaned

    @field_validator("unit")
    @classmethod
    def clean_unit(cls, value: Optional[str]) -> Optional[str]:
        """Trim and lowercase unit; convert empty strings to None."""
        if value is None:
            return None
        cleaned = " ".join(value.strip().lower().split())
        return cleaned if cleaned else None

    @field_validator("quantity")
    @classmethod
    def round_quantity(cls, value: float) -> float:
        """Keep quantities clean (avoid floating-point noise like 0.30000000000000004)."""
        return round(float(value), 3)


class RecipeInfo(BaseModel):
    """Metadata attached when the input is recognized as a recipe-based request."""

    recipe_name: str = Field(
        ...,
        min_length=1,
        description="Name of the dish or recipe detected in the input.",
    )
    servings: Optional[int] = Field(
        default=None,
        ge=1,
        description="Target number of servings/people if specified or defaulted.",
    )
    source: Literal["catalog", "user_ingredients"] = Field(
        ...,
        description="'catalog' if looked up from built-in recipes, 'user_ingredients' if parsed from pasted recipe text.",
    )


class ParseRequest(BaseModel):
    """Incoming API request payload for the Input Intelligence endpoint."""

    text: str = Field(
        ...,
        min_length=1,
        description="Natural language grocery list or recipe request.",
    )
    default_servings: int = Field(
        default=2,
        ge=1,
        le=50,
        description="Servings to assume when a recipe name is requested without a serving count.",
    )

    @field_validator("text")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        """Ensure the input string is not just whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Input text cannot be blank.")
        return cleaned

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "text": "Add 2 liters of milk, 500g paneer, and 1 dozen eggs",
                    "default_servings": 2,
                },
                {
                    "text": "I want to make pasta for 4 people",
                    "default_servings": 2,
                },
            ]
        }
    )


class ParsedGroceryResponse(BaseModel):
    """Structured JSON output returned by the Input Intelligence module."""

    raw_input: str = Field(..., description="Original text provided by the user.")
    input_type: InputType = Field(..., description="Whether the input was parsed as a grocery list or a recipe.")
    recipe: Optional[RecipeInfo] = Field(
        default=None,
        description="Recipe details if input_type is 'recipe'; otherwise None.",
    )
    items: list[GroceryItem] = Field(
        default_factory=list,
        description="Validated list of extracted grocery items.",
    )
    total_items: int = Field(
        default=0,
        ge=0,
        description="Total count of extracted grocery items.",
    )
    warnings: list[str] = Field(
        default_factory=list,
        description="Non-fatal notices or hints for the caller.",
    )

    @model_validator(mode="after")
    def sync_total_items(self) -> "ParsedGroceryResponse":
        """Automatically keep total_items synchronized with the items list."""
        self.total_items = len(self.items)
        return self
