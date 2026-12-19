export interface Product {
  id: string | number
  name: string
  price: number
  brand?: string
  quantity?: number
  category?: string
  description?: string
  tags?: string[]
  imageUrl?: string
  packSize?: string
  availability?: string
  spinId?: string
  skuId?: string
  source?: "live" | "sample"
  platform?: "blinkit" | "zepto" | "instamart" | "BlinkIt" | "Zepto" | "Swiggy" | "Swiggy Instamart" | "sample_catalogue"
  deeplink?: string
  similarity?: number
  rankingScore?: number
  lexicalScore?: number
  categoryScore?: number
  matchExplanation?: string
  matchingMethod?: string
}

export interface InstamartAddress {
  id: string
  label?: string
  address?: string
  city?: string
  latitude?: number
  longitude?: number
}

export interface BasketItem {
  product_id: string | number
  quantity: number
  price_at_addition?: number | null
}

export interface ShoppingListRequest {
  text: string
  user_id?: number
}

export interface ShoppingListResponse {
  user_id?: number
  items: Product[]
  raw_text: string
  parsed_successfully: boolean
}

export type SearchMode = "sample" | "live"

export interface UnifiedSearchRequest {
  query: string
  mode: SearchMode
  top_k?: number
  platforms?: string[]
}

export interface UnifiedSearchResponse {
  mode: SearchMode
  status: "success" | "empty" | "unavailable" | "authentication_error" | "timeout" | "error"
  query: string
  products: Product[]
  count: number
  message: string
}

export interface ApiError {
  error: string
  message?: string
}

export type SearchStatus = "idle" | "loading" | "success" | "empty" | "error" | "auth_required"

// ---------------------------------------------------------------------------
// Ask QuickCart (personal shopping assistant)
// ---------------------------------------------------------------------------

export interface SituationUnderstanding {
  raw_query: string
  situation: string
  intent_category: string
  duration_days: number | null
  destination: string | null
  num_people: number | null
  budget_inr: number | null
  specific_problems: string[]
  shopping_requirements: string[]
  safety_reminders: string[]
  confidence: number
}

export interface ProductRecommendation {
  id: string | number
  name: string
  brand: string
  price: number
  category: string
  pack_size: string
  availability: string
  image_url: string
  source: string
  similarity: number
  ranking_score: number
  match_explanation: string
  matching_method: string
  why_recommended: string
  suggested_quantity: number | null
  confidence_tier: "high" | "medium" | "low"
}

export interface AskQuickCartRequest {
  query: string
}

export interface AskQuickCartResponse {
  request_id: string
  understanding: SituationUnderstanding
  recommendations: ProductRecommendation[]
  unavailable_requirements: string[]
  low_confidence_requirements: string[]
  safety_notes: string[]
  estimated_total: number
}

// ---------------------------------------------------------------------------
// Recipe intelligence (matched catalogue products)
// ---------------------------------------------------------------------------

export interface MatchedProduct {
  id: string | number
  name: string
  brand?: string
  category?: string
  price: number
  pack_size?: string
  availability?: string
  image_url?: string
  tags?: string[]
  ranking_score?: number
  similarity?: number
  match_explanation?: string
  source?: "live" | "sample"
  spinId?: string
  skuId?: string
  deeplink?: string
}

// ---------------------------------------------------------------------------
// Travel grocery planner (mirrors backend/app/travel_planner/schemas.py)
// ---------------------------------------------------------------------------

export interface AccommodationContext {
  accommodation_type: string
  has_kitchen: boolean
  has_refrigeration: boolean
  meals_provided: boolean
  transport_mode: string
}

export interface TripPlanRequest {
  destination: string
  duration_days?: number
  travellers?: number
  meals_per_day?: number
  budget_inr?: number
  accommodation?: AccommodationContext
  food_arrangement?: string
}

export interface DayMealPlan {
  day: number
  breakfast: string[]
  lunch: string[]
  evening_snack: string[]
  dinner: string[]
  notes: string[]
}

export interface TripLineItem {
  id: string
  name: string
  brand: string
  category: string
  pack_size: string
  required_quantity: string
  required_unit: string
  packs_needed: number
  unit_price: number
  estimated_total: number
  reason: string
  availability: string
  source: string
  price_basis: "illustrative" | "live_estimate" | string
  image_url: string
  tags: string[]
}

export interface BasketCategory {
  category: string
  items: TripLineItem[]
  category_total: number
}

export interface TripSummary {
  destination: string
  duration_days: number
  travellers: number
  meals_per_day: number
  total_meals: number
  accommodation_type: string
  has_kitchen: boolean
  has_refrigeration: boolean
  meals_provided: boolean
  transport_mode: string
  food_arrangement: string
}

export interface BudgetInfo {
  max_budget?: number | null
  estimated_grocery_spend: number
  remaining_budget?: number | null
  budget_note?: string | null
  currency: string
  excludes?: string[]
}

export interface TripWaterInfo {
  drinking_water_l: number
  drinking_water_note?: string
  accommodation_water_note?: string
  [key: string]: unknown
}

export interface TripPlanResponse {
  request_id: string
  summary: TripSummary
  meal_plan: DayMealPlan[]
  water: TripWaterInfo
  basket: BasketCategory[]
  estimated_total: number
  budget: BudgetInfo
  unavailable_items: string[]
  low_confidence_items: string[]
  notes: string[]
  price_basis_note?: string
}

// ---------------------------------------------------------------------------
// Event & celebration planner (mirrors backend/app/event_planner/schemas.py)
// ---------------------------------------------------------------------------

export interface EventPlanRequest {
  occasion: string
  num_guests: number
  event_type: string
  duration_hours: number
  food_preferences: string
  dietary_requirements: string[]
  menu_choices: string[]
  selected_categories: string[]
  include_snacks: boolean
  include_beverages: boolean
  include_dessert: boolean
  include_dinnerware: boolean
  budget_inr?: number
  indoor_outdoor: string
  existing_supplies: string[]
  use_live: boolean
  live_platforms: string[]
}

export interface EventRequirement {
  key: string
  name: string
  quantity: number
  unit: string
  category: string
  reason: string
  per_guest: boolean
}

export interface EventLineItem {
  id: string
  requirement_key: string
  name: string
  brand: string
  category: string
  pack_size: string
  required_quantity: string
  required_unit: string
  packs_needed: number
  unit_price: number
  estimated_total: number
  reason: string
  availability: string
  source: "live" | "sample"
  price_basis: "illustrative" | "live_estimate" | string
  image_url: string
  platform: NonNullable<Product["platform"]>
  tags: string[]
  deeplink: string
  retailer: string
}

export interface EventBasketCategory {
  category: string
  items: EventLineItem[]
  category_total: number
}

export interface EventBudgetInfo {
  max_budget?: number | null
  estimated_grocery_spend: number
  remaining_budget?: number | null
  budget_note?: string | null
  currency: string
}

export interface RetailerProduct {
  platform: NonNullable<Product["platform"]>
  retailer: string
  name: string
  brand: string
  pack_size: string
  price: number
  availability: string
  image_url?: string
  deeplink?: string
  source: "live" | "sample"
}

export interface RequirementRetailerMatch {
  requirement_key: string
  requirement_name: string
  required_quantity: string
  required_unit: string
  products_by_retailer: RetailerProduct[]
  best_price_retailer?: string | null
  best_price?: number | null
}

export interface EventPlanResponse {
  request_id: string
  occasion: string
  num_guests: number
  event_type: string
  duration_hours: number
  food_preferences: string
  dietary_requirements: string[]
  menu_choices: string[]
  selected_categories: string[]
  indoor_outdoor: string
  existing_supplies: string[]
  use_live: boolean
  requirements: EventRequirement[]
  basket: EventBasketCategory[]
  estimated_total: number
  budget: EventBudgetInfo
  unavailable_items: string[]
  retailer_comparison: RequirementRetailerMatch[]
  notes: string[]
  price_basis_note: string
  demo_mode: boolean
  live_search_attempted: boolean
  live_search_status: string
  live_search_message?: string | null
  live_platforms: string[]
}
