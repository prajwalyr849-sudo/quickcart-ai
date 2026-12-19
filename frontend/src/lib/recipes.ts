// Recipe presentation helpers: dietary labels and illustrative recipe images.

import dairy from "../assets/categories/dairy.jpeg"
import fruits from "../assets/categories/fruits.jpeg"
import grains from "../assets/categories/grains.jpeg"
import snacks from "../assets/categories/snacks.jpeg"
import vegetables from "../assets/categories/vegetables.jpeg"
import heroGrocery from "../assets/hero-grocery.png"

export const DIETARY_LABEL: Record<string, string> = {
  halal: "Halal",
  "high-protein": "High Protein",
  vegetarian: "Vegetarian",
  vegan: "Vegan",
  "gluten-free": "Gluten-free",
  "dairy-free": "Dairy-free",
  jain: "Jain",
  "no-nuts": "Nut-free",
  no_nuts: "Nut-free",
  "egg-free": "Egg-free",
  "sugar-free": "Sugar-free",
  "low-carb": "Low Carb",
}

/**
 * Return an illustrative image for a recipe name. Uses a keyword match over
 * the bundled category photos and falls back to the supplied image (the hero
 * grocery image by default) when nothing matches.
 */
export function recipeImageFor(name: string, fallback: string = heroGrocery): string {
  const key = (name || "").toLowerCase()
  if (!key) return fallback
  if (/paneer|curd|dahi|lassi|milk|malai|butter|kheer|raita|yogurt/.test(key)) return dairy
  if (
    /dosa|idli|upma|vada|poha|paratha|chilla|pongal|mudde|pulao|biryani|rice|bath|rasam|sambar|kurma|roti|chapati|naan|puri/.test(
      key,
    )
  ) {
    return grains
  }
  if (/chutney|pakora|bhaji|samosa|chaat|snack|tikka|fries/.test(key)) return snacks
  if (/fruit|salad|smoothie|juice|shake/.test(key)) return fruits
  if (/vegetable|aloo|gobi|palak|chole|rajma|dal|sabzi|masala|thali|curry/.test(key)) {
    return vegetables
  }
  return fallback
}
