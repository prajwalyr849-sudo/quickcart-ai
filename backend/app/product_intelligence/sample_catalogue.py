"""Sample product catalogue for QuickCart AI demonstration.

Contains 50 representative Indian grocery products across common categories.
Used as demo data when live marketplace APIs (Blinkit, Zepto, Instamart) are
unavailable or when QUICKCOMMERCE_API_KEY is not configured.

Each product includes:
- name: Product name in Indian grocery context
- brand: Common Indian brand or "Generic"
- price: Approximate price in INR (demonstration prices only)
- availability: Stock status
- link: Demo product link
- image: Demo image placeholder
- pack_size: Package size/weight
- tags: Semantic tags for matching
- category: Product category
"""

from typing import List, Dict, Any, Optional

#: Full sample catalogue of 50 Indian grocery products
SAMPLE_CATALOGUE: List[Dict[str, Any]] = [
    {
        "id": 1,
        "name": "Amul Cow Milk - 1L",
        "brand": "Amul",
        "price": 52.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/amul-milk-1l",
        "image": "https://quickcommerce.example.com/images/amul-milk-1l.jpg",
        "pack_size": "1L",
        "tags": ["milk", "dairy", "amul", "cow"],
        "category": "dairy",
    },
    {
        "id": 2,
        "name": "Mother Dairy Toned Milk - 1L",
        "brand": "Mother Dairy",
        "price": 48.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/mother-dairy-toned-milk-1l",
        "image": "https://quickcommerce.example.com/images/mother-dairy-toned-milk-1l.jpg",
        "pack_size": "1L",
        "tags": ["milk", "dairy", "mother-dairy", "toned"],
        "category": "dairy",
    },
    {
        "id": 3,
        "name": "Eggs - Dozen",
        "brand": "Local Farm",
        "price": 75.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/eggs-dozen",
        "image": "https://quickcommerce.example.com/images/eggs-dozen.jpg",
        "pack_size": "Dozen",
        "tags": ["eggs", "protein", "food"],
        "category": "protein",
    },
    {
        "id": 4,
        "name": "Fresh Chicken - 1kg",
        "brand": "Local Butcher",
        "price": 380.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/fresh-chicken-1kg",
        "image": "https://quickcommerce.example.com/images/fresh-chicken-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["chicken", "meat", "protein"],
        "category": "meat",
    },
    {
        "id": 5,
        "name": "Mutton - 1kg",
        "brand": "Local Butcher",
        "price": 650.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/mutton-1kg",
        "image": "https://quickcommerce.example.com/images/mutton-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["mutton", "meat", "protein"],
        "category": "meat",
    },
    {
        "id": 6,
        "name": "Basmati Rice - 1kg",
        "brand": "Tata Svasti",
        "price": 120.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/basmati-rice-1kg",
        "image": "https://quickcommerce.example.com/images/basmati-rice-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["rice", "basmati", "grain", "tata"],
        "category": "grains",
    },
    {
        "id": 7,
        "name": "Sona Masuri Rice - 1kg",
        "brand": "Krishna Food",
        "price": 95.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/sona-masuri-rice-1kg",
        "image": "https://quickcommerce.example.com/images/sona-masuri-rice-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["rice", "sona", "masuri", "grain"],
        "category": "grains",
    },
    {
        "id": 8,
        "name": "Arhar Dal - 1kg",
        "brand": "Aashirvaad",
        "price": 140.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/arhar-dal-1kg",
        "image": "https://quickcommerce.example.com/images/arhar-dal-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["dal", "pigeon-pea", " lentil", "aashirvaad"],
        "category": "pulses",
    },
    {
        "id": 9,
        "name": "Moong Dal - 1kg",
        "brand": "Tata Svasti",
        "price": 110.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/moong-dal-1kg",
        "image": "https://quickcommerce.example.com/images/moong-dal-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["dal", "mung-bean", "lentil", "healthy"],
        "category": "pulses",
    },
    {
        "id": 10,
        "name": "Masoor Dal - 1kg",
        "brand": "Aashirvaad",
        "price": 100.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/masoor-dal-1kg",
        "image": "https://quickcommerce.example.com/images/masoor-dal-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["dal", "red-lentil", "lentil"],
        "category": "pulses",
    },
    {
        "id": 11,
        "name": "Chana Dal - 1kg",
        "brand": "Local",
        "price": 115.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/chana-dal-1kg",
        "image": "https://quickcommerce.example.com/images/chana-dal-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["dal", "bengal-gram", "chickpea-lentil"],
        "category": "pulses",
    },
    {
        "id": 12,
        "name": "White Sugar - 1kg",
        "brand": "Tata Sugar",
        "price": 45.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/white-sugar-1kg",
        "image": "https://quickcommerce.example.com/images/white-sugar-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["sugar", "sweet", "tata"],
        "category": "essentials",
    },
    {
        "id": 13,
        "name": "Jaggery - 500g",
        "brand": "Local",
        "price": 60.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/jaggery-500g",
        "image": "https://quickcommerce.example.com/images/jaggery-500g.jpg",
        "pack_size": "500g",
        "tags": ["jaggery", "gur", "natural-sweetener"],
        "category": "essentials",
    },
    {
        "id": 14,
        "name": "Mustard Oil - 1L",
        "brand": "Fortune",
        "price": 180.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/mustard-oil-1l",
        "image": "https://quickcommerce.example.com/images/mustard-oil-1l.jpg",
        "pack_size": "1L",
        "tags": ["mustard-oil", "cooking-oil", "fortune"],
        "category": "oils",
    },
    {
        "id": 15,
        "name": "Groundnut Oil - 1L",
        "brand": "Dhara",
        "price": 200.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/groundnut-oil-1l",
        "image": "https://quickcommerce.example.com/images/groundnut-oil-1l.jpg",
        "pack_size": "1L",
        "tags": ["groundnut-oil", "cooking-oil", "dhara"],
        "category": "oils",
    },
    {
        "id": 16,
        "name": "Refined Sunflower Oil - 1L",
        "brand": "Patanjali",
        "price": 190.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/refined-sunflower-oil-1l",
        "image": "https://quickcommerce.example.com/images/refined-sunflower-oil-1l.jpg",
        "pack_size": "1L",
        "tags": ["sunflower-oil", "cooking-oil", "patanjali"],
        "category": "oils",
    },
    {
        "id": 17,
        "name": "Salt - Iodised - 1kg",
        "brand": "Tata Salt",
        "price": 20.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/salt-iodised-1kg",
        "image": "https://quickcommerce.example.com/images/salt-iodised-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["salt", "iodised", "tata"],
        "category": "essentials",
    },
    {
        "id": 18,
        "name": "Red Chilli Powder - 100g",
        "brand": "Everest",
        "price": 35.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/red-chilli-powder-100g",
        "image": "https://quickcommerce.example.com/images/red-chilli-powder-100g.jpg",
        "pack_size": "100g",
        "tags": ["red-chilli", "powder", "spice", "everest"],
        "category": "spices",
    },
    {
        "id": 19,
        "name": "Turmeric Powder - 100g",
        "brand": "Everest",
        "price": 40.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/turmeric-powder-100g",
        "image": "https://quickcommerce.example.com/images/turmeric-powder-100g.jpg",
        "pack_size": "100g",
        "tags": ["turmeric", "haldi", "powder", "spice", "everest"],
        "category": "spices",
    },
    {
        "id": 20,
        "name": "Coriander Powder - 100g",
        "brand": "Everest",
        "price": 30.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/coriander-powder-100g",
        "image": "https://quickcommerce.example.com/images/coriander-powder-100g.jpg",
        "pack_size": "100g",
        "tags": ["coriander", "powder", "spice", "everest"],
        "category": "spices",
    },
    {
        "id": 21,
        "name": "Garam Masala - 50g",
        "brand": "Everest",
        "price": 45.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/garam-masala-50g",
        "image": "https://quickcommerce.example.com/images/garam-masala-50g.jpg",
        "pack_size": "50g",
        "tags": ["garam-masala", "spice-blend", "everest"],
        "category": "spices",
    },
    {
        "id": 22,
        "name": "Cumin Seeds - 100g",
        "brand": "Local",
        "price": 80.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/cumin-seeds-100g",
        "image": "https://quickcommerce.example.com/images/cumin-seeds-100g.jpg",
        "pack_size": "100g",
        "tags": ["cumin", "jeera", "seeds", "spice"],
        "category": "spices",
    },
    {
        "id": 23,
        "name": "Black Pepper - 50g",
        "brand": "Local",
        "price": 120.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/black-pepper-50g",
        "image": "https://quickcommerce.example.com/images/black-pepper-50g.jpg",
        "pack_size": "50g",
        "tags": ["black-pepper", "kali-mirch", "spice"],
        "category": "spices",
    },
    {
        "id": 24,
        "name": "Tea Leaves - 100g",
        "brand": "Tata Tea",
        "price": 150.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/tea-leaves-100g",
        "image": "https://quickcommerce.example.com/images/tea-leaves-100g.jpg",
        "pack_size": "100g",
        "tags": ["tea", "tea-leaves", "tata-tea", "beverages"],
        "category": "beverages",
    },
    {
        "id": 25,
        "name": "Coffee Powder - 100g",
        "brand": "Nescafe",
        "price": 200.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/coffee-powder-100g",
        "image": "https://quickcommerce.example.com/images/coffee-powder-100g.jpg",
        "pack_size": "100g",
        "tags": ["coffee", "coffee-powder", "nescafe", "beverages"],
        "category": "beverages",
    },
    {
        "id": 26,
        "name": "Amul Butter - 100g",
        "brand": "Amul",
        "price": 55.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/amul-butter-100g",
        "image": "https://quickcommerce.example.com/images/amul-butter-100g.jpg",
        "pack_size": "100g",
        "tags": ["butter", "amul", "dairy"],
        "category": "dairy",
    },
    {
        "id": 27,
        "name": "Fresh Bread - 400g",
        "brand": "_local_bakery",
        "price": 45.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/fresh-bread-400g",
        "image": "https://quickcommerce.example.com/images/fresh-bread-400g.jpg",
        "pack_size": "400g",
        "tags": ["bread", "bakery", "fresh"],
        "category": "bakery",
    },
    {
        "id": 28,
        "name": "White Rice - 1kg",
        "brand": "Local",
        "price": 85.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/white-rice-1kg",
        "image": "https://quickcommerce.example.com/images/white-rice-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["rice", "white-rice", "grain"],
        "category": "grains",
    },
    {
        "id": 29,
        "name": "Atta - Whole Wheat - 1kg",
        "brand": "Aashirvaad",
        "price": 95.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/atta-whole-wheat-1kg",
        "image": "https://quickcommerce.example.com/images/atta-whole-wheat-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["atta", "whole-wheat", "flour", "aashirvaad"],
        "category": "grains",
    },
    {
        "id": 30,
        "name": "Besan (Gram Flour) - 1kg",
        "brand": "Local",
        "price": 130.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/besan-1kg",
        "image": "https://quickcommerce.example.com/images/besan-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["besan", "gram-flour", "chickpea-flour"],
        "category": "pulses",
    },
    {
        "id": 31,
        "name": "Pickle - Mixed - 500g",
        "brand": "Mothers Recipe",
        "price": 120.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/pickle-mixed-500g",
        "image": "https://quickcommerce.example.com/images/pickle-mixed-500g.jpg",
        "pack_size": "500g",
        "tags": ["pickle", "mixed", "mothers-recipe", "condiment"],
        "category": "condiments",
    },
    {
        "id": 32,
        "name": "Tomato Ketchup - 500ml",
        "brand": "Kissan",
        "price": 85.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/tomato-ketchup-500ml",
        "image": "https://quickcommerce.example.com/images/tomato-ketchup-500ml.jpg",
        "pack_size": "500ml",
        "tags": ["ketchup", "tomato", "condiment", "kissan"],
        "category": "condiments",
    },
    {
        "id": 33,
        "name": "Amchoor Powder - 100g",
        "brand": "Everest",
        "price": 45.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/amchoor-powder-100g",
        "image": "https://quickcommerce.example.com/images/amchoor-powder-100g.jpg",
        "pack_size": "100g",
        "tags": ["amchoor", "dry-mango-powder", "spice", "everest"],
        "category": "spices",
    },
    {
        "id": 34,
        "name": "Saffron - 1g",
        "brand": "Local",
        "price": 800.0,
        "availability": "low_stock",
        "link": "https://quickcommerce.example.com/products/saffron-1g",
        "image": "https://quickcommerce.example.com/images/saffron-1g.jpg",
        "pack_size": "1g",
        "tags": ["saffron", "kesar", "spice", "premium"],
        "category": "spices",
    },
    {
        "id": 35,
        "name": "Honey - 250ml",
        "brand": "Dabur",
        "price": 350.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/honey-250ml",
        "image": "https://quickcommerce.example.com/images/honey-250ml.jpg",
        "pack_size": "250ml",
        "tags": ["honey", "dabur", "natural", "health"],
        "category": "health",
    },
    {
        "id": 36,
        "name": "Soap - Bath - 100g",
        "brand": "Lifebuoy",
        "price": 30.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/soap-bath-100g",
        "image": "https://quickcommerce.example.com/images/soap-bath-100g.jpg",
        "pack_size": "100g",
        "tags": ["soap", "bath", "lifebuoy", "hygiene"],
        "category": "hygiene",
    },
    {
        "id": 37,
        "name": "Shampoo - 200ml",
        "brand": "Head & Shoulders",
        "price": 220.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/shampoo-200ml",
        "image": "https://quickcommerce.example.com/images/shampoo-200ml.jpg",
        "pack_size": "200ml",
        "tags": ["shampoo", "head-shoulders", "hair-care"],
        "category": "hygiene",
    },
    {
        "id": 38,
        "name": "Toothpaste - 100ml",
        "brand": "Colgate",
        "price": 140.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/toothpaste-100ml",
        "image": "https://quickcommerce.example.com/images/toothpaste-100ml.jpg",
        "pack_size": "100ml",
        "tags": ["toothpaste", "colgate", "oral-care"],
        "category": "hygiene",
    },
    {
        "id": 39,
        "name": "Washing Powder - 1kg",
        "brand": "Ariel",
        "price": 250.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/washing-powder-1kg",
        "image": "https://quickcommerce.example.com/images/washing-powder-1kg.jpg",
        "pack_size": "1kg",
        "tags": ["washing-powder", "detergent", "ariel"],
        "category": "hygiene",
    },
    {
        "id": 40,
        "name": "Biscuits - Marie - 200g",
        "brand": "Britannia",
        "price": 40.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/biscuits-marie-200g",
        "image": "https://quickcommerce.example.com/images/biscuits-marie-200g.jpg",
        "pack_size": "200g",
        "tags": ["biscuits", "marie", "britannia", "snacks"],
        "category": "snacks",
    },
    {
        "id": 41,
        "name": "Chips - Potato - 50g",
        "brand": "Lays",
        "price": 25.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/chips-lays-50g",
        "image": "https://quickcommerce.example.com/images/chips-lays-50g.jpg",
        "pack_size": "50g",
        "tags": ["chips", "potato", "lays", "snacks"],
        "category": "snacks",
    },
    {
        "id": 42,
        "name": "Chocolate - Diary Milk - 100g",
        "brand": "Cadbury",
        "price": 55.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/chocolate-dairy-milk-100g",
        "image": "https://quickcommerce.example.com/images/chocolate-dairy-milk-100g.jpg",
        "pack_size": "100g",
        "tags": ["chocolate", "dairy-milk", "cadbury", "sweets"],
        "category": "sweets",
    },
    {
        "id": 43,
        "name": "Pickle - Lemon - 200g",
        "brand": "Mothers Recipe",
        "price": 100.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/pickle-lemon-200g",
        "image": "https://quickcommerce.example.com/images/pickle-lemon-200g.jpg",
        "pack_size": "200g",
        "tags": ["pickle", "lemon", "condiment", "mothers-recipe"],
        "category": "condiments",
    },
    {
        "id": 44,
        "name": "Vinegar - 500ml",
        "brand": "Local",
        "price": 80.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/vinegar-500ml",
        "image": "https://quickcommerce.example.com/images/vinegar-500ml.jpg",
        "pack_size": "500ml",
        "tags": ["vinegar", "cooking", "pickling"],
        "category": "essentials",
    },
    {
        "id": 45,
        "name": "Baking Soda - 500g",
        "brand": "Local",
        "price": 60.0,
        "availability": "in_stock",
        "link": "https://quickcommerce.example.com/products/baking-soda-500g",
        "image": "https://quickcommerce.example.com/images/baking-soda-500g.jpg",
        "pack_size": "500g",
        "tags": ["baking-soda", "cooking", "cleaning"],
        "category": "essentials",
    },
    {
        "id": 46,
        "name": "Cling Film - 1 roll",
        "brand": "Local",
        "availability": "in_stock",
        "price": 45.0,
        "link": "https://quickcommerce.example.com/products/cling-film-1-roll",
        "image": "https://quickcommerce.example.com/images/cling-film-1-roll.jpg",
        "pack_size": "1 roll",
        "tags": ["cling-film", "plastic-wrap", "food-storage"],
        "category": "hygiene",
    },
    {
        "id": 47,
        "name": "Aluminium Foil - 1 roll",
        "brand": "Local",
        "availability": "in_stock",
        "price": 75.0,
        "link": "https://quickcommerce.example.com/products/aluminium-foil-1-roll",
        "image": "https://quickcommerce.example.com/images/aluminium-foil-1-roll.jpg",
        "pack_size": "1 roll",
        "tags": ["aluminium-foil", "food-storage", "cooking"],
        "category": "hygiene",
    },
    {
        "id": 48,
        "name": "Trash Bags - 10s",
        "brand": "Local",
        "availability": "in_stock",
        "price": 120.0,
        "link": "https://quickcommerce.example.com/products/trash-bags-10s",
        "image": "https://quickcommerce.example.com/images/trash-bags-10s.jpg",
        "pack_size": "10s",
        "tags": ["trash-bags", "garbage-bags", "cleaning"],
        "category": "hygiene",
    },
    {
        "id": 49,
        "name": "Wet Wipes - 80s",
        "brand": "Local",
        "availability": "in_stock",
        "price": 100.0,
        "link": "https://quickcommerce.example.com/products/wet-wipes-80s",
        "image": "https://quickcommerce.example.com/images/wet-wipes-80s.jpg",
        "pack_size": "80s",
        "tags": ["wet-wipes", "cleaning", "hygiene"],
        "category": "hygiene",
    },
    {
        "id": 50,
        "name": "Paper Plates - 20s",
        "brand": "Local",
        "availability": "in_stock",
        "price": 80.0,
        "link": "https://quickcommerce.example.com/products/paper-plates-20s",
        "image": "https://quickcommerce.example.com/images/paper-plates-20s.jpg",
        "pack_size": "20s",
        "tags": ["paper-plates", "disposable", "catering"],
        "category": "hygiene",
    },
]


def load_sample_catalogue() -> List[Dict[str, Any]]:
    """Load the full sample product catalogue.

    Returns:
        List of product dictionaries, each containing product details
        including id, name, brand, price, availability, link, image,
        pack_size, tags, and category.

    Note:
        This is demo/sample data for exhibition purposes. Prices are
        illustrative and not reflective of current marketplace rates.
    """
    return SAMPLE_CATALOGUE.copy()


def get_products_by_category(category: str) -> List[Dict[str, Any]]:
    """Filter products by category.

    Args:
        category: The product category to filter by (e.g., "dairy", "grains",
                  "spices", "pulses").

    Returns:
        List of products matching the specified category.
    """
    category_lower = category.lower()
    return [
        p for p in SAMPLE_CATALOGUE
        if p.get("category", "").lower() == category_lower
    ]


def get_products_by_name(name_query: str) -> List[Dict[str, Any]]:
    """Find products matching a name query.

    Uses simple substring matching for demo purposes. For semantic matching,
    use the sentence-transformers + FAISS pipeline.

    Args:
        name_query: Substring to match against product names.

    Returns:
        List of products whose names contain the query string.
    """
    name_lower = name_query.lower()
    return [
        p for p in SAMPLE_CATALOGUE
        if name_lower in p.get("name", "").lower()
    ]


def get_products_by_tag(tag_query: str) -> List[Dict[str, Any]]:
    """Find products matching a tag query.

    Args:
        tag_query: Tag substring to match against product tags.

    Returns:
        List of products whose tags contain the query string.
    """
    tag_lower = tag_query.lower()
    results = []
    for p in SAMPLE_CATALOGUE:
        tags = p.get("tags", [])
        if any(tag_lower in t.lower() for t in tags):
            results.append(p)
    return results


def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
    """Get a product by its ID from the sample catalogue.

    Args:
        product_id: The product ID to look up.

    Returns:
        Product dictionary if found, None otherwise.
    """
    for p in SAMPLE_CATALOGUE:
        if p.get("id") == product_id:
            return p
    return None


#: Category names for reference
CATEGORIES = [
    "dairy",
    "grains",
    "pulses",
    "spices",
    "oils",
    "essentials",
    "beverages",
    "bakery",
    "condiments",
    "health",
    "hygiene",
    "snacks",
    "sweets",
]


def get_category_products_count(category: str) -> int:
    """Get the number of products in a given category.

    Args:
        category: The product category.

    Returns:
        Count of products in that category.
    """
    return len(get_products_by_category(category))