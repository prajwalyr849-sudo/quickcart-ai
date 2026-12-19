import { useEffect, useMemo, useRef, useState } from "react"
import {
  AlertCircle,
  ArrowRight,
  Check,
  ChefHat,
  Clock3,
  Leaf,
  LoaderCircle,
  Plus,
  RotateCcw,
  Search,
  Send,
  ShoppingBasket,
  Sparkles,
  Users,
  X,
} from "lucide-react"
import { Link, useNavigate, useSearchParams } from "react-router-dom"
import "./Recipes.css"
import { Button, Card, Badge, EmptyState } from "../components/ui"
import heroGrocery from "../assets/hero-grocery.png"
import logo from "../assets/logo.png"
import grains from "../assets/categories/grains.jpeg"
import vegetables from "../assets/categories/vegetables.jpeg"
import dairy from "../assets/categories/dairy.jpeg"
import snacks from "../assets/categories/snacks.jpeg"
import { fetchRecipes, type Recipe } from "../lib/basketApi"
import { recipeImageFor, DIETARY_LABEL } from "../lib/recipes"
import { planRecipe } from "../lib/api"
import type { RecipePlanResponse } from "../lib/api"
import type { MatchedProduct, Product } from "../lib/types"
import { useBasketStore } from "../store/basketStore"

const LOCAL_RECIPE_IMAGES: Record<string, string> = {
  "dal fry": grains,
  "kanda poha": grains,
  "aloo paratha": grains,
  "lemon rice": grains,
  "bisi bele bath": grains,
  "ven pongal": grains,
  "ragi mudde": grains,
  "curd rice": dairy,
  "palak paneer": dairy,
  "aloo gobi": vegetables,
  "chole masala": vegetables,
  "rajma masala": vegetables,
  "vegetable sambar": vegetables,
  "tomato rasam": vegetables,
  "vegetable kurma": vegetables,
  "coconut chutney": snacks,
  "onion pakora": snacks,
  "pav bhaji": snacks,
}

const CATEGORY_IMAGES: Record<string, string> = {
  grains,
  vegetables,
  dairy,
  snacks,
}

const SUGGESTED_PROMPTS = [
  "I want to cook paneer butter masala.",
  "Suggest a healthy vegetarian dinner.",
  "What can I cook with potatoes and onions?",
  "Plan dinner for four people under ₹300.",
  "Suggest a quick breakfast recipe.",
]

const FEATURED_IDS = [
  "paneer_butter_masala",
  "chicken_biryani",
  "masala_dosa",
  "vegetable_pulao",
]

const INGREDIENT_HINTS: Array<{ pattern: RegExp; hints: string[] }> = [
  { pattern: /\b(potato|potatoes|aloo)\b/, hints: ["aloo"] },
  { pattern: /\b(onion|onions|kanda)\b/, hints: ["kanda"] },
  { pattern: /\b(cauliflower|gobi)\b/, hints: ["gobi"] },
  { pattern: /\b(chickpea|chole|chana)\b/, hints: ["chole"] },
  { pattern: /\b(dal|dhal)\b/, hints: ["dal"] },
]

const recipeImage = (name: string) =>
  LOCAL_RECIPE_IMAGES[name.toLowerCase()] || recipeImageFor(name, heroGrocery)

function recipeImageFallback(name: string): string {
  const key = name.toLowerCase()
  if (key.includes("paneer") || key.includes("curd rice")) return dairy
  if (/(dosa|upma|vada|poha|paratha|chilla|pongal|mudde|pulao|biryani|bisi|rasam|sambar|kurma)/.test(key)) return grains
  if (/(chutney|pakora|bhaji)/.test(key)) return snacks
  return vegetables
}

function RecipePhoto({ name, alt, className = "" }: { name: string; alt: string; className?: string }) {
  return (
    <div className={`recipe-photo ${className}`.trim()}>
      <img
        src={recipeImage(name)}
        alt={alt}
        loading="lazy"
        onError={(event) => {
          const image = event.currentTarget
          if (image.dataset.fallbackApplied === "1") return
          image.dataset.fallbackApplied = "1"
          image.src = recipeImageFallback(name)
        }}
      />
    </div>
  )
}

function dietaryLabel(recipe: Recipe): string {
  const types = (recipe.dietary_type ?? []).map((type) => type.toLowerCase())
  if (types.includes("vegan")) return "Vegan"
  if (types.includes("vegetarian")) return "Vegetarian"
  if (types.includes("gluten-free")) return "Gluten-free"
  if (types.includes("high-protein")) return "High protein"
  if (types.includes("halal")) return "Halal"
  return "Everyday favourite"
}

function planDietaryLabels(plan: RecipePlanResponse): string[] {
  return (plan.dietary ?? []).map((type) => DIETARY_LABEL[type] || type)
}

function splitSteps(instructions: string): string[] {
  const steps = instructions
    .split(/(?=\d+\.\s)/)
    .map((step) => step.trim())
    .filter(Boolean)
  return steps.length > 1 ? steps : [instructions.trim()].filter(Boolean)
}

interface MatchedEntry {
  ingredient: string
  match: MatchedProduct
}

function collectMatchedEntries(plan: RecipePlanResponse): MatchedEntry[] {
  const seen = new Set<string | number>()
  const entries: MatchedEntry[] = []
  for (const ingredient of plan.ingredients) {
    for (const match of plan.matched_products?.[ingredient.name] ?? []) {
      if (!match || seen.has(match.id)) continue
      if (typeof match.price !== "number" || match.price <= 0) continue
      seen.add(match.id)
      entries.push({ ingredient: ingredient.name, match })
    }
  }
  return entries
}

function collectMatched(plan: RecipePlanResponse): MatchedProduct[] {
  return collectMatchedEntries(plan).map((entry) => entry.match)
}

function pendingMatches(
  plan: RecipePlanResponse,
  basketItems: Product[],
): MatchedProduct[] {
  const inBasket = new Set(basketItems.map((item) => item.id))
  return collectMatched(plan).filter((match) => !inBasket.has(match.id))
}

function pickSuggestions(query: string, recipes: Recipe[]): Recipe[] {
  const q = query.toLowerCase()
  const isVeg = /vegetarian|vegan|plant-based|meatless/.test(q)
  const isBreakfast = /breakfast|morning/.test(q)
  const isDinner = /dinner|evening/.test(q)

  let pool = recipes

  const matchedHints = INGREDIENT_HINTS.filter((entry) => entry.pattern.test(q)).flatMap((entry) => entry.hints)
  if (matchedHints.length > 0) {
    const hinted = pool.filter((recipe) => {
      const name = recipe.name.toLowerCase()
      return matchedHints.some((hint) => name.includes(hint))
    })
    if (hinted.length > 0) pool = hinted
  }

  if (isVeg) {
    const vegetarian = pool.filter((recipe) =>
      (recipe.dietary_type ?? []).some((type) => ["vegetarian", "vegan", "gluten-free"].includes(type.toLowerCase())),
    )
    if (vegetarian.length > 0) pool = vegetarian
  }

  if (isBreakfast) {
    const breakfast = pool.filter((recipe) => (recipe.meal_category ?? "").toLowerCase() === "breakfast")
    if (breakfast.length > 0) pool = breakfast
  } else if (isDinner) {
    const mains = pool.filter((recipe) => (recipe.meal_category ?? "").toLowerCase() === "main")
    if (mains.length > 0) pool = mains
  }

  const scored = pool.map((recipe) => {
    const time = recipe.cooking_time ?? 30
    return {
      recipe,
      score: 1000 - time + (isVeg ? 40 : 0) + (isBreakfast ? 80 : 0),
    }
  })
  scored.sort((a, b) => b.score - a.score)
  return scored.slice(0, 3).map((entry) => entry.recipe)
}

function isUnknownRecipeError(error: unknown): boolean {
  const message = error instanceof Error ? error.message : String(error)
  return /422|Unknown dish|Failed to parse|Could not parse/i.test(message)
}

function isNetworkError(error: unknown): boolean {
  const message = error instanceof Error ? error.message : String(error)
  return /Failed to fetch|NetworkError|Load failed/i.test(message)
}

type ChatMessage =
  | { id: string; role: "user"; content: string }
  | { id: string; role: "assistant"; loading: true }
  | { id: string; role: "assistant"; plan: RecipePlanResponse }
  | { id: string; role: "assistant"; note: string; recipes: Recipe[] }
  | { id: string; role: "assistant"; error: string; query: string }

export default function Recipes() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const addItem = useBasketStore((state) => state.addItem)
  const basketItems = useBasketStore((state) => state.items)

  const [recipes, setRecipes] = useState<Recipe[]>([])
  const [catalogueLoading, setCatalogueLoading] = useState(true)
  const [catalogueError, setCatalogueError] = useState<string | null>(null)
  const [showAll, setShowAll] = useState(false)
  const [catalogueQuery, setCatalogueQuery] = useState(searchParams.get("q") || "")
  const [dietaryFilter, setDietaryFilter] = useState<"vegetarian" | "non-vegetarian" | "">("")

  const [input, setInput] = useState("")
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [loading, setLoading] = useState(false)
  const scrollRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const [openRecipe, setOpenRecipe] = useState<Recipe | null>(null)
  const [plan, setPlan] = useState<RecipePlanResponse | null>(null)
  const [planLoading, setPlanLoading] = useState(false)
  const [planError, setPlanError] = useState<string | null>(null)
  const [selectedIngredientIds, setSelectedIngredientIds] = useState<Set<string>>(new Set())

  const loadRecipes = async () => {
    setCatalogueLoading(true)
    setCatalogueError(null)
    try {
      const { recipes: list } = await fetchRecipes()
      setRecipes(list as Recipe[])
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err)
      setCatalogueError(
        /Failed to fetch|NetworkError|connection/i.test(message)
          ? "Unable to load the recipe catalogue — the backend is not reachable. Start the backend (uvicorn app.main:app --port 8000) and refresh. You can still chat with QuickCart AI."
          : "Unable to load the recipe catalogue. You can still chat with QuickCart AI."
      )
    } finally {
      setCatalogueLoading(false)
    }
  }

  useEffect(() => {
    void loadRecipes()
  }, [])

  useEffect(() => {
    const element = textareaRef.current
    if (!element) return
    element.style.height = "auto"
    element.style.height = `${Math.min(element.scrollHeight, 120)}px`
  }, [input])

  useEffect(() => {
    const scroller = scrollRef.current
    if (!scroller) return
    scroller.scrollTo({ top: scroller.scrollHeight, behavior: "smooth" })
  }, [messages, loading])

  useEffect(() => {
    if (!openRecipe) return
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") setOpenRecipe(null)
    }
    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [openRecipe])

  const filteredCatalogue = useMemo(() => {
    const query = catalogueQuery.trim().toLowerCase()
    return recipes.filter((recipe) => {
      if (query && !recipe.name.toLowerCase().includes(query)) return false
      if (dietaryFilter === "vegetarian") {
        const types = (recipe.dietary_type ?? []).map((type) => type.toLowerCase())
        if (!types.includes("vegetarian") && !types.includes("vegan")) return false
      }
      if (dietaryFilter === "non-vegetarian") {
        const types = (recipe.dietary_type ?? []).map((type) => type.toLowerCase())
        if (types.includes("vegetarian") || types.includes("vegan")) return false
      }
      return true
    })
  }, [recipes, catalogueQuery, dietaryFilter])

  const featured = useMemo(() => {
    return FEATURED_IDS.map((id) => recipes.find((recipe) => recipe.id === id)).filter((recipe): recipe is Recipe => Boolean(recipe))
  }, [recipes])

  const openRecipeDetail = (recipe: Recipe, initialPlan?: RecipePlanResponse | null) => {
    setOpenRecipe(recipe)
    setPlan(initialPlan ?? null)
    setPlanError(null)
    setPlanLoading(false)
    if (initialPlan) {
      const matched = new Set<string>()
      for (const ingredient of initialPlan.ingredients) {
        if ((initialPlan.matched_products?.[ingredient.name]?.length ?? 0) > 0) matched.add(ingredient.name)
      }
      setSelectedIngredientIds(matched)
    } else {
      setSelectedIngredientIds(new Set())
    }
  }

  const closeDetail = () => {
    setOpenRecipe(null)
    setPlan(null)
    setSelectedIngredientIds(new Set())
    setPlanError(null)
  }

  const runPlan = async (recipe: Recipe, servings: number) => {
    setPlanLoading(true)
    setPlanError(null)
    setPlan(null)
    setSelectedIngredientIds(new Set())
    try {
      const result = await planRecipe(recipe.name, servings)
      if (!result.parsed_successfully) throw new Error(result.error || "Could not plan this recipe.")
      setPlan(result)
      const matched = new Set<string>()
      for (const ingredient of result.ingredients) {
        if ((result.matched_products?.[ingredient.name]?.length ?? 0) > 0) matched.add(ingredient.name)
      }
      setSelectedIngredientIds(matched)
    } catch (error) {
      setPlanError(error instanceof Error ? error.message : "Recipe planning failed.")
    } finally {
      setPlanLoading(false)
    }
  }

  const toggleIngredient = (id: string) => {
    setSelectedIngredientIds((previous) => {
      const next = new Set(previous)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  useEffect(() => {
    if (!openRecipe) return
    if (plan || planLoading || planError) return
    void runPlan(openRecipe, openRecipe.default_servings)
  }, [openRecipe, plan, planLoading, planError])

  const addProductsToBasket = (products: MatchedProduct[]) => {
    const inBasket = new Set(basketItems.map((item) => item.id))
    let added = 0
    for (const match of products) {
      if (!match || inBasket.has(match.id)) continue
      if (typeof match.price !== "number" || match.price <= 0) continue
      addItem({
        id: match.id,
        name: match.name,
        brand: match.brand || "Unknown",
        price: match.price,
        packSize: match.pack_size || "",
        category: match.category || "",
        imageUrl: match.image_url || "",
        availability: match.availability || "in_stock",
        tags: [],
        platform: "sample_catalogue",
        source: "sample" as const,
        similarity: match.similarity,
        rankingScore: match.ranking_score,
        matchExplanation: match.match_explanation,
      })
      inBasket.add(match.id)
      added++
    }
    return added
  }

  const addPlanToBasket = (recipePlan: RecipePlanResponse) => {
    addProductsToBasket(collectMatched(recipePlan))
  }

  const addSelectedToBasket = (recipePlan: RecipePlanResponse) => {
    const products = recipePlan.ingredients.flatMap((ingredient) => {
      if (!selectedIngredientIds.has(ingredient.name)) return []
      return (recipePlan.matched_products?.[ingredient.name] ?? []).slice(0, 1)
    })
    return addProductsToBasket(products)
  }

  const openPlanRecipe = (recipePlan: RecipePlanResponse) => {
    const known = recipes.find((recipe) => recipe.id === recipePlan.recipe.id)
    const recipe = known ?? {
      id: recipePlan.recipe.id,
      name: recipePlan.recipe.name,
      default_servings: recipePlan.servings,
      region: recipePlan.recipe.region,
      meal_category: recipePlan.meal_type,
      cuisine: "Indian",
      difficulty: recipePlan.difficulty,
      cooking_time: recipePlan.cooking_time,
      dietary_type: recipePlan.dietary,
    }
    openRecipeDetail(recipe, recipePlan)
  }

  const sendQuery = async (rawQuery: string) => {
    const query = rawQuery.trim()
    if (!query || loading) return

    const userMessage: ChatMessage = { id: `u_${Date.now()}`, role: "user", content: query }
    const typingMessage: ChatMessage = { id: `t_${Date.now()}`, role: "assistant", loading: true }
    setMessages((previous) => [...previous, userMessage, typingMessage])
    setInput("")
    setLoading(true)

    try {
      const result = await planRecipe(query)
      if (!result.parsed_successfully) throw new Error(result.error || "Could not plan this recipe.")
      setMessages((previous) => [
        ...previous.filter((message) => !("loading" in message)),
        { id: `a_${Date.now()}`, role: "assistant", plan: result },
      ])
    } catch (error) {
      if (isUnknownRecipeError(error)) {
        const suggestions = pickSuggestions(query, recipes)
        if (suggestions.length > 0) {
          setMessages((previous) => [
            ...previous.filter((message) => !("loading" in message)),
            {
              id: `a_${Date.now()}`,
              role: "assistant",
              note: "I couldn't find a specific recipe to plan for that yet. Here are a few real options from the catalogue — tap Plan to build the full ingredient list and basket matches.",
              recipes: suggestions,
            },
          ])
        } else {
          setMessages((previous) => [
            ...previous.filter((message) => !("loading" in message)),
            {
              id: `a_${Date.now()}`,
              role: "assistant",
              error: "I couldn't find a recipe for that request in the catalogue. Try naming a specific dish.",
              query,
            },
          ])
        }
      } else if (isNetworkError(error)) {
        setMessages((previous) => [
          ...previous.filter((message) => !("loading" in message)),
          {
            id: `a_${Date.now()}`,
            role: "assistant",
            error: "We couldn't reach the recipe planner. Check your connection and try again.",
            query,
          },
        ])
      } else {
        setMessages((previous) => [
          ...previous.filter((message) => !("loading" in message)),
          {
            id: `a_${Date.now()}`,
            role: "assistant",
            error: error instanceof Error ? error.message : "Something went wrong while planning that recipe.",
            query,
          },
        ])
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    void sendQuery(input)
  }

  const clearConversation = () => {
    setMessages([])
    setInput("")
  }

  return (
    <div className="recipes-page">
      <div className="recipes-orb recipes-orb--one" aria-hidden="true" />
      <div className="recipes-orb recipes-orb--two" aria-hidden="true" />

      <header className="recipes-header">
        <div className="recipes-header__text">
          <span className="recipes-eyebrow">
            <Sparkles size={14} /> QuickCart AI · Recipe assistant
          </span>
          <h1>What would you like to cook today?</h1>
          <p>Tell QuickCart AI what you're craving. Discover recipes, understand ingredients and build your shopping basket.</p>
        </div>
        <Link to="/basket" className="basket-pill">
          <ShoppingBasket size={17} />
          My basket
          <b>{basketItems.reduce((sum, item) => sum + (item.quantity || 1), 0)}</b>
        </Link>
      </header>

      <section className="assistant-shell" aria-label="QuickCart AI recipe assistant">
        <div className="chat-identity">
          <div className="chat-identity__avatar">
            <img src={logo} alt="QuickCart AI" className="chat-logo" />
          </div>
          <div className="chat-identity__meta">
            <strong>QuickCart AI</strong>
            <span>Recipe assistant · online</span>
          </div>
          <div className="chat-identity__actions">
            <span className="chat-status">
              <span className="chat-status__dot" /> Ready
            </span>
            <button type="button" className="chat-clear" onClick={clearConversation} aria-label="Start a new conversation" title="New conversation">
              <RotateCcw size={16} />
            </button>
          </div>
        </div>

        <div className="chat-scroll" ref={scrollRef}>
          {messages.length === 0 && !loading && (
            <div className="chat-welcome">
              <div className="chat-welcome__avatar">
                <img src={logo} alt="QuickCart AI" className="chat-logo" />
              </div>
              <h2>Hi, I'm QuickCart AI</h2>
              <p>
                Tell me what you'd like to cook and I'll find a recipe, scale the ingredients for your servings,
                and match them to products you can add to your basket.
              </p>
              <div className="chat-prompts">
                {SUGGESTED_PROMPTS.map((prompt) => (
                  <button key={prompt} type="button" onClick={() => void sendQuery(prompt)}>
                    {prompt}
                  </button>
                ))}
              </div>
              <div className="chat-welcome__foot">
                <span><Leaf size={13} /> Recipe plans</span>
                <span><ShoppingBasket size={13} /> Basket matching</span>
                <span><Clock3 size={13} /> Real-time cooking times</span>
              </div>
            </div>
          )}

          {messages.map((message) => {
            if (message.role === "user") {
              return (
                <div className="chat-row chat-row--user" key={message.id}>
                  <div className="chat-bubble">{message.content}</div>
                </div>
              )
            }

            if ("loading" in message) {
              return (
                <div className="chat-row chat-row--assistant" key={message.id}>
                  <div className="chat-avatar chat-avatar--assistant"><Sparkles size={16} /></div>
                  <div className="chat-bubble chat-bubble--typing">
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="chat-typing-label">Finding your recipe…</span>
                  </div>
                </div>
              )
            }

            if ("plan" in message) {
              const recipePlan = message.plan
              const pending = pendingMatches(recipePlan, basketItems)
              return (
                <div className="chat-row chat-row--assistant" key={message.id}>
                  <div className="chat-avatar chat-avatar--assistant"><ChefHat size={16} /></div>
                  <div className="chat-bubble chat-bubble--plan">
                    <AssistantPlan
                      plan={recipePlan}
                      pendingCount={pending.length}
                      onAdd={() => addPlanToBasket(recipePlan)}
                      onView={() => openPlanRecipe(recipePlan)}
                    />
                  </div>
                </div>
              )
            }

            if ("recipes" in message) {
              return (
                <div className="chat-row chat-row--assistant" key={message.id}>
                  <div className="chat-avatar chat-avatar--assistant"><Sparkles size={16} /></div>
                  <div className="chat-bubble">
                    <p className="chat-note">{message.note}</p>
                    <div className="chat-suggestion-list">
                      {message.recipes.map((recipe) => (
                        <div className="chat-suggestion" key={recipe.id}>
                          <div className="chat-suggestion__photo">
                            <RecipePhoto name={recipe.name} alt={recipe.name} />
                          </div>
                          <div className="chat-suggestion__meta">
                            <strong>{recipe.name}</strong>
                            <span>
                              {recipe.meal_category || "Main"} · {recipe.cooking_time ?? 30} min · {recipe.default_servings} servings
                            </span>
                          </div>
                          <div className="chat-suggestion__actions">
                            <Button size="sm" variant="secondary" onClick={() => void sendQuery(`${recipe.name} for ${recipe.default_servings} people`)}>
                              Plan
                            </Button>
                            <Button size="sm" variant="ghost" onClick={() => openRecipeDetail(recipe)}>
                              View
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )
            }

            return (
              <div className="chat-row chat-row--assistant" key={message.id}>
                <div className="chat-avatar chat-avatar--assistant"><AlertCircle size={16} /></div>
                <div className="chat-bubble">
                  <div className="chat-error" role="alert">
                    <AlertCircle size={18} />
                    <div>
                      <strong>{message.error}</strong>
                      <button type="button" onClick={() => void sendQuery(message.query)}>Try again</button>
                    </div>
                  </div>
                </div>
              </div>
            )
          })}
        </div>

        <form className="chat-composer" onSubmit={handleSubmit}>
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault()
                void sendQuery(input)
              }
            }}
            placeholder="Ask QuickCart AI what you'd like to cook…"
            rows={1}
            disabled={loading}
            aria-label="Message QuickCart AI"
          />
          <button type="submit" className="chat-send" disabled={loading || !input.trim()} aria-label="Send message">
            {loading ? <LoaderCircle className="spin" size={19} /> : <Send size={19} />}
          </button>
        </form>
        <p className="chat-composer-hint">Press Enter to send · Shift+Enter for a new line</p>
      </section>

      <section className="discover">
        <div className="discover-head">
          <div>
            <span className="qc-kicker">Curated for you</span>
            <h2>Discover something delicious</h2>
            <p>A small selection of loved Indian dishes. Open any recipe for scaled ingredients, instructions and basket matches.</p>
          </div>
          <Button variant="secondary" onClick={() => setShowAll((previous) => !previous)}>
            {showAll ? "Show highlights" : `Browse all ${recipes.length || 24} recipes`}
            <ArrowRight size={15} />
          </Button>
        </div>

        {catalogueLoading ? (
          <div className="discover-grid">
            {[0, 1, 2, 3].map((index) => (
              <div className="discover-card discover-card--skeleton" key={index} />
            ))}
          </div>
        ) : catalogueError ? (
          <EmptyState
            title="Recipe catalogue unavailable"
            description={catalogueError}
            error
            icon={<ChefHat size={24} />}
          />
        ) : (
          <>
            <div className="discover-grid">
              {featured.map((recipe) => (
                <Card raised className="discover-card" key={recipe.id}>
                  <div className="discover-card__media">
                    <RecipePhoto name={recipe.name} alt={recipe.name} />
                    <span className="discover-card__time"><Clock3 size={13} /> {recipe.cooking_time ?? 30} min</span>
                  </div>
                  <div className="discover-card__body">
                    <div className="discover-card__badges">
                      <Badge variant="sample">{recipe.cuisine || "Indian"}</Badge>
                      <span className="diet-pill"><Leaf size={12} /> {dietaryLabel(recipe)}</span>
                    </div>
                    <h3>{recipe.name}</h3>
                    <p className="discover-card__desc">{recipe.region || "Curated Indian recipe"}</p>
                    <div className="discover-card__meta">
                      <span><Users size={13} /> {recipe.default_servings} servings</span>
                      <span><Clock3 size={13} /> {recipe.cooking_time ?? 30} min</span>
                    </div>
                    <Button variant="secondary" size="sm" className="discover-card__action" onClick={() => openRecipeDetail(recipe)}>
                      View recipe <ArrowRight size={14} />
                    </Button>
                  </div>
                </Card>
              ))}
            </div>

            {showAll && (
              <div className="catalogue">
                <div className="catalogue-head">
                  <h3>Full recipe catalogue</h3>
                  <span className="catalogue-count">{filteredCatalogue.length} recipes</span>
                </div>
                <div className="catalogue-tools">
                  <div className="catalogue-search">
                    <Search size={17} />
                    <input
                      value={catalogueQuery}
                      onChange={(event) => setCatalogueQuery(event.target.value)}
                      placeholder="Search all recipes by name..."
                      aria-label="Search all recipes"
                    />
                    {catalogueQuery && (
                      <button type="button" onClick={() => setCatalogueQuery("")} aria-label="Clear recipe search">
                        <X size={15} />
                      </button>
                    )}
                  </div>
                  <div className="catalogue-filters">
                    <button
                      type="button"
                      className={`filter-chip ${dietaryFilter === "vegetarian" ? "active" : ""}`}
                      onClick={() => setDietaryFilter("vegetarian")}
                    >
                      Vegetarian
                    </button>
                    <button
                      type="button"
                      className={`filter-chip ${dietaryFilter === "non-vegetarian" ? "active" : ""}`}
                      onClick={() => setDietaryFilter("non-vegetarian")}
                    >
                      Non-vegetarian
                    </button>
                    <button
                      type="button"
                      className="filter-chip reset"
                      onClick={() => {
                        setDietaryFilter("")
                        setCatalogueQuery("")
                      }}
                    >
                      Reset
                    </button>
                  </div>
                </div>

                {filteredCatalogue.length === 0 ? (
                  <EmptyState title="No recipes found" description="Try a different search term or clear the filters." />
                ) : (
                  <div className="catalogue-grid">
                    {filteredCatalogue.map((recipe) => (
                      <Card raised className="catalogue-card" key={recipe.id}>
                        <div className="catalogue-card__media">
                          <RecipePhoto name={recipe.name} alt={recipe.name} />
                          <span className="catalogue-card__time"><Clock3 size={12} /> {recipe.cooking_time ?? 30} min</span>
                        </div>
                        <div className="catalogue-card__body">
                          <div className="catalogue-card__badges">
                            <Badge variant="sample">{recipe.cuisine || "Indian"}</Badge>
                            <span className="diet-pill"><Leaf size={12} /> {dietaryLabel(recipe)}</span>
                          </div>
                          <h3>{recipe.name}</h3>
                          <p>{recipe.region || "Curated Indian recipe"}</p>
                          <div className="catalogue-card__meta">
                            <span><Users size={12} /> {recipe.default_servings} servings</span>
                            <span>{recipe.meal_category || "Main"}</span>
                          </div>
                          <Button variant="ghost" size="sm" className="catalogue-card__action" onClick={() => openRecipeDetail(recipe)}>
                            View recipe <ArrowRight size={13} />
                          </Button>
                        </div>
                      </Card>
                    ))}
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </section>

      <section className="announcement">
        <div className="announcement__inner">
          <div className="announcement__glow" aria-hidden="true" />
          <div className="announcement__icon"><Sparkles size={24} /></div>
          <span className="announcement__eyebrow">Coming soon</span>
          <h2>More recipes and ingredients are coming soon!</h2>
          <p>We're continuously expanding our recipe collection and grocery intelligence to help you discover more meals and ingredients.</p>
        </div>
      </section>

      {openRecipe && (
        <div className="recipe-detail" role="dialog" aria-modal="true" aria-label={`${openRecipe.name} recipe`} onClick={(event) => { if (event.target === event.currentTarget) closeDetail() }}>
          <div className="recipe-detail__backdrop" onClick={closeDetail} />
          <article className="recipe-detail__card">
            <button type="button" className="recipe-detail__close" onClick={closeDetail} aria-label="Close recipe details">
              <X size={20} />
            </button>
            <div className="recipe-detail__body">
              <div className="recipe-detail__media">
                <RecipePhoto name={openRecipe.name} alt={openRecipe.name} />
                <div className="recipe-detail__media-overlay">
                  <Badge variant="sample">{openRecipe.cuisine || "Indian"}</Badge>
                  <span>{recipeDietaryLabel(openRecipe)}</span>
                </div>
              </div>
              <div className="recipe-detail__content">
                <div className="recipe-detail__header">
                  <div className="recipe-detail__meta">
                    <span className="recipe-detail__chip"><Clock3 size={13} /> {openRecipe.cooking_time ?? 30} min</span>
                    <span className="recipe-detail__chip"><Users size={13} /> {openRecipe.default_servings} servings</span>
                    {openRecipe.difficulty && <span className="recipe-detail__chip">{openRecipe.difficulty}</span>}
                    {openRecipe.meal_category && <span className="recipe-detail__chip">{openRecipe.meal_category}</span>}
                  </div>
                  <h2>{openRecipe.name}</h2>
                  <p className="recipe-detail__desc">{openRecipe.region || "Curated Indian recipe"}</p>
                </div>

                {(planLoading || planError) && (
                  <div className="recipe-detail__plan-state">
                    {planLoading && (
                      <>
                        <LoaderCircle className="spin" size={18} /> Planning ingredients and matching products...
                      </>
                    )}
                    {planError && <span className="error-text">{planError}</span>}
                  </div>
                )}

                {plan && (
                  <div className="recipe-detail__plan">
                    <div className="recipe-plan-controls">
                      <label htmlFor="recipe-servings">Servings</label>
                      <div className="servings-control">
                        <Button variant="ghost" size="sm" onClick={() => runPlan(openRecipe, Math.max(1, plan.servings - 1))} disabled={planLoading || plan.servings <= 1} aria-label="Decrease servings">
                          <span aria-hidden="true">−</span>
                        </Button>
                        <span id="recipe-servings" className="servings-value">{plan.servings}</span>
                        <Button variant="ghost" size="sm" onClick={() => runPlan(openRecipe, plan.servings + 1)} disabled={planLoading} aria-label="Increase servings">
                          <Plus size={16} />
                        </Button>
                      </div>
                      <Button
                        variant="primary"
                        onClick={() => {
                          if (addSelectedToBasket(plan) > 0) navigate("/basket")
                        }}
                        disabled={planLoading || selectedIngredientIds.size === 0}
                      >
                        <ShoppingBasket size={15} /> Add {selectedIngredientIds.size} ingredient(s) to basket
                      </Button>
                    </div>

                    <div className="recipe-ingredients">
                      <h3>Ingredients</h3>
                      <div className="ingredient-list">
                        {plan.ingredients.map((ingredient, index) => {
                          const checked = selectedIngredientIds.has(ingredient.name)
                          const matches = plan.matched_products?.[ingredient.name] ?? []
                          const hasMatch = matches.length > 0
                          const match = matches[0]
                          return (
                            <label key={`${ingredient.name}-${index}`} className="ingredient-item">
                              <input
                                type="checkbox"
                                checked={checked}
                                disabled={!hasMatch}
                                onChange={() => toggleIngredient(ingredient.name)}
                              />
                              <span className="ingredient-name">{ingredient.name}</span>
                              <span className="ingredient-qty">{ingredient.quantity} {ingredient.unit}</span>
                              {ingredient.is_optional && <span className="ingredient-optional">optional</span>}
                              {hasMatch && match && (
                                <span className="ingredient-match">
                                  {match.name} · ₹{match.price.toFixed(2)}
                                </span>
                              )}
                              {!hasMatch && <span className="ingredient-unmatched">no match</span>}
                            </label>
                          )
                        })}
                      </div>
                    </div>

                    <div className="recipe-instructions">
                      <h3>Cooking instructions</h3>
                      <ol className="recipe-instruction-list">
                        {splitSteps(plan.instructions).map((step, index) => (
                          <li key={index}>{step}</li>
                        ))}
                      </ol>
                      <p className="recipe-dietary">
                        Dietary: {planDietaryLabels(plan).join(", ") || "—"}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </article>
        </div>
      )}
    </div>
  )
}

function AssistantPlan({
  plan,
  pendingCount,
  onAdd,
  onView,
}: {
  plan: RecipePlanResponse
  pendingCount: number
  onAdd: () => void
  onView: () => void
}) {
  const dishName = plan.recipe?.name || plan.dish
  const steps = splitSteps(plan.instructions)
  const matchedEntries = collectMatchedEntries(plan)
  const matched = matchedEntries.map((entry) => entry.match)

  return (
    <div className="chat-plan">
      <div className="chat-plan__head">
        <div className="chat-plan__photo">
          <RecipePhoto name={dishName} alt={dishName} />
        </div>
        <div className="chat-plan__titles">
          <span className="chat-plan__badge"><ChefHat size={13} /> {plan.meal_type || "Recipe"}</span>
          <h3>{dishName}</h3>
          <div className="chat-plan__meta">
            <span><Clock3 size={13} /> {plan.cooking_time} min</span>
            <span><Users size={13} /> {plan.servings} servings</span>
            {plan.difficulty && <span>{plan.difficulty}</span>}
          </div>
        </div>
      </div>

      <div className="chat-plan__diet">
        {planDietaryLabels(plan).map((label) => (
          <span key={label} className="diet-pill"><Leaf size={12} /> {label}</span>
        ))}
      </div>

      <div className="chat-plan__section">
        <h4>Cooking instructions</h4>
        {steps.length > 0 ? (
          <ol className="chat-steps">
            {steps.map((step, index) => <li key={index}>{step}</li>)}
          </ol>
        ) : (
          <p className="chat-instructions">Instructions are not available for this recipe.</p>
        )}
      </div>

      <div className="chat-plan__section">
        <div className="chat-plan__section-head">
          <h4>Ingredients</h4>
          <span>{plan.servings} servings</span>
        </div>
        <ul className="chat-ingredients">
          {plan.ingredients.map((ingredient, index) => {
            const matches = plan.matched_products?.[ingredient.name] ?? []
            const match = matches[0]
            return (
              <li key={`${ingredient.name}-${index}`} className={`chat-ingredient ${match ? "is-matched" : "is-unmatched"}`}>
                <span className="chat-ingredient__mark">{match ? <Check size={13} /> : null}</span>
                <span className="chat-ingredient__name">
                  {ingredient.name}
                  {ingredient.is_optional && <em>optional</em>}
                </span>
                <span className="chat-ingredient__qty">{ingredient.quantity} {ingredient.unit}</span>
                {match && <span className="chat-ingredient__product">{match.name}</span>}
              </li>
            )
          })}
        </ul>
      </div>

      {matched.length > 0 && (
        <div className="chat-plan__section">
          <h4>Matched products</h4>
          <ul className="chat-products">
            {matchedEntries.map(({ ingredient, match }) => (
              <li key={match.id}>
                <span className="chat-products__ingredient">{ingredient}</span>
                <span className="chat-products__product">{match.name}</span>
                <span className="chat-products__pack">{match.pack_size || "Standard pack"}</span>
                <span className="chat-products__price">₹{match.price.toFixed(2)}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="chat-plan__actions">
        <Button variant="primary" onClick={onAdd} disabled={pendingCount === 0}>
          {pendingCount === 0 ? (
            <><Check size={16} /> In basket</>
          ) : (
            <><ShoppingBasket size={16} /> Add {pendingCount} matched {pendingCount === 1 ? "item" : "items"} to basket</>
          )}
        </Button>
        <Button variant="ghost" onClick={onView}>View full recipe</Button>
      </div>
      {pendingCount === 0 && matched.length > 0 && (
        <p className="chat-plan__success">
          <Check size={14} /> All matched ingredients are in your basket. <Link to="/basket">View basket</Link>
        </p>
      )}
    </div>
  )
}

function recipeDietaryLabel(recipe: Recipe): string {
  const types = (recipe.dietary_type ?? []).map((type) => type.toLowerCase())
  if (types.includes("vegan")) return "Vegan"
  if (types.includes("vegetarian")) return "Vegetarian"
  if (types.includes("gluten-free")) return "Gluten-free"
  if (types.includes("high-protein")) return "High protein"
  if (types.includes("halal")) return "Halal"
  return "Everyday recipe"
}