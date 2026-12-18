"""Pydantic request/response schemas for the Basket Optimization Engine.

Monetary values are computed with :class:`decimal.Decimal` and serialized as
two-decimal strings so the wire format never loses cents. Quantities are
returned as :class:`decimal.Decimal` and serialized as JSON numbers.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated, Optional, Union

from pydantic import BaseModel, Field, PlainSerializer


def _money_str(value: Decimal) -> str:
    quantized = value.quantize(Decimal("0.01"))
    return f"{quantized:.2f}"


#: Money is computed with Decimal and serialized as a 2-decimal string.
Money = Annotated[Decimal, PlainSerializer(_money_str, return_type=str)]

#: A product identifier may be an int (sample catalogue) or a string (live).
ProductId = Union[int, str]


class RecipePlanInput(BaseModel):
    """A single recipe to plan and include in the basket."""

    query: str = Field(min_length=1, max_length=200)
    servings: Optional[int] = Field(default=None, gt=0, le=1000)


class BasketPlanRequest(BaseModel):
    """Request to build an optimized basket from one or more recipes."""

    recipes: list[RecipePlanInput] = Field(
        default_factory=list,
        max_length=50,
        description="Maximum 50 recipes per basket request.",
    )
    include_optional: bool = Field(default=True)
    enable_substitutions: bool = Field(
        default=False,
        description=(
            "When True, substitution suggestions are computed for unmatched "
            "ingredients. Suggestions are never applied automatically."
        ),
    )


class SourceIngredient(BaseModel):
    """Provenance for a single contributing ingredient occurrence."""

    recipe_id: str
    recipe_name: str
    servings: int
    quantity: Decimal
    unit: str
    is_optional: bool = False


class Requirement(BaseModel):
    """A consolidated ingredient requirement across all selected recipes."""

    ingredient_id: str
    name: str
    normalized_name: str
    quantity: Decimal
    unit: str
    unit_category: str
    source_ingredient_count: int
    source_recipes: list[SourceIngredient]


class ProductInfo(BaseModel):
    """A selected catalogue product (frontend-compatible field names)."""

    id: ProductId
    name: str
    brand: str
    category: str
    price: float
    pack_size: str
    pack_quantity: Decimal
    pack_unit: str
    availability: str
    availability_source: str = "sample_catalogue_static"
    source: str = "sample"
    image_url: str
    ranking_score: float
    similarity: float
    match_explanation: str
    matching_method: str


class SubstitutionSuggestion(BaseModel):
    """A reviewable substitute for an unmatched ingredient.

    Suggestions are never applied automatically; the original ingredient stays
    visible in ``unmatched_ingredients``.
    """

    product: ProductInfo
    reason: str
    requires_review: bool = True


class LineItem(BaseModel):
    """A priced basket line for one consolidated ingredient."""

    ingredient_id: str
    name: str
    normalized_name: str
    required_quantity: Decimal
    required_unit: str
    unit_category: str
    matching_status: str
    match_score: float
    product: Optional[ProductInfo] = None
    packs_needed: Optional[int] = None
    purchase_quantity: Optional[Decimal] = None
    purchase_unit: Optional[str] = None
    excess_quantity: Optional[Decimal] = None
    line_total: Optional[Money] = None
    currency: str = "INR"
    cost_status: str
    substitution_suggestion: Optional[SubstitutionSuggestion] = None
    review_required: bool = False
    notes: list[str] = Field(default_factory=list)


class UnmatchedIngredient(BaseModel):
    """An ingredient that could not be matched and was not added to the basket."""

    ingredient_id: str
    name: str
    normalized_name: str
    required_quantity: Decimal
    required_unit: str
    unit_category: str
    matching_status: str = "UNMATCHED"
    match_score: float
    explanation: str
    substitution_suggestion: Optional[SubstitutionSuggestion] = None
    review_required: bool = True


class RecipeSummary(BaseModel):
    """Per-recipe summary included in the basket response."""

    recipe_id: str
    recipe_name: str
    servings: int
    default_servings: int
    ingredient_count: int
    parsed_successfully: bool
    error: Optional[str] = None


class BasketSummary(BaseModel):
    """Aggregate totals for a basket."""

    recipe_count: int
    line_item_count: int
    matched_count: int
    low_confidence_count: int
    unmatched_count: int
    total_packs: Optional[int] = None
    estimated_total_cost: Money
    unestimated_items: int
    currency: str = "INR"
    cost_basis: str = "estimated_catalogue"
    availability_basis: str = "sample_catalogue_static"
    note: str = (
        "Estimated catalogue prices and sample-catalogue availability, not live "
        "retailer prices or real-time availability."
    )


class BasketResponse(BaseModel):
    """Optimized basket response."""

    basket_id: str
    recipes: list[RecipeSummary]
    requirements: list[Requirement]
    line_items: list[LineItem]
    unmatched_ingredients: list[UnmatchedIngredient]
    summary: BasketSummary