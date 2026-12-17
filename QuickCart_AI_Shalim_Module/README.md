# QuickCart AI – Grocery Understanding Module (Shalim)

## Purpose
This module normalizes grocery measurement units, deducts existing pantry stock, and calculates the quantity and number of packs to purchase.

## Supported units
- Mass: `g`, `kg`
- Volume: `ml`, `l`
- Count: `piece`

Mass, volume, and count are separate dimensions. The module does not convert between them (for example, kg to litres) because that would require product-specific density information.

## Project structure
```text
QuickCart_AI_Shalim_Module/
├── grocery_understanding/
│   ├── __init__.py
│   ├── quantity_normalizer.py
│   ├── schemas.py
│   └── api.py
├── tests/
│   └── test_quantity_normalizer.py
├── docs/
│   └── sample_request.json
├── requirements.txt
└── README.md
```

## Setup
```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run unit tests
From the project root:
```bash
python -m unittest discover -s tests -v
```

## Run API
```bash
uvicorn grocery_understanding.api:app --reload
```
Open `http://127.0.0.1:8000/docs` to try the endpoint.

## Example
Request:
```json
{
  "item_name": "Rice",
  "required_quantity": 2,
  "required_unit": "kg",
  "pantry_quantity": 500,
  "pantry_unit": "g",
  "pack_quantity": 1,
  "pack_unit": "kg"
}
```
Expected calculation: 2 kg required - 0.5 kg in pantry = 1.5 kg remaining. With 1 kg packs, 2 packs are needed; actual purchase is 2 kg and excess is 0.5 kg.

## API endpoints
- `GET /health`: health check
- `POST /normalize`: quantity normalization and purchase calculation
- `GET /docs`: interactive Swagger API documentation

## Integration contract
The module accepts structured JSON and returns normalized quantities. Confirm exact field names and unit conventions with the team before merging. The downstream product-matching/basket-optimization module should receive `remaining_quantity`, `purchase_quantity`, and pack information separately.

## Limitations and assumptions
- Product-specific conversions such as one packet to grams are not guessed. Supply a known pack quantity and unit.
- Density conversions (kg to litres) are unsupported without reliable product data.
- The initial unit set is intentionally small and can be extended with reviewed aliases.
- Pack rounding assumes packs are indivisible and all packs have the same size.
