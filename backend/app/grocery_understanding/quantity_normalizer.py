from decimal import Decimal, InvalidOperation, ROUND_CEILING
from typing import Optional

UNIT_CONVERSIONS = {
    "g": ("mass", Decimal("1")),
    "kg": ("mass", Decimal("1000")),
    "ml": ("volume", Decimal("1")),
    "l": ("volume", Decimal("1000")),
    "piece": ("count", Decimal("1")),
}


def to_decimal(value, field_name: str) -> Decimal:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{field_name} must be a valid number")
    if not number.is_finite():
        raise ValueError(f"{field_name} must be finite")
    return number


def convert_quantity(quantity, from_unit: str, to_unit: str) -> Decimal:
    from_unit = str(from_unit).strip().lower()
    to_unit = str(to_unit).strip().lower()
    if from_unit not in UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported unit: {from_unit}")
    if to_unit not in UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported unit: {to_unit}")
    from_type, from_factor = UNIT_CONVERSIONS[from_unit]
    to_type, to_factor = UNIT_CONVERSIONS[to_unit]
    if from_type != to_type:
        raise ValueError(f"Incompatible units: {from_unit} and {to_unit}")
    amount = to_decimal(quantity, "quantity")
    if amount < 0:
        raise ValueError("Quantity cannot be negative")
    return amount * from_factor / to_factor


def calculate_purchase_quantity(
    required_quantity,
    required_unit: str,
    pantry_quantity=0,
    pantry_unit: Optional[str] = None,
    pack_quantity=None,
    pack_unit: Optional[str] = None,
) -> dict:
    required_unit = str(required_unit).strip().lower()
    if required_unit not in UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported required unit: {required_unit}")

    required = to_decimal(required_quantity, "required_quantity")
    pantry_value = to_decimal(pantry_quantity, "pantry_quantity")
    if required < 0 or pantry_value < 0:
        raise ValueError("Quantities cannot be negative")

    if pantry_unit is None:
        if pantry_value != 0:
            raise ValueError("pantry_unit is required when pantry_quantity is non-zero")
        pantry = Decimal("0")
    else:
        pantry = convert_quantity(pantry_value, pantry_unit, required_unit)

    remaining = max(Decimal("0"), required - pantry)

    if (pack_quantity is None) != (pack_unit is None):
        raise ValueError("Provide both pack_quantity and pack_unit, or neither")

    if pack_quantity is None:
        packs_needed = None
        purchase = remaining
    else:
        pack = convert_quantity(pack_quantity, pack_unit, required_unit)
        if pack <= 0:
            raise ValueError("pack_quantity must be greater than zero")
        if remaining == 0:
            packs_needed = 0
            purchase = Decimal("0")
        else:
            packs_needed = int((remaining / pack).to_integral_value(rounding=ROUND_CEILING))
            purchase = packs_needed * pack

    excess = purchase - remaining
    return {
        "required_quantity": float(required),
        "required_unit": required_unit,
        "pantry_quantity": float(pantry),
        "remaining_quantity": float(remaining),
        "packs_needed": packs_needed,
        "purchase_quantity": float(purchase),
        "excess_quantity": float(excess),
        "purchase_unit": required_unit,
    }
