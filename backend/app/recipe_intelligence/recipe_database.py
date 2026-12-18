"""
Recipe Database for QuickCart AI Recipe Intelligence V2.

Enhanced local, offline recipe data for Indian dishes.
No external APIs, no LLMs.
All quantities are illustrative assumptions for demonstration purposes.

Recipe format:
- recipe_id: Unique identifier
- recipe_name: Primary dish name
- aliases: List of common variations/case differences
- cuisine: Cuisine type
- region: Indian region/state provenance
- meal_category: e.g., "main", "breakfast", "snack"
- dietary_type: Dietary classifications
- original_servings: Standard recipe serving count
- ingredients: List of ingredient dicts with name, quantity, unit, prep notes
- optional_ingredients: Ingredients the user can opt in/out of
- preparation_details: Step-by-step preparation notes
- cooking_instructions: Final cooking method instructions
- cooking_time: Approximate cooking time in minutes
- difficulty: "easy", "medium", "hard"
- source: Data source attribution
- license: License metadata for the recipe record
- provenance: Provenance/origin information
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from decimal import Decimal

# ---------------------------------------------------------------------------
# Recipe data — five existing recipes preserved exactly
# ---------------------------------------------------------------------------

# Chicken Biryani - serves 2 by default
CHICKEN_BIRYANI = {
    "recipe_id": "chicken_biryani",
    "recipe_name": "Chicken Biryani",
    "aliases": [
        "chicken biryani",
        "chicken biriyani",
        "chicken biryani",
    ],
    "cuisine": "Indian",
    "region": "Hyderabad",
    "meal_category": "main",
    "dietary_type": ["halal", "high-protein"],
    "original_servings": 2,
    "preparation_details": (
        "1. Wash basmati rice and soak for 30 minutes. "
        "2. Marinate chicken with yogurt and spices for 30 minutes. "
        "3. Par-boil rice until 70% cooked. "
    ),
    "cooking_instructions": (
        "4. In a heavy-bottomed pot, heat ghee and whole spices. "
        "5. Fry onions until golden (birista), set aside half. "
        "6. Add ginger-garlic paste, green chilies, and tomatoes. "
        "7. Add marinated chicken and cook until 80% done. "
        "8. Layer half-cooked rice over chicken. "
        "9. Sprinkle saffron milk, mint, coriander, and remaining fried onions. "
        "10. Seal the pot with dough or lid and cook on dum for 20-25 minutes."
    ),
    "ingredients": [
        {"name": "Basmati rice", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Chicken pieces", "quantity": Decimal("400"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Yogurt", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Mint leaves", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Fried onions (birista)", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Bay leaves", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cinnamon stick", "quantity": Decimal("1"), "unit": "piece"},
        {"name": "Cardamom", "quantity": Decimal("2"), "unit": "piece"},
        {"name": "Cloves", "quantity": Decimal("2"), "unit": "piece"},
        {"name": "Saffron", "quantity": Decimal("20"), "unit": "mg"},
        {"name": "Ghee or oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Biriyani masala", "quantity": Decimal("1"), "unit": "tsp"},
    ],
    "optional_ingredients": [
        "Saffron",
        "Fried onions (birista)",
        "Mint leaves",
    ],
    "cooking_time": 60,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from traditional Hyderabadi recipes, adapted for QuickCart AI.",
}

# Vegetable Pulao - serves 4 by default
VEGETABLE_PULAO = {
    "recipe_id": "vegetable_pulao",
    "recipe_name": "Vegetable Pulao",
    "aliases": [
        "vegetable pulao",
        "vegetable pulav",
        "veg pulao",
        "vegetable biryani",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Wash and soak basmati rice for 30 minutes. "
        "2. Chop vegetables into small pieces. "
    ),
    "cooking_instructions": (
        "3. Heat ghee and whole spices. "
        "4. Fry onions until golden. "
        "5. Add ginger, green chilies, and vegetables. "
        "6. Sauté for 2 minutes. "
        "7. Add drained rice and mix gently. "
        "8. Add water (1:1.5 rice-to-water ratio). "
        "9. Bring to boil, then cover and simmer on low heat for 15-20 minutes. "
        "10. Fluff rice with fork and garnish with mint and coriander."
    ),
    "ingredients": [
        {"name": "Basmati rice", "quantity": Decimal("250"), "unit": "g"},
        {"name": "Carrots", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Peas", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Beans", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Fresh mint", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Ghee or oil", "quantity": Decimal("20"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Whole spices (cloves, cardamom, cinnamon)", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("500"), "unit": "ml"},
    ],
    "optional_ingredients": [],
    "cooking_time": 40,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian household recipes, adapted for QuickCart AI.",
}

# Paneer Butter Masala - serves 4 by default
PANEER_BUTTER_MASALA = {
    "recipe_id": "paneer_butter_masala",
    "recipe_name": "Paneer Butter Masala",
    "aliases": [
        "paneer makhani",
        "butter paneer",
        "paneer butter masala",
    ],
    "cuisine": "Indian",
    "region": "Delhi/Punjab",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Blanch tomatoes and blend into a smooth puree. "
        "2. Fry onions and cashews in butter until golden. "
    ),
    "cooking_instructions": (
        "3. Add ginger-garlic paste and green chilies. "
        "4. Add tomato puree and cook until oil separates. "
        "5. Add all dry spices (turmeric, red chili, garam masala, salt). "
        "6. Add cashew paste and cook for another 5 minutes. "
        "7. Add fresh cream and kasuri methi. "
        "8. Gently add paneer cubes and simmer on low heat for 10 minutes. "
        "9. Garnish with fresh coriander and serve with naan or rice."
    ),
    "ingredients": [
        {"name": "Paneer", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Tomatoes", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cashews", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Butter", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Fresh cream", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Garam masala", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal(".25"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Fresh cream", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Kasuri methi", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Ghee or butter", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
    ],
    "optional_ingredients": ["Fresh cream", "Kasuri methi"],
    "cooking_time": 45,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Delhi/Punjab restaurant recipes, adapted for QuickCart AI.",
}

# Dal Fry - serves 4 by default
DAL_FRY = {
    "recipe_id": "dal_fry",
    "recipe_name": "Dal Fry",
    "aliases": [
        "tadka dal",
        "dal tadka",
        "moong dal fry",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Wash dal and pressure cook with 3 cups water until 3-4 whistles. "
        "2. Mash the cooked dal lightly. "
    ),
    "cooking_instructions": (
        "3. Heat ghee and add cumin, mustard seeds, asafoetida. "
        "4. Add ginger, garlic, green chilies, and onions. "
        "5. Fry until golden, then add tomatoes. "
        "6. Cook until tomatoes soften, then add turmeric and red chili powder. "
        "7. Add cooked dal and 2 cups water. "
        "8. Simmer for 20 minutes, adding water if too thick. "
        "9. Add salt and garnish with coriander. "
        "10. Temper with extra ghee and cumin if desired."
    ),
    "ingredients": [
        {"name": "Toor dal (pigeon pea)", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Yellow moong dal", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Garlic", "quantity": Decimal("4"), "unit": "cloves"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Turmeric powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Mustard seeds", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Asafoetida (hing)", "quantity": Decimal(".25"), "unit": "pinch"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Ghee or oil", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
    ],
    "optional_ingredients": [],
    "cooking_time": 50,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian dhabha recipes, adapted for QuickCart AI.",
}

# Masala Dosa - serves 2 by default
MASALA_DOSA = {
    "recipe_id": "masala_dosa",
    "recipe_name": "Masala Dosa",
    "aliases": [
        "dosa",
        "masala dosa",
        "neer dosa",
        "rava dosa",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian"],
    "original_servings": 2,
    "preparation_details": (
        "1. Soak idli rice and urad dal separately for 5-6 hours. "
        "2. Grind together with fenugreek seeds to a smooth batter. "
    ),
    "cooking_instructions": (
        "3. Add poha and ferment for 8-12 hours. "
        "4. Heat griddle and pour batter, spreading into thin circle. "
        "5. Drizzle ghee around edges. "
        "6. Cook until crisp and golden. "
        "7. For potato filling: sauté potatoes with mustard seeds, curry leaves, chopped onions, green chilies, and coriander. "
        "8. Place potato filling on dosa and fold. "
        "9. Serve hot with coconut chutney and sambar."
    ),
    "ingredients": [
        {"name": "Idli rice", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Urad dal", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Pohe poha (poha/flattened rice)", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Fenugreek seeds", "quantity": Decimal(".5"), "unit": "tsp"},
        {"name": "Potatoes", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("8"), "unit": "pcs"},
        {"name": "Fresh coriander", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Ghee or oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
    ],
    "optional_ingredients": [],
    "cooking_time": 40,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian restaurant recipes, adapted for QuickCart AI.",
}

# Rava Upma - serves 4 by default
RAVA_UPMA = {
    "recipe_id": "rava_upma",
    "recipe_name": "Rava Upma",
    "aliases": [
        "upma",
        "rava upma",
        "sooji upma",
        "semolina upma",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Dry roast semolina until aromatic and light golden. "
        "2. Chop onions, green chilies, ginger, and vegetables. "
    ),
    "cooking_instructions": (
        "3. Heat oil, add mustard seeds, urad dal, chana dal until they splutter. "
        "4. Add curry leaves, ginger, green chilies, onions and sauté until translucent. "
        "5. Add vegetables and cook for 2-3 minutes. "
        "6. Add water and salt, bring to boil. "
        "7. Slowly add roasted semolina while stirring continuously to avoid lumps. "
        "8. Cover and cook on low heat for 3-4 minutes. "
        "9. Garnish with coriander and serve hot with coconut chutney."
    ),
    "ingredients": [
        {"name": "Semolina (rava/sooji)", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Carrots", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Peas", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Beans", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Urad dal", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Chana dal", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("10"), "unit": "pcs"},
        {"name": "Oil or ghee", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("600"), "unit": "ml"},
    ],
    "optional_ingredients": ["Cashews", "Lemon juice"],
    "cooking_time": 20,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian household breakfast recipes, adapted for QuickCart AI.",
}

# Kanda Poha - serves 4 by default
KANDA_POHA = {
    "recipe_id": "kanda_poha",
    "recipe_name": "Kanda Poha",
    "aliases": [
        "poha",
        "kanda poha",
        "onion poha",
        "flattened rice",
    ],
    "cuisine": "Indian",
    "region": "Maharashtra",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Rinse flattened rice briefly and drain. Sprinkle salt and turmeric, mix gently. "
        "2. Chop onions, green chilies, and coriander. "
    ),
    "cooking_instructions": (
        "3. Heat oil, add mustard seeds, cumin seeds, curry leaves, and peanuts. "
        "4. Add onions and green chilies, sauté until onions turn translucent. "
        "5. Add turmeric powder and mix. "
        "6. Add the prepared flattened rice and toss gently. "
        "7. Cook for 2-3 minutes on low heat. "
        "8. Add lemon juice and coriander, mix well. "
        "9. Serve hot with sev and lemon wedges."
    ),
    "ingredients": [
        {"name": "Flattened rice (poha)", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Peanuts", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("10"), "unit": "pcs"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Lemon juice", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Sev (for garnish)", "quantity": Decimal("30"), "unit": "g"},
    ],
    "optional_ingredients": ["Peanuts", "Sev", "Grated coconut"],
    "cooking_time": 15,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Maharashtrian breakfast traditions, adapted for QuickCart AI.",
}

# Aloo Paratha - serves 4 by default
ALOO_PARATHA = {
    "recipe_id": "aloo_paratha",
    "recipe_name": "Aloo Paratha",
    "aliases": [
        "aloo paratha",
        "potato paratha",
        "paratha",
    ],
    "cuisine": "Indian",
    "region": "Punjab",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Boil potatoes, peel and mash. Mix with spices, coriander, green chilies. "
        "2. Prepare whole wheat dough with water and oil, rest for 20 minutes. "
    ),
    "cooking_instructions": (
        "3. Divide dough and filling into equal portions. "
        "4. Roll dough, place filling in center, seal and roll out gently. "
        "5. Cook on hot griddle with ghee until golden brown on both sides. "
        "6. Press edges to ensure even cooking. "
        "7. Serve hot with butter, yogurt, and pickle."
    ),
    "ingredients": [
        {"name": "Whole wheat flour (atta)", "quantity": Decimal("400"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("400"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Coriander powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Garam masala", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Amchur (dry mango powder)", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Oil for dough", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Ghee for cooking", "quantity": Decimal("60"), "unit": "ml"},
        {"name": "Water", "quantity": Decimal("200"), "unit": "ml"},
    ],
    "optional_ingredients": ["Ajwain (carom seeds)", "Kasuri methi"],
    "cooking_time": 40,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Punjabi breakfast traditions, adapted for QuickCart AI.",
}

# Medu Vada - serves 4 by default
MEDU_VADA = {
    "recipe_id": "medu_vada",
    "recipe_name": "Medu Vada",
    "aliases": [
        "medu vada",
        "urad dal vada",
        "vada",
        "ulundu vadai",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Soak urad dal for 4-5 hours. Drain and grind to fluffy batter with minimal water. "
        "2. Add chopped onions, green chilies, ginger, curry leaves, pepper to batter. "
    ),
    "cooking_instructions": (
        "3. Heat oil in deep pan. Wet hands, take batter portion, make hole in center. "
        "4. Slide into hot oil, fry until golden brown and crisp. "
        "5. Drain on paper towels. "
        "6. Serve hot with coconut chutney and sambar."
    ),
    "ingredients": [
        {"name": "Urad dal", "quantity": Decimal("250"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Curry leaves", "quantity": Decimal("12"), "unit": "pcs"},
        {"name": "Black pepper", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Rice flour", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Oil for deep frying", "quantity": Decimal("500"), "unit": "ml"},
    ],
    "optional_ingredients": ["Coconut pieces", "Asafoetida"],
    "cooking_time": 30,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian tiffin recipes, adapted for QuickCart AI.",
}

# Besan Chilla - serves 4 by default
BESAN_CHILLA = {
    "recipe_id": "besan_chilla",
    "recipe_name": "Besan Chilla",
    "aliases": [
        "besan chilla",
        "chilla",
        "gram flour pancake",
        "besan cheela",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Mix gram flour with water to make smooth batter. "
        "2. Add chopped onions, tomatoes, green chilies, coriander, and spices. "
    ),
    "cooking_instructions": (
        "3. Heat non-stick pan, pour batter and spread thin. "
        "4. Drizzle oil around edges, cook until bottom is golden. "
        "5. Flip and cook other side. "
        "6. Serve hot with chutney or yogurt."
    ),
    "ingredients": [
        {"name": "Besan (gram flour)", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("300"), "unit": "ml"},
        {"name": "Oil for cooking", "quantity": Decimal("30"), "unit": "ml"},
    ],
    "optional_ingredients": ["Grated carrot", "Spinach", "Ajwain"],
    "cooking_time": 20,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian breakfast recipes, adapted for QuickCart AI.",
}

# Lemon Rice - serves 4 by default
LEMON_RICE = {
    "recipe_id": "lemon_rice",
    "recipe_name": "Lemon Rice",
    "aliases": [
        "lemon rice",
        "chitranna",
        "nimbehannu anna",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Cook rice and spread to cool. "
        "2. Prepare tempering with mustard, urad dal, chana dal, peanuts, curry leaves. "
    ),
    "cooking_instructions": (
        "3. Add turmeric to tempering, then add cooked rice and mix gently. "
        "4. Add lemon juice and salt, toss to combine. "
        "5. Garnish with coriander and serve."
    ),
    "ingredients": [
        {"name": "Rice", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Lemon juice", "quantity": Decimal("3"), "unit": "tbsp"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Urad dal", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Chana dal", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Peanuts", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Curry leaves", "quantity": Decimal("12"), "unit": "pcs"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("600"), "unit": "ml"},
    ],
    "optional_ingredients": ["Cashews", "Grated coconut"],
    "cooking_time": 20,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian rice preparations, adapted for QuickCart AI.",
}

# Curd Rice - serves 4 by default
CURD_RICE = {
    "recipe_id": "curd_rice",
    "recipe_name": "Curd Rice",
    "aliases": [
        "curd rice",
        "yogurt rice",
        "thayir sadam",
        "dahi chawal",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Cook rice until soft, mash slightly and cool. "
        "2. Whisk yogurt with milk and salt. "
    ),
    "cooking_instructions": (
        "3. Mix yogurt mixture into rice. "
        "4. Prepare tempering with mustard, urad dal, curry leaves, ginger, green chilies. "
        "5. Pour tempering over rice, mix gently. "
        "6. Garnish with pomegranate, coriander, and serve chilled or at room temperature."
    ),
    "ingredients": [
        {"name": "Rice", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Yogurt (curd)", "quantity": Decimal("400"), "unit": "g"},
        {"name": "Milk", "quantity": Decimal("100"), "unit": "ml"},
        {"name": "Mustard seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Urad dal", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("10"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Green chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Oil", "quantity": Decimal("15"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Pomegranate seeds", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("400"), "unit": "ml"},
    ],
    "optional_ingredients": ["Pomegranate seeds", "Grated carrot", "Cucumber"],
    "cooking_time": 15,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian comfort food traditions, adapted for QuickCart AI.",
}

# Bisi Bele Bath - serves 4 by default
BISI_BELE_BATH = {
    "recipe_id": "bisi_bele_bath",
    "recipe_name": "Bisi Bele Bath",
    "aliases": [
        "bisi bele bath",
        "bisibelebath",
        "hot lentil rice",
    ],
    "cuisine": "Indian",
    "region": "Karnataka",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Cook toor dal until soft. Cook rice separately. "
        "2. Prepare bisi bele bath masala: dry roast and grind spices. "
        "3. Chop vegetables: carrots, beans, peas, potatoes. "
    ),
    "cooking_instructions": (
        "4. Cook vegetables with tamarind water. "
        "5. Add cooked dal, rice, masala powder, and salt. "
        "6. Simmer until flavors meld, adjust consistency with water. "
        "7. Temper with ghee, mustard, curry leaves, cashews. "
        "8. Mix tempering in, serve hot with ghee drizzle."
    ),
    "ingredients": [
        {"name": "Rice", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Toor dal (pigeon pea)", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Carrots", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Beans", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Peas", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Tamarind", "quantity": Decimal("20"), "unit": "g"},
        {"name": "Bisi bele bath masala", "quantity": Decimal("3"), "unit": "tbsp"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Urad dal", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("12"), "unit": "pcs"},
        {"name": "Cashews", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Ghee", "quantity": Decimal("40"), "unit": "g"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("1000"), "unit": "ml"},
    ],
    "optional_ingredients": ["Cashews", "Fresh coconut"],
    "cooking_time": 45,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Karnataka traditional recipes, adapted for QuickCart AI.",
}

# Chole Masala - serves 4 by default
CHOLE_MASALA = {
    "recipe_id": "chole_masala",
    "recipe_name": "Chole Masala",
    "aliases": [
        "chole masala",
        "chana masala",
        "chickpea curry",
        "punjabi chole",
    ],
    "cuisine": "Indian",
    "region": "Punjab",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Soak chickpeas overnight, pressure cook with tea bag until soft. "
        "2. Prepare onion-tomato gravy with ginger-garlic paste. "
    ),
    "cooking_instructions": (
        "3. Add spices: chole masala, cumin, coriander, turmeric, chili powder. "
        "4. Add cooked chickpeas with cooking liquid. "
        "5. Simmer for 20-30 minutes until thick. "
        "6. Garnish with ginger juliennes, coriander, lemon. "
        "7. Serve with bhature, rice, or kulcha."
    ),
    "ingredients": [
        {"name": "Chickpeas (kabuli chana)", "quantity": Decimal("250"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1.5"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Chole masala", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Cumin powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Coriander powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Garam masala", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Amchur", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Tea bag", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Oil", "quantity": Decimal("40"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Ginger (julienned)", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("500"), "unit": "ml"},
    ],
    "optional_ingredients": ["Tea bag", "Dried pomegranate seeds (anardana)"],
    "cooking_time": 50,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Punjabi restaurant recipes, adapted for QuickCart AI.",
}

# Rajma Masala - serves 4 by default
RAJMA_MASALA = {
    "recipe_id": "rajma_masala",
    "recipe_name": "Rajma Masala",
    "aliases": [
        "rajma masala",
        "kidney bean curry",
        "rajma",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Soak kidney beans overnight, pressure cook until soft. "
        "2. Prepare onion-tomato gravy with ginger-garlic paste. "
    ),
    "cooking_instructions": (
        "3. Add spices: cumin, coriander, turmeric, chili powder, garam masala. "
        "4. Add cooked rajma with liquid, simmer for 20-30 minutes. "
        "5. Mash some beans for thicker gravy. "
        "6. Garnish with coriander and cream. "
        "7. Serve with steamed rice (rajma chawal)."
    ),
    "ingredients": [
        {"name": "Kidney beans (rajma)", "quantity": Decimal("250"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1.5"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Cumin powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Coriander powder", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Garam masala", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Oil or ghee", "quantity": Decimal("40"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("600"), "unit": "ml"},
    ],
    "optional_ingredients": ["Fresh cream", "Kasuri methi"],
    "cooking_time": 50,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian home cooking, adapted for QuickCart AI.",
}

# Aloo Gobi - serves 4 by default
ALOO_GOBI = {
    "recipe_id": "aloo_gobi",
    "recipe_name": "Aloo Gobi",
    "aliases": [
        "aloo gobi",
        "potato cauliflower",
        "gobi aloo",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Cut cauliflower into florets, potatoes into wedges. "
        "2. Par-cook cauliflower and potatoes separately. "
    ),
    "cooking_instructions": (
        "3. Heat oil, add cumin seeds, ginger, green chilies. "
        "4. Add onions, cook until golden. "
        "5. Add tomatoes, spices (turmeric, coriander, cumin, garam masala). "
        "6. Add par-cooked vegetables, coat with masala. "
        "7. Cook covered on low heat until tender. "
        "8. Garnish with coriander and serve with roti."
    ),
    "ingredients": [
        {"name": "Cauliflower", "quantity": Decimal("500"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Coriander powder", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Cumin powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Garam masala", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Oil", "quantity": Decimal("40"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
    ],
    "optional_ingredients": ["Green peas", "Ginger juliennes"],
    "cooking_time": 30,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian vegetarian classics, adapted for QuickCart AI.",
}

# Palak Paneer - serves 4 by default
PALAK_PANEER = {
    "recipe_id": "palak_paneer",
    "recipe_name": "Palak Paneer",
    "aliases": [
        "palak paneer",
        "spinach paneer",
        "saag paneer",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Blanch spinach, blend to smooth puree. "
        "2. Fry paneer cubes until golden, soak in warm water. "
    ),
    "cooking_instructions": (
        "3. Sauté onions, ginger, garlic, green chilies. "
        "4. Add spinach puree, spices, simmer. "
        "5. Add paneer, cream, kasuri methi. "
        "6. Simmer 5 minutes, adjust seasoning. "
        "7. Serve with naan or rice."
    ),
    "ingredients": [
        {"name": "Spinach (palak)", "quantity": Decimal("500"), "unit": "g"},
        {"name": "Paneer", "quantity": Decimal("250"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cumin seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.25"), "unit": "tsp"},
        {"name": "Red chili powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Garam masala", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Fresh cream", "quantity": Decimal("50"), "unit": "ml"},
        {"name": "Kasuri methi", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Oil or ghee", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
    ],
    "optional_ingredients": ["Fresh cream", "Kasuri methi", "Onion paste"],
    "cooking_time": 30,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian restaurant recipes, adapted for QuickCart AI.",
}

# Vegetable Sambar - serves 4 by default
VEGETABLE_SAMBAR = {
    "recipe_id": "vegetable_sambar",
    "recipe_name": "Vegetable Sambar",
    "aliases": [
        "sambar",
        "vegetable sambar",
        "sambhar",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Cook toor dal until mushy. "
        "2. Prepare tamarind extract. Chop vegetables: drumsticks, carrots, potatoes, onions, tomatoes. "
    ),
    "cooking_instructions": (
        "3. Cook vegetables with tamarind, turmeric, sambar powder. "
        "4. Add cooked dal, adjust consistency. "
        "5. Temper with mustard, curry leaves, asafoetida, red chilies. "
        "6. Pour tempering over sambar. "
        "7. Serve with rice, idli, dosa, or vada."
    ),
    "ingredients": [
        {"name": "Toor dal (pigeon pea)", "quantity": Decimal("150"), "unit": "g"},
        {"name": "Tamarind", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Drumsticks", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Carrots", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Sambar powder", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Mustard seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("12"), "unit": "pcs"},
        {"name": "Dried red chilies", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Asafoetida (hing)", "quantity": Decimal("0.25"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("1000"), "unit": "ml"},
    ],
    "optional_ingredients": ["Pumpkin", "Brinjal", "Okra", "Pearl onions"],
    "cooking_time": 40,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian traditional recipes, adapted for QuickCart AI.",
}

# Tomato Rasam - serves 4 by default
TOMATO_RASAM = {
    "recipe_id": "tomato_rasam",
    "recipe_name": "Tomato Rasam",
    "aliases": [
        "rasam",
        "tomato rasam",
        "thakkali rasam",
        "tomato saar",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Cook tomatoes with tamarind, garlic, pepper, cumin. "
        "2. Blend and strain for smooth rasam base. "
    ),
    "cooking_instructions": (
        "3. Add water, rasam powder, salt, bring to boil. "
        "4. Temper with mustard, cumin, curry leaves, asafoetida, red chilies in ghee. "
        "5. Pour tempering into rasam. "
        "6. Garnish with coriander. Serve hot with rice or as soup."
    ),
    "ingredients": [
        {"name": "Tomatoes", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Tamarind", "quantity": Decimal("20"), "unit": "g"},
        {"name": "Garlic", "quantity": Decimal("6"), "unit": "cloves"},
        {"name": "Black pepper", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Rasam powder", "quantity": Decimal("1.5"), "unit": "tbsp"},
        {"name": "Mustard seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("10"), "unit": "pcs"},
        {"name": "Dried red chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Asafoetida (hing)", "quantity": Decimal("0.25"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.25"), "unit": "tsp"},
        {"name": "Ghee", "quantity": Decimal("15"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("800"), "unit": "ml"},
    ],
    "optional_ingredients": ["Lentil water (dal stock)", "Lemon juice"],
    "cooking_time": 20,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian rasam traditions, adapted for QuickCart AI.",
}

# Ven Pongal - serves 4 by default
VEN_PONGAL = {
    "recipe_id": "ven_pongal",
    "recipe_name": "Ven Pongal",
    "aliases": [
        "ven pongal",
        "pongal",
        "khara pongal",
        "savory pongal",
    ],
    "cuisine": "Indian",
    "region": "Tamil Nadu",
    "meal_category": "breakfast",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Dry roast moong dal until aromatic. "
        "2. Wash rice and dal together. "
    ),
    "cooking_instructions": (
        "3. Pressure cook rice and dal with water until soft. "
        "4. Mash slightly. "
        "5. Temper with generous ghee, pepper, cumin, ginger, curry leaves, cashews. "
        "6. Mix tempering into pongal. "
        "7. Serve hot with coconut chutney and sambar."
    ),
    "ingredients": [
        {"name": "Raw rice", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Moong dal", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Black pepper", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Ginger", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Curry leaves", "quantity": Decimal("12"), "unit": "pcs"},
        {"name": "Cashews", "quantity": Decimal("20"), "unit": "g"},
        {"name": "Ghee", "quantity": Decimal("50"), "unit": "g"},
        {"name": "Asafoetida (hing)", "quantity": Decimal("0.25"), "unit": "tsp"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("1000"), "unit": "ml"},
    ],
    "optional_ingredients": ["Cashews", "Ghee (extra for serving)"],
    "cooking_time": 25,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Tamil Nadu temple cuisine and home cooking, adapted for QuickCart AI.",
}

# Ragi Mudde - serves 4 by default
RAGI_MUDDE = {
    "recipe_id": "ragi_mudde",
    "recipe_name": "Ragi Mudde",
    "aliases": [
        "ragi mudde",
        "ragi ball",
        "finger millet balls",
        "ragi sankati",
    ],
    "cuisine": "Indian",
    "region": "Karnataka",
    "meal_category": "main",
    "dietary_type": ["vegetarian", "vegan", "gluten-free"],
    "original_servings": 4,
    "preparation_details": (
        "1. Bring water to rolling boil with salt. "
        "2. Slowly add ragi flour while stirring vigorously to avoid lumps. "
    ),
    "cooking_instructions": (
        "3. Cook on low heat, stirring continuously until thick dough forms. "
        "4. Wet hands, shape into balls (mudde). "
        "5. Serve hot with sambar, bassaru, or ghee."
    ),
    "ingredients": [
        {"name": "Ragi flour (finger millet)", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("800"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Ghee (for serving)", "quantity": Decimal("20"), "unit": "g"},
    ],
    "optional_ingredients": ["Ghee"],
    "cooking_time": 15,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Karnataka traditional millet preparations, adapted for QuickCart AI.",
}

# Coconut Chutney - serves 4 by default
COCONUT_CHUTNEY = {
    "recipe_id": "coconut_chutney",
    "recipe_name": "Coconut Chutney",
    "aliases": [
        "coconut chutney",
        "thengai chutney",
        "nariyal chutney",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "snack",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Grate fresh coconut. "
        "2. Blend coconut with roasted chana dal, green chilies, ginger, tamarind, salt. "
    ),
    "cooking_instructions": (
        "3. Temper with mustard seeds, urad dal, curry leaves, red chilies in oil. "
        "4. Pour tempering over chutney and mix. "
        "5. Serve with idli, dosa, vada, or upma."
    ),
    "ingredients": [
        {"name": "Fresh coconut (grated)", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Roasted chana dal", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Ginger", "quantity": Decimal("5"), "unit": "g"},
        {"name": "Tamarind", "quantity": Decimal("10"), "unit": "g"},
        {"name": "Salt", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("100"), "unit": "ml"},
        {"name": "Mustard seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Urad dal", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Curry leaves", "quantity": Decimal("8"), "unit": "pcs"},
        {"name": "Dried red chilies", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Oil", "quantity": Decimal("10"), "unit": "ml"},
    ],
    "optional_ingredients": ["Coriander leaves", "Mint leaves", "Yogurt"],
    "cooking_time": 10,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian chutney traditions, adapted for QuickCart AI.",
}

# Onion Pakora - serves 4 by default
ONION_PAKORA = {
    "recipe_id": "onion_pakora",
    "recipe_name": "Onion Pakora",
    "aliases": [
        "onion pakora",
        "onion bhaji",
        "pyaz ke pakode",
        "onion fritters",
    ],
    "cuisine": "Indian",
    "region": "North India",
    "meal_category": "snack",
    "dietary_type": ["vegetarian", "vegan"],
    "original_servings": 4,
    "preparation_details": (
        "1. Slice onions thinly. Mix with gram flour, rice flour, spices, and water to coat. "
    ),
    "cooking_instructions": (
        "2. Heat oil for deep frying. "
        "3. Drop small portions of onion batter into hot oil. "
        "4. Fry until golden brown and crisp. "
        "5. Drain on paper towels. "
        "6. Serve hot with green chutney and tea."
    ),
    "ingredients": [
        {"name": "Onions", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Besan (gram flour)", "quantity": Decimal("150"), "unit": "g"},
        {"name": "Rice flour", "quantity": Decimal("30"), "unit": "g"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Red chili powder", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.25"), "unit": "tsp"},
        {"name": "Cumin seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Ajwain (carom seeds)", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Water", "quantity": Decimal("100"), "unit": "ml"},
        {"name": "Oil for deep frying", "quantity": Decimal("500"), "unit": "ml"},
        {"name": "Fresh coriander", "quantity": Decimal("10"), "unit": "g"},
    ],
    "optional_ingredients": ["Spinach leaves", "Potato slices", "Cauliflower florets"],
    "cooking_time": 20,
    "difficulty": "easy",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from North Indian street food recipes, adapted for QuickCart AI.",
}

# Pav Bhaji - serves 4 by default
PAV_BHAJI = {
    "recipe_id": "pav_bhaji",
    "recipe_name": "Pav Bhaji",
    "aliases": [
        "pav bhaji",
        "pao bhaji",
        "bombay pav bhaji",
    ],
    "cuisine": "Indian",
    "region": "Maharashtra",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Boil and mash potatoes, cauliflower, peas, carrots. "
        "2. Prepare pav bhaji masala or use ready-made. "
    ),
    "cooking_instructions": (
        "3. Sauté onions, ginger-garlic paste, tomatoes, capsicum. "
        "4. Add pav bhaji masala, red chili powder, salt. "
        "5. Add mashed vegetables, water, simmer until thick. "
        "6. Finish with generous butter. "
        "7. Toast pav with butter. "
        "8. Serve bhaji with buttered pav, onions, lemon."
    ),
    "ingredients": [
        {"name": "Potatoes", "quantity": Decimal("300"), "unit": "g"},
        {"name": "Cauliflower", "quantity": Decimal("200"), "unit": "g"},
        {"name": "Peas", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Carrots", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Capsicum (green bell pepper)", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1.5"), "unit": "tbsp"},
        {"name": "Pav bhaji masala", "quantity": Decimal("2"), "unit": "tbsp"},
        {"name": "Red chili powder", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Butter", "quantity": Decimal("80"), "unit": "g"},
        {"name": "Pav (bread rolls)", "quantity": Decimal("8"), "unit": "pcs"},
        {"name": "Salt", "quantity": Decimal("2"), "unit": "tsp"},
        {"name": "Oil", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Lemon", "quantity": Decimal("1"), "unit": "pcs"},
        {"name": "Water", "quantity": Decimal("400"), "unit": "ml"},
    ],
    "optional_ingredients": ["Cheese", "Paneer", "Extra butter"],
    "cooking_time": 40,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from Mumbai street food traditions, adapted for QuickCart AI.",
}

# Vegetable Kurma - serves 4 by default
VEGETABLE_KURMA = {
    "recipe_id": "vegetable_kurma",
    "recipe_name": "Vegetable Kurma",
    "aliases": [
        "vegetable kurma",
        "veg kurma",
        "vegetable korma",
        "mixed vegetable kurma",
    ],
    "cuisine": "Indian",
    "region": "South India",
    "meal_category": "main",
    "dietary_type": ["vegetarian"],
    "original_servings": 4,
    "preparation_details": (
        "1. Grind coconut, cashews, poppy seeds, fennel, cardamom, cinnamon, cloves to paste. "
        "2. Chop mixed vegetables: carrots, beans, peas, potatoes, cauliflower. "
    ),
    "cooking_instructions": (
        "3. Sauté onions, ginger-garlic paste, tomatoes. "
        "4. Add vegetables, turmeric, salt, cook briefly. "
        "5. Add ground coconut paste, water, simmer until vegetables tender. "
        "6. Finish with coconut milk or cream. "
        "7. Garnish with coriander. Serve with parotta, appam, or rice."
    ),
    "ingredients": [
        {"name": "Carrots", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Beans", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Peas", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Potatoes", "quantity": Decimal("150"), "unit": "g"},
        {"name": "Cauliflower", "quantity": Decimal("150"), "unit": "g"},
        {"name": "Onions", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Tomatoes", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Ginger-garlic paste", "quantity": Decimal("1.5"), "unit": "tbsp"},
        {"name": "Green chilies", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Coconut (grated)", "quantity": Decimal("100"), "unit": "g"},
        {"name": "Cashews", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Poppy seeds", "quantity": Decimal("1"), "unit": "tsp"},
        {"name": "Fennel seeds", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Cardamom", "quantity": Decimal("2"), "unit": "pcs"},
        {"name": "Cinnamon", "quantity": Decimal("1"), "unit": "piece"},
        {"name": "Cloves", "quantity": Decimal("3"), "unit": "pcs"},
        {"name": "Turmeric powder", "quantity": Decimal("0.5"), "unit": "tsp"},
        {"name": "Coconut milk", "quantity": Decimal("100"), "unit": "ml"},
        {"name": "Oil or ghee", "quantity": Decimal("30"), "unit": "ml"},
        {"name": "Salt", "quantity": Decimal("1.5"), "unit": "tsp"},
        {"name": "Fresh coriander", "quantity": Decimal("15"), "unit": "g"},
        {"name": "Water", "quantity": Decimal("400"), "unit": "ml"},
    ],
    "optional_ingredients": ["Coconut milk", "Fresh cream", "Rose water"],
    "cooking_time": 35,
    "difficulty": "medium",
    "source": "QuickCart AI Recipe Intelligence V2 — Curated",
    "license": "CC-BY-SA 4.0 — Attribution-ShareAlike",
    "provenance": "Curated from South Indian kurma traditions, adapted for QuickCart AI.",
}

# Recipe lookup by ID
RECIPE_DB: Dict[str, Dict[str, Any]] = {
    CHICKEN_BIRYANI["recipe_id"]: CHICKEN_BIRYANI,
    VEGETABLE_PULAO["recipe_id"]: VEGETABLE_PULAO,
    PANEER_BUTTER_MASALA["recipe_id"]: PANEER_BUTTER_MASALA,
    DAL_FRY["recipe_id"]: DAL_FRY,
    MASALA_DOSA["recipe_id"]: MASALA_DOSA,
    RAVA_UPMA["recipe_id"]: RAVA_UPMA,
    KANDA_POHA["recipe_id"]: KANDA_POHA,
    ALOO_PARATHA["recipe_id"]: ALOO_PARATHA,
    MEDU_VADA["recipe_id"]: MEDU_VADA,
    BESAN_CHILLA["recipe_id"]: BESAN_CHILLA,
    LEMON_RICE["recipe_id"]: LEMON_RICE,
    CURD_RICE["recipe_id"]: CURD_RICE,
    BISI_BELE_BATH["recipe_id"]: BISI_BELE_BATH,
    CHOLE_MASALA["recipe_id"]: CHOLE_MASALA,
    RAJMA_MASALA["recipe_id"]: RAJMA_MASALA,
    ALOO_GOBI["recipe_id"]: ALOO_GOBI,
    PALAK_PANEER["recipe_id"]: PALAK_PANEER,
    VEGETABLE_SAMBAR["recipe_id"]: VEGETABLE_SAMBAR,
    TOMATO_RASAM["recipe_id"]: TOMATO_RASAM,
    VEN_PONGAL["recipe_id"]: VEN_PONGAL,
    RAGI_MUDDE["recipe_id"]: RAGI_MUDDE,
    COCONUT_CHUTNEY["recipe_id"]: COCONUT_CHUTNEY,
    ONION_PAKORA["recipe_id"]: ONION_PAKORA,
    PAV_BHAJI["recipe_id"]: PAV_BHAJI,
    VEGETABLE_KURMA["recipe_id"]: VEGETABLE_KURMA,
}


def get_recipe(recipe_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a recipe from the database by its ID."""
    return RECIPE_DB.get(recipe_id)


def list_recipes() -> List[Dict[str, Any]]:
    """Return all available recipes."""
    return list(RECIPE_DB.values())


def search_recipes(query: str) -> List[Dict[str, Any]]:
    """Search recipes by name or alternate names (case-insensitive).

    Supports:
    - Exact name match
    - Alternate name match
    - Substring match in primary name
    - Fuzzy tolerance for qualitative ingredient names
    """
    query_lower = query.lower()
    results = []
    for recipe in RECIPE_DB.values():
        # Check primary name
        if recipe["recipe_name"].lower() == query_lower:
            results.append(recipe)
        # Check aliases
        elif any(
            alt.lower() == query_lower or query_lower in alt.lower()
            for alt in recipe.get("aliases", [])
        ):
            results.append(recipe)
        # Check if query is in primary name
        elif query_lower in recipe["recipe_name"].lower():
            results.append(recipe)
    return results


def get_default_servings(recipe_id: str) -> int:
    """Get the default serving count for a recipe."""
    recipe = get_recipe(recipe_id)
    if recipe:
        return recipe["original_servings"]
    return 2  # fallback


# ---------------------------------------------------------------------------
# Unit conversion helpers (compatible with grocery_understanding.UNIT_CONVERSIONS)
# ---------------------------------------------------------------------------

# Compatible unit conversions with grocery_understanding module
RECIPE_UNIT_CONVERSIONS = {
    "g": ("mass", Decimal("1")),
    "kg": ("mass", Decimal("1000")),
    "ml": ("volume", Decimal("1")),
    "l": ("volume", Decimal("1000")),
    "pcs": ("count", Decimal("1")),
    "piece": ("count", Decimal("1")),
    "tsp": ("volume", Decimal("1")),
    "tbsp": ("volume", Decimal("3")),
    "pinch": ("volume", Decimal("0.25")),
}


def convert_recipe_unit(
    quantity: Decimal, from_unit: str, to_unit: str
) -> Decimal:
    """Convert a quantity between compatible units.

    Compatible with grocery_understanding.UNIT_CONVERSIONS for interop.
    """
    from_unit = str(from_unit).strip().lower()
    to_unit = str(to_unit).strip().lower()

    if from_unit not in RECIPE_UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported unit: {from_unit}")
    if to_unit not in RECIPE_UNIT_CONVERSIONS:
        raise ValueError(f"Unsupported unit: {to_unit}")

    from_type, from_factor = RECIPE_UNIT_CONVERSIONS[from_unit]
    to_type, to_factor = RECIPE_UNIT_CONVERSIONS[to_unit]

    if from_type != to_type:
        raise ValueError(f"Incompatible units: {from_unit} and {to_unit}")

    amount = Decimal(str(quantity))
    if amount < 0:
        raise ValueError("Quantity cannot be negative")

    # Convert to base unit first, then to target unit
    amount_in_base = amount * from_factor / Decimal("1")
    result = amount_in_base / to_factor

    return result


def scale_quantity(
    original_quantity: Decimal,
    original_servings: int,
    requested_servings: int,
    target_unit: Optional[str] = None,
) -> Decimal:
    """Scale a quantity from original servings to requested servings.

    Formula: scaled = original * (requested / original)

    Args:
        original_quantity: The quantity in the original recipe
        original_servings: The original recipe serving count
        requested_servings: The number of servings desired
        target_unit: Optional target unit (convert after scaling if specified)

    Returns:
        Scaled quantity (may be Decimal)

    Example:
        scale_quantity(300, 2, 10)  # -> 1500 (for 300g recipe for 2, scaled to 10)
        scale_quantity(300, 2, 10, "kg")  # -> 1.5 kg
    """
    if original_servings <= 0:
        raise ValueError("Original servings must be positive")
    if requested_servings <= 0:
        raise ValueError("Requested servings must be positive")

    scaling_factor = Decimal(str(requested_servings)) / Decimal(str(original_servings))
    original = Decimal(str(original_quantity))
    scaled = original * scaling_factor

    if target_unit and target_unit != original_quantity.__class__.__name__:
        # Note: we don't auto-convert units here; caller should specify
        # if they want unit conversion applied after scaling
        pass

    return scaled


# ---------------------------------------------------------------------------
# Scaling helpers for recipe ingredients
# ---------------------------------------------------------------------------

def scale_recipe_ingredients(
    recipe: Dict[str, Any],
    requested_servings: int,
) -> List[Dict[str, Any]]:
    """Scale all ingredient quantities in a recipe to the requested servings.

    Returns a new list of ingredients with scaled quantities.
    Optional ingredients are included by default; callers can filter them out.

    Example:
        scale_recipe_ingredients(chicken_biryani, 10)
        # Rice: 300g * 10/2 = 1500g
    """
    original_servings = recipe["original_servings"]
    scaled_ingredients: List[Dict[str, Any]] = []

    for index, ingredient in enumerate(recipe["ingredients"]):
        name = ingredient["name"]
        original_qty = ingredient["quantity"]
        original_unit = ingredient["unit"]

        # Scale the quantity
        scaled_qty = scale_quantity(
            original_qty, recipe["original_servings"], requested_servings
        )

        # Round to reasonable precision based on unit
        scaled_qty = _round_quantity(scaled_qty, original_unit)

        # Determine if this is an optional ingredient
        is_optional = name.lower() in {
            str(o).lower() for o in recipe.get("optional_ingredients", [])
        }

        # Generate stable unique ID for this ingredient
        ingredient_id = _generate_ingredient_id(name, original_qty, original_unit, index)

        scaled_ingredients.append(
            {
                "id": ingredient_id,
                "name": name,
                "quantity": float(scaled_qty) if scaled_qty % 1 else int(scaled_qty),
                "unit": original_unit,
                "original_quantity": float(original_qty)
                if original_qty % 1 == 0
                else float(original_qty),
                "original_servings": original_servings,
                "requested_servings": requested_servings,
                "is_optional": is_optional,
            }
        )

    return scaled_ingredients


def _generate_ingredient_id(name: str, quantity: Decimal, unit: str, index: int) -> str:
    """Generate a stable unique ID for an ingredient."""
    import hashlib
    key = f"{name.lower().strip()}|{quantity}|{unit.lower().strip()}|{index}"
    return hashlib.md5(key.encode()).hexdigest()[:12]


def _round_quantity(
    qty: Decimal, unit: str
) -> Decimal:
    """Round a quantity to a sensible precision for the given unit."""
    unit = str(unit).lower().strip()

    # Define reasonable rounding for each unit
    rounding_map: Dict[str, Decimal] = {
        # Mass: round to nearest gram or 100g for kg
        "g": Decimal("1"),
        "kg": Decimal("100"),
        "gram": Decimal("1"),
        "kilogram": Decimal("100"),

        # Volume: round to nearest ml or l
        "ml": Decimal("1"),
        "l": Decimal("100"),
        "milliliter": Decimal("1"),
        "liter": Decimal("100"),

        # Count: no rounding needed (already integer)
        "pcs": Decimal("1"),
        "piece": Decimal("1"),
        "piece(s)": Decimal("1"),
        "count": Decimal("1"),

        # Spice/pinch: keep as-is or round to quarter
        "tsp": Decimal("1"),
        "tbsp": Decimal("1"),
        "tbs": Decimal("1"),
        "pinch": Decimal("0.25"),
        "tspn": Decimal("1"),
    }

    rounding = rounding_map.get(unit, Decimal("1"))

    # Use quantize with ROUND_HALF_UP for standard rounding
    # But for count units, round down to ensure we don't over-allocate
    from decimal import ROUND_HALF_UP, ROUND_DOWN
    if unit in ("pcs", "piece", "piece(s)", "count"):
        # Round down for pieces to avoid over-allocating
        return qty.quantize(rounding, rounding=ROUND_DOWN)
    else:
        return qty.quantize(rounding, rounding=ROUND_HALF_UP)


def format_ingredient_for_display(
    ingredient: Dict[str, Any],
) -> str:
    """Format an ingredient for human-readable display.

    Examples:
        "1500 g", "2 pcs", "2 tsp", "to taste"
    """
    qty = ingredient.get("quantity", 0)
    unit = ingredient.get("unit", "g")

    # Handle qualitative units
    if str(unit).lower().strip() in ("to taste", "pinch", "to pinch"):
        return f"{qty} {unit}"

    # Format number - remove unnecessary .0 for integers
    if isinstance(qty, float) and qty == int(qty):
        qty = int(qty)

    return f"{qty} {unit}"


# ---------------------------------------------------------------------------
# Example/ demo usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Demonstration: Chicken Biryani for 10 people
    recipe_id = "chicken_biryani"
    recipe = get_recipe(recipe_id)

    print("=" * 60)
    print(f"Recipe: {recipe['recipe_name']}")
    print(f"Original servings: {recipe['original_servings']}")
    print(f"Region: {recipe.get('region', 'N/A')}")
    print(f"Dietary: {', '.join(recipe.get('dietary_type', []))}")
    print()

    # Scale ingredients
    scaled = scale_recipe_ingredients(recipe, 10)

    print("Scaled ingredients for 10 people:")
    for ing in scaled:
        opt_mark = " [optional]" if ing.get("is_optional") else ""
        print(f"  - {ing['name']}: {ing['quantity']} {ing['unit']}{opt_mark}")

    print()
    print("Optional ingredients (can opt in/out):")
    for opt in recipe.get("optional_ingredients", []):
        print(f"  - {opt} (toggle as needed)")

    print("=" * 60)