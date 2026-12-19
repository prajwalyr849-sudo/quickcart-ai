// Category -> illustrative image mapping shared by the shopping-list,
// event-planner and trip-planner pages. Every category falls back to the
// hero grocery image so cards never render a broken image.

import beverages from "../assets/categories/beverages.jpeg"
import dairy from "../assets/categories/dairy.jpeg"
import fruits from "../assets/categories/fruits.jpeg"
import grains from "../assets/categories/grains.jpeg"
import household from "../assets/categories/household.jpeg"
import snacks from "../assets/categories/snacks.jpeg"
import vegetables from "../assets/categories/vegetables.jpeg"
import heroGrocery from "../assets/hero-grocery.png"

export { heroGrocery }

const CATEGORY_IMAGE_MAP: Record<string, string> = {
  // Sample catalogue categories
  bakery: dairy,
  beverages: beverages,
  condiments: vegetables,
  dairy: dairy,
  essentials: grains,
  grains: grains,
  health: household,
  hygiene: household,
  insect_protection: household,
  meat: vegetables,
  nuts: snacks,
  oils: grains,
  personal_care: household,
  protein: grains,
  pulses: grains,
  snacks: snacks,
  spices: vegetables,
  sun_care: household,
  sweets: snacks,
  travel_accessories: household,
  vegetables: vegetables,
  fruits: fruits,

  // Event planner display categories
  "snacks & finger foods": snacks,
  "bakery & cake": dairy,
  "sweets & desserts": snacks,
  "fresh fruits": fruits,
  "grains & staples": grains,
  "pulses & dals": grains,
  "meat & seafood": vegetables,
  "cooking oils": grains,
  "condiments & sauces": vegetables,
  "event essentials": grains,

  // Travel planner display categories
  "food essentials": grains,
  "personal care": household,
  "travel essentials": household,
}

export function categoryImageFor(category?: string | null): string {
  if (!category) return heroGrocery
  const key = category.trim().toLowerCase()
  const direct = CATEGORY_IMAGE_MAP[key]
  if (direct) return direct

  if (/beverage|drink|water|juice|soda/.test(key)) return beverages
  if (/dairy|milk|cheese|butter|paneer|curd|bakery|cake/.test(key)) return dairy
  if (/fruit/.test(key)) return fruits
  if (/snack|sweet|dessert|chip|namkeen/.test(key)) return snacks
  if (/vegetable|grain|rice|dal|pulse|protein|meat|oil|spice|essential/.test(key)) {
    return grains
  }
  if (/house|hygiene|care|health|travel|clean|sun|insect/.test(key)) return household
  return heroGrocery
}
