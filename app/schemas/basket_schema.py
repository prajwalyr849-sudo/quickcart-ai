from pydantic import BaseModel, Field


class Product(BaseModel):
    product_id: str
    name: str
    ingredient: str
    price: float = Field(ge=0)
    pack_quantity: float = Field(gt=0)
    pack_unit: str
    available_packs: int = Field(ge=0)
    match_score: float = 0.0


class Requirement(BaseModel):
    ingredient: str
    quantity: float = Field(gt=0)
    unit: str


class BasketItem(BaseModel):
    product_id: str
    product_name: str
    ingredient: str
    packs: int
    required_quantity: float
    supplied_quantity: float
    unit: str
    price: float
    total_price: float


class BasketResult(BaseModel):
    budget: float
    total_cost: float
    remaining_budget: float
    items: list[BasketItem]
    missing_items: list[str]
    within_budget: bool
    complete: bool