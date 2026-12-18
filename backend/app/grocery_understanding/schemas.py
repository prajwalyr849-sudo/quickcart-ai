from typing import Optional
from pydantic import BaseModel, Field, model_validator


class NormalizeRequest(BaseModel):
    item_name: str = Field(min_length=1, max_length=100)
    required_quantity: float = Field(ge=0)
    required_unit: str
    pantry_quantity: float = Field(default=0, ge=0)
    pantry_unit: Optional[str] = None
    pack_quantity: Optional[float] = Field(default=None, gt=0)
    pack_unit: Optional[str] = None

    @model_validator(mode="after")
    def check_pack_pair(self):
        if (self.pack_quantity is None) != (self.pack_unit is None):
            raise ValueError("Provide both pack_quantity and pack_unit, or neither")
        return self


class NormalizeResponse(BaseModel):
    item_name: str
    required_quantity: float
    required_unit: str
    pantry_quantity: float
    remaining_quantity: float
    packs_needed: Optional[int]
    purchase_quantity: float
    excess_quantity: float
    purchase_unit: str
