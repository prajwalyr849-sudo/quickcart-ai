import { useCallback, useEffect, useMemo, useState } from "react"
import { ArrowRight, ClipboardList, Clock3, Filter, Leaf, LoaderCircle, Minus, Plus, Search, ShoppingBasket, Sparkles, Users, Trash2 } from "lucide-react"
import { Link, useNavigate, useSearchParams } from "react-router-dom"
import "./Recipes.css"
import { Section, SectionHeader, Button, Card, CardBody, CardImage, Badge, Status, EmptyState } from "../components/ui"
import heroGrocery from "../assets/hero-grocery.png"
import { fetchRecipes } from "../lib/basketApi"
import { planRecipe } from "../lib/api"
import type { RecipePlanResponse } from "../lib/api"
import { useBasketStore } from "../store/basketStore"

const RECIPE_IMAGES: Record<string, string> = {
  "chicken biryani": "https://commons.wikimedia.org/wiki/Special:FilePath/Chicken_Biryani.jpg?width=700",
  "paneer butter masala": "https://commons.wikimedia.org/wiki/Special:FilePath/Paneer_Butter_Masala.jpg?width=700",
  "vegetable pulao": "https://commons.wikimedia.org/wiki/Special:FilePath/Vegetable_Pulao.jpg?width=700",
  "masala dosa": "https://commons.wikimedia.org/wiki/Special:FilePath/Masala_Dosa.jpg?width=700",
  "rava upma": "https://commons.wikimedia.org/wiki/Special:FilePath/Upma.jpg?width=700",
  "medu vada": "https://commons.wikimedia.org/wiki/Special:FilePath/Medu_Vada.jpg?width=700",
  "besan chilla": "https://commons.wikimedia.org/wiki/Special:FilePath/Besan_Chilla.jpg?width=700",
}

const DIETARY_LABEL: Record<string, string> = {
  vegetarian: "Vegetarian",
  vegan: "Vegan",
  halal: "Halal",
  "high-protein": "High protein",
}

interface Recipe {
  id: string
  name: string
  default_servings: number
  region?: string
  meal_category?: string
  cuisine?: string
  difficulty?: string
  cooking_time?: number
  dietary_type?: string[]
}

export default function Recipes() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const addItem = useBasketStore((state) => state.addItem)
  const [query, setQuery] = useState(searchParams.get("q") || "")
  const [cuisineFilter, setCuisineFilter] = useState("")
  const [categoryFilter, setCategoryFilter] = useState("")
  const [dietaryFilter, setDietaryFilter] = useState<"vegetarian" | "non-vegetarian" | "">("")
  const [recipes, setRecipes] = useState<Recipe[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [openRecipe, setOpenRecipe] = useState<Recipe | null>(null)
  const [plan, setPlan] = useState<RecipePlanResponse | null>(null)
  const [planLoading, setPlanLoading] = useState(false)
  const [planError, setPlanError] = useState<string | null>(null)
  const [selectedIngredientIds, setSelectedIngredientIds] = useState<Set<string>>(new Set())

  const loadRecipes = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const { recipes: list } = await fetchRecipes()
      setRecipes(list as Recipe[])
    } catch (err) {
      setError("Unable to load the recipe catalogue.")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadRecipes() }, [loadRecipes])

  const filtered = useMemo(() => {
    return recipes.filter((r) => {
      const q = query.toLowerCase()
      if (q && !r.name.toLowerCase().includes(q)) return false
      if (cuisineFilter && r.cuisine?.toLowerCase() !== cuisineFilter.toLowerCase()) return false
      if (categoryFilter && r.meal_category?.toLowerCase() !== categoryFilter.toLowerCase()) return false
      if (dietaryFilter === "vegetarian") {
        const types = (r.dietary_type ?? []).map((t) => t.toLowerCase())
        if (!types.includes("vegetarian") && !types.includes("vegan")) return false
      }
      if (dietaryFilter === "non-vegetarian") {
        const types = (r.dietary_type ?? []).map((t) => t.toLowerCase())
        if (types.includes("vegetarian") || types.includes("vegan")) return false
      }
      return true
    })
  }, [recipes, query, cuisineFilter, categoryFilter, dietaryFilter])

  const cuisines = useMemo(() => [...new Set(recipes.map((r) => r.cuisine).filter(Boolean))] as string[], [recipes])
  const categories = useMemo(() => [...new Set(recipes.map((r) => r.meal_category).filter(Boolean))] as string[], [recipes])

  const openRecipeDetail = (recipe: Recipe) => {
    setOpenRecipe(recipe)
    setPlan(null)
    setPlanError(null)
    setSelectedIngredientIds(new Set())
  }

  const closeDetail = () => { setOpenRecipe(null); setPlan(null); setSelectedIngredientIds(new Set()) }

  const runPlan = async (recipe: Recipe, servings: number) => {
    setPlanLoading(true)
    setPlanError(null)
    setPlan(null)
    setSelectedIngredientIds(new Set())
    try {
      const result = await planRecipe(recipe.name, servings)
      if (!result.parsed_successfully) throw new Error(result.error || "Could not plan this recipe.")
      setPlan(result)
      // Pre-select ingredients that have valid matches
      const matched = new Set<string>()
      for (const ing of result.ingredients) {
        const list = result.matched_products?.[ing.name]
        if (list?.length) matched.add(ing.id)
      }
      setSelectedIngredientIds(matched)
    } catch (err) {
      setPlanError(err instanceof Error ? err.message : "Recipe planning failed.")
    } finally {
      setPlanLoading(false)
    }
  }

  const toggleIngredient = (id: string) => {
    setSelectedIngredientIds((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  const addIngredientsToBasket = (recipePlan: RecipePlanResponse) => {
    const matches = recipePlan.matched_products ?? {}
    let added = 0
    for (const ing of recipePlan.ingredients) {
      if (!selectedIngredientIds.has(ing.id)) continue
      const list = matches[ing.name]
      if (!list?.length) continue
      const match = list[0]
      if (!match.id || typeof match.price !== "number" || match.price <= 0) continue
      addItem({
        id: match.id,
        name: match.name,
        brand: match.brand || "Unknown",
        price: match.price,
        packSize: match.pack_size || "",
        category: match.category || "",
        imageUrl: match.image_url || "",
        availability: match.availability || "in_stock",
        tags: match.tags || [],
        platform: "sample_catalogue",
        source: "sample" as const,
        similarity: match.similarity,
        rankingScore: match.ranking_score,
        matchExplanation: match.match_explanation,
        spinId: match.spinId,
        skuId: match.skuId,
      })
      added++
    }
    if (added > 0) navigate("/basket")
  }

  return (
    <div className="recipes-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">Recipe planner</span>
          <h1>Recipes &amp; cooking</h1>
        </div>
        <Button variant="secondary" onClick={closeDetail} disabled={!openRecipe}>
          {openRecipe ? <><ArrowRight size={15} /> Back to recipes</> : <ClipboardList size={15} /> All recipes}
        </Button>
      </header>

      {openRecipe && (
        <div className="recipe-detail" onClick={(e) => { if (e.target === e.currentTarget) closeDetail() }}>
          <div className="recipe-detail__backdrop" onClick={closeDetail} />
          <article className="recipe-detail__card">
            <button type="button" className="recipe-detail__close" onClick={closeDetail} aria-label="Close recipe details">
              <Trash2 size={20} />
            </button>
            <div className="recipe-detail__body">
              <CardImage src={RECIPE_IMAGES[openRecipe.name.toLowerCase()] || heroGrocery} alt={openRecipe.name} height="260" className="recipe-detail__image" />
              <div className="recipe-detail__content">
                <div className="recipe-detail__header">
                  <div className="recipe-detail__meta">
                    <Badge variant="sample">{openRecipe.cuisine || "Indian"}</Badge>
                    <span className="recipe-detail__chip"><Clock3 size={13} /> {openRecipe.cooking_time ?? 30} min</span>
                    <span className="recipe-detail__chip"><Users size={13} /> {openRecipe.default_servings} servings</span>
                    <span className="recipe-detail__chip">{openRecipe.difficulty || "Medium"}</span>
                  </div>
                  <h2>{openRecipe.name}</h2>
                  <p className="recipe-detail__desc">{openRecipe.region || ""} · {openRecipe.meal_category || "Main course"}</p>
                </div>
                {(planLoading || planError) && (
                  <div className="recipe-detail__plan-state">
                    {planLoading && <><LoaderCircle className="spin" size={18} /> Planning ingredients...</>}
                    {planError && <span className="error-text">{planError}</span>}
                  </div>
                )}
                {plan && (
                  <div className="recipe-detail__plan">
                    <div className="recipe-plan-controls">
                      <label>Servings</label>
                      <div className="servings-control">
                        <Button variant="ghost" size="sm" onClick={() => runPlan(openRecipe, Math.max(1, plan.servings - 1))} disabled={plan.servings <= 1}><Minus size={14} /></Button>
                        <span className="servings-value">{plan.servings}</span>
                        <Button variant="ghost" size="sm" onClick={() => runPlan(openRecipe, plan.servings + 1)}><Plus size={14} /></Button>
                      </div>
                      <Button variant="primary" onClick={() => addIngredientsToBasket(plan)} disabled={planLoading || selectedIngredientIds.size === 0}>
                        <ShoppingBasket size={15} /> Add {selectedIngredientIds.size} ingredient(s) to basket
                      </Button>
                    </div>
                    <div className="recipe-ingredients">
                      <h3>Ingredients</h3>
                      <div className="ingredient-list">
                        {plan.ingredients.map((ing) => {
                          const checked = selectedIngredientIds.has(ing.id)
                          const hasMatch = (plan.matched_products?.[ing.name]?.length ?? 0) > 0
                          return (
                            <label key={ing.id} className="ingredient-item">
                              <input
                                type="checkbox"
                                checked={checked}
                                disabled={!hasMatch}
                                onChange={() => toggleIngredient(ing.id)}
                              />
                              <span className="ingredient-name">{ing.name}</span>
                              <span className="ingredient-qty">{ing.quantity} {ing.unit}</span>
                              {ing.is_optional && <span className="ingredient-optional">optional</span>}
                              {!hasMatch && <span className="ingredient-unmatched">no match</span>}
                            </label>
                          )
                        })}
                      </div>
                    </div>
                    <div className="recipe-instructions">
                      <h3>Cooking instructions</h3>
                      <p className="recipe-instruction-text">{plan.instructions}</p>
                      <p className="recipe-dietary">
                        Dietary: {(plan.dietary ?? []).map((d) => DIETARY_LABEL[d] || d).join(", ") || "—"}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </article>
        </div>
      )}

      {!openRecipe && (
        <>
          <Section sm className="search-bar">
            <div className="search-wrap">
              <Search size={18} />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search recipes by name, cuisine or ingredient..."
                aria-label="Search recipes"
              />
              {query && <Button variant="ghost" size="sm" onClick={() => setQuery("")}>Clear</Button>}
            </div>
          </Section>

          <Section sm className="filters">
            <div className="filter-wrap">
              <Button variant="ghost" size="sm" onClick={() => {}}>
                <Filter size={14} /> Filters
              </Button>
              <div className="filter-chips">
                <button type="button" className={`diet-chip ${dietaryFilter === "vegetarian" ? "active" : ""}`} onClick={() => setDietaryFilter("vegetarian")}>Vegetarian</button>
                <button type="button" className={`diet-chip ${dietaryFilter === "non-vegetarian" ? "active" : ""}`} onClick={() => setDietaryFilter("non-vegetarian")}>Non-vegetarian</button>
                {cuisines.map((c) => (
                  <button key={c} type="button" className={`filter-chip ${cuisineFilter === c ? "active" : ""}`} onClick={() => setCuisineFilter(c)}>{c}</button>
                ))}
                {categories.map((c) => (
                  <button key={c} type="button" className={`filter-chip ${categoryFilter === c ? "active" : ""}`} onClick={() => setCategoryFilter(c)}>{c}</button>
                ))}
                <button type="button" className="filter-chip reset" onClick={() => { setCuisineFilter(""); setCategoryFilter(""); setDietaryFilter("") }}>Reset</button>
              </div>
            </div>
          </Section>

          <Section sm>
            <SectionHeader kicker="Recipe catalogue" title="Browse recipes" description="Select a recipe to view ingredients, cooking instructions and add matched products to your basket." centered />
            {loading ? (
              <div className="recipe-skeleton-grid">{[0, 1, 2, 3, 4, 5].map((i) => <div key={i} className="recipe-skeleton-card" />)}</div>
            ) : error ? (
              <EmptyState title="Recipes unavailable" description={error} error />
            ) : filtered.length === 0 ? (
              <EmptyState title="No recipes found" description="Try a different search term or clear the filters." />
            ) : (
              <div className="recipe-grid">
                {filtered.map((recipe) => (
                  <Card key={recipe.id} raised className="recipe-card" onClick={() => openRecipeDetail(recipe)}>
                    <CardBody>
                      <CardImage src={RECIPE_IMAGES[recipe.name.toLowerCase()] || heroGrocery} alt={recipe.name} height="180" className="recipe-card__image" />
                      <div className="recipe-card__content">
                        <div className="recipe-card__meta">
                          <Badge variant="sample">{recipe.cuisine || "Indian"}</Badge>
                          <span className="recipe-card__chip"><Clock3 size={12} /> {recipe.cooking_time ?? 30} min</span>
                          <span className="recipe-card__chip"><Users size={12} /> {recipe.default_servings} servings</span>
                        </div>
                        <h3>{recipe.name}</h3>
                        <p className="recipe-card__desc">{recipe.meal_category || "Main course"} · {recipe.region || ""}</p>
                        <div className="recipe-card__tags">
                          {(recipe.dietary_type ?? []).slice(0, 3).map((t) => (
                            <span key={t} className="recipe-card__tag">{DIETARY_LABEL[t] || t}</span>
                          ))}
                        </div>
                        <Button variant="ghost" size="sm" className="recipe-card__plan" onClick={(e) => { e.stopPropagation(); openRecipeDetail(recipe) }}>
                          View recipe <ArrowRight size={13} />
                        </Button>
                      </div>
                    </CardBody>
                  </Card>
                ))}
              </div>
            )}
            <p className="note">Recipes are sourced from the backend catalogue. Duplicate ingredients across multiple recipes are consolidated when you build a basket.</p>
          </Section>
        </>
      )}
    </div>
  )
}
