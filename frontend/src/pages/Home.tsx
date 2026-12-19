import { useEffect, useState, useCallback } from "react"
import { ArrowRight, ClipboardList, Leaf, ShoppingBasket, Sparkles, WandSparkles, Clock3, Users, MapPin, Flame, Factory, LoaderCircle } from "lucide-react"
import { Link, useNavigate } from "react-router-dom"
import "./Home.css"
import { Section, SectionHeader, Button, Card, CardBody, CardImage, Badge, Status, EmptyState, SourceTag, Icon } from "../components/ui"
import aiShoppingAssistant from "../assets/ai-shopping-assistant.png"
import heroGrocery from "../assets/hero-grocery.png"
import tripPlanner from "../assets/trip-planner.png"
import eventPlanner from "../assets/event-planner.png"
import listRecognition from "../assets/list-recognition.png"
import logo from "../assets/logo.png"
import { fetchRecipes, type RecipePlanInput } from "../lib/basketApi"
import { recipeImageFor } from "../lib/recipes"
import { planRecipe } from "../lib/api"
import type { RecipePlanResponse } from "../lib/api"
import type { Product } from "../lib/types"
import { useBasketStore } from "../store/basketStore"

const SUGGESTED_PROMPTS = [
  "Plan groceries for my week",
  "Help me cook chicken biryani",
  "Plan groceries for my Manali trip",
  "Prepare a birthday party shopping list",
  "Check what I need to restock",
]

const STORE_PROMPT_KEY = "qc:suggested-prompt"

function setSuggestedPrompt(prompt: string) {
  try { sessionStorage.setItem(STORE_PROMPT_KEY, prompt) } catch { /* noop */ }
}

export default function Home() {
  const navigate = useNavigate()
  const addItem = useBasketStore((state) => state.addItem)
  const [recipes, setRecipes] = useState<Array<{ id: string; name: string; default_servings: number; cooking_time?: number; dietary_type?: string[]; region?: string; meal_category?: string; cuisine?: string }>>([])
  const [recipesLoading, setRecipesLoading] = useState(true)
  const [recipesError, setRecipesError] = useState<string | null>(null)
  const [convoInput, setConvoInput] = useState("")
  const [convoLoading, setConvoLoading] = useState(false)

  // Prefill a suggested prompt coming from the AI assistant page
  useEffect(() => {
    try {
      const stored = sessionStorage.getItem(STORE_PROMPT_KEY)
      if (stored) {
        setConvoInput(stored)
        sessionStorage.removeItem(STORE_PROMPT_KEY)
      }
    } catch { /* noop */ }
  }, [])

  const loadRecipes = useCallback(async () => {
    setRecipesLoading(true)
    setRecipesError(null)
    try {
      const { recipes: list } = await fetchRecipes()
      setRecipes(list.slice(0, 6))
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err)
      setRecipesError(
        /Failed to fetch|NetworkError|connection/i.test(message)
          ? "Unable to load featured recipes — the backend is not reachable. Start the backend (uvicorn app.main:app --port 8000) and refresh."
          : "Unable to load featured recipes."
      )
    } finally {
      setRecipesLoading(false)
    }
  }, [])

  useEffect(() => { loadRecipes() }, [loadRecipes])

  const handleConvoSubmit = (event: React.FormEvent) => {
    event.preventDefault()
    const q = convoInput.trim()
    if (!q) return
    setSuggestedPrompt(q)
    navigate("/ask-quickcart")
  }

  const handleSuggested = (prompt: string) => {
    setSuggestedPrompt(prompt)
    navigate("/ask-quickcart")
  }

  const handleRecipePlan = async (recipe: { name: string; default_servings: number }) => {
    setConvoLoading(true)
    try {
      const result = await planRecipe(recipe.name, recipe.default_servings)
      if (!result.parsed_successfully) throw new Error(result.error || "Could not plan this recipe.")
      const matches = result.matched_products ?? {}
      let added = 0
      for (const ing of result.ingredients) {
        const productList = matches[ing.name]
        if (!productList?.length) continue
        const match = productList[0]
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
      if (added === 0) {
        // Fallback: still open basket-plan so user can review
        navigate(`/basket-plan`)
      } else {
        navigate("/basket")
      }
    } catch {
      navigate("/ask-quickcart")
    } finally {
      setConvoLoading(false)
    }
  }

  return (
    <div className="home-page">
      <Section sm>
        <div className="hero">
          <div className="hero-copy">
            <span className="hero-badge">
              <Sparkles size={14} /> AI-powered shopping assistant
            </span>
            <h1 className="hero-title">Plan groceries.<br />Cook recipes.<br />Prepare for trips.</h1>
            <p className="hero-lead">
              QuickCart AI turns everyday needs — recipes, trips, parties and pantry restocking — into organised shopping lists and optimised baskets through a conversational assistant.
            </p>
            <div className="hero-actions">
              <Button variant="primary" size="md" onClick={() => navigate("/ask-quickcart")}>
                <Sparkles size={16} /> Start with AI Assistant <ArrowRight size={17} />
              </Button>
              <Button variant="secondary" onClick={() => navigate("/recipes")}>
                <ClipboardList size={16} /> Browse Recipes
              </Button>
            </div>
            <div className="hero-trust">
              <span><Leaf size={15} /> Pantry-aware planning</span>
              <span><ShoppingBasket size={15} /> One optimised basket</span>
              <span><MapPin size={15} /> Trip &amp; event ready</span>
            </div>
          </div>
          <div className="hero-art">
            <CardImage
              src={aiShoppingAssistant}
              alt="QuickCart AI shopping assistant"
              height={470}
              className="hero-image"
            />
            <div className="hero-float">
              <span className="float-label"><Leaf size={15} /> Fresh choice</span>
            </div>
          </div>
        </div>
      </Section>

      <Section sm className="convo-section">
        <div className="convo-card">
          <div className="convo-copy">
            <span className="qc-kicker">Conversational shopping</span>
            <h2>Tell QuickCart what you need</h2>
            <p>Describe your situation in plain language and get a ready-to-shop basket.</p>
          </div>
          <form className="convo-form" onSubmit={handleConvoSubmit}>
            <input
              value={convoInput}
              onChange={(e) => setConvoInput(e.target.value)}
              placeholder="e.g. Plan groceries for my Manali trip for 3 people"
              aria-label="Conversational shopping input"
            />
            <Button variant="primary" loading={convoLoading} type="submit">
              {convoLoading ? <LoaderCircle className="spin" size={17} /> : <ArrowRight size={17} />}
              {convoLoading ? "Understanding..." : "Ask QuickCart"}
            </Button>
          </form>
          <p className="convo-hint">Try: "I want to cook paneer butter masala for 5 people"</p>
        </div>
      </Section>

      <Section>
        <div className="prompts">
          <div className="prompts-header">
            <span className="qc-kicker">Suggested prompts</span>
            <h2>Start a conversation</h2>
          </div>
          <div className="prompt-chips">
            {SUGGESTED_PROMPTS.map((prompt) => (
              <button
                key={prompt}
                type="button"
                className="prompt-chip"
                onClick={() => handleSuggested(prompt)}
              >
                {prompt} <ArrowRight size={14} />
              </button>
            ))}
          </div>
        </div>
      </Section>

      <Section sm>
        <SectionHeader
          kicker="Featured recipes"
          title="Cooking made simple"
          description="Pick a recipe and QuickCart AI plans the ingredients, checks your pantry and adds matches to your basket."
          centered
        />
        {recipesLoading ? (
          <div className="recipes-skeleton">
            {[0, 1, 2].map((i) => (
                <div key={i} className="recipe-skeleton-card">
                  <div className="sk-image" /><div className="sk-body"></div>
                </div>
            ))}
          </div>
        ) : recipesError ? (
          <EmptyState title="Recipes unavailable" description={recipesError} error />
        ) : recipes.length === 0 ? (
          <EmptyState title="No recipes available" description="The recipe catalogue is not reachable right now." />
        ) : (
          <div className="recipe-grid">
            {recipes.map((recipe) => (
              <Card key={recipe.id} raised className="recipe-card">
                <CardBody>
                  <CardImage
                    src={recipeImageFor(recipe.name, heroGrocery)}
                    alt={recipe.name}
                    height={170}
                    className="recipe-card__image"
                  />
                  <div className="recipe-meta">
                    <Badge variant="sample">Recipe</Badge>
                    <span className="recipe-time"><Clock3 size={13} /> {recipe.cooking_time ?? 30} min</span>
                    <span className="recipe-servings"><Users size={13} /> {recipe.default_servings} servings</span>
                  </div>
                  <h3>{recipe.name}</h3>
                  <p className="recipe-desc">{recipe.cuisine || "Indian cuisine"} · {recipe.meal_category || "Main course"}</p>
                  <div className="recipe-tags">
                    {(recipe.dietary_type ?? []).slice(0, 3).map((tag) => (
                      <span key={tag} className="recipe-tag">{tag}</span>
                    ))}
                  </div>
                  <div className="recipe-actions">
                    <Button variant="ghost" size="sm" onClick={() => handleRecipePlan(recipe)} className="recipe-plan-btn">
                      Plan ingredients <ArrowRight size={13} />
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => navigate(`/recipes?q=${encodeURIComponent(recipe.name)}`)} className="recipe-view-btn">
                      View recipe <ArrowRight size={13} />
                    </Button>
                  </div>
                </CardBody>
              </Card>
            ))}
          </div>
        )}
      </Section>

      <Section>
        <SectionHeader
          kicker="Plan for any occasion"
          title="Trips and events"
          description="Generate grocery baskets for travel and celebrations."
          centered
        />
        <div className="feature-grid">
          <Card raised className="feature-card feature-card--trip">
            <CardImage src={tripPlanner} alt="Trip planner" height={200} className="feature-image" />
            <SourceTag source="sample" className="feature-source" />
            <CardBody>
              <span className="feature-kicker">Trip Planner</span>
              <h3>Travel grocery planner</h3>
              <p>Destination, duration, travellers and meals — converted into a deduplicated grocery basket.</p>
              <Button variant="ghost" size="sm" onClick={() => navigate("/trip-planner")}>
                Plan trip <ArrowRight size={13} />
              </Button>
            </CardBody>
          </Card>
          <Card raised className="feature-card feature-card--event">
            <CardImage src={eventPlanner} alt="Event planner" height={200} className="feature-image" />
            <SourceTag source="sample" className="feature-source" />
            <CardBody>
              <span className="feature-kicker">Event Planner</span>
              <h3>Party &amp; celebration list</h3>
              <p>Birthdays, gatherings and picnics with menu suggestions and estimated quantities.</p>
              <Button variant="ghost" size="sm" onClick={() => navigate("/event-planner")}>
                Plan event <ArrowRight size={13} />
              </Button>
            </CardBody>
          </Card>
        </div>
      </Section>

      <Section sm className="works-section">
        <SectionHeader
          kicker="How QuickCart AI works"
          title="From request to basket"
          description="A conversational assistant that organises your grocery shopping in a few steps."
          centered
        />
        <div className="steps-grid">
          {[1, 2, 3, 4, 5, 6].map((n) => {
            const step = STEPS[n - 1]
            return (
              <Card key={n} className="step-card">
                <div className="step-number">{n}</div>
                <div className="step-body">
                  <h3>{step.title}</h3>
                  <p>{step.desc}</p>
                </div>
              </Card>
            )
          })}
        </div>
      </Section>

      <Section sm className="cta-section">
        <div className="cta-card">
          <div className="cta-copy">
            <span className="qc-kicker qc-kicker--mint">Ready to shop smarter?</span>
            <h2>Start your first basket with QuickCart AI</h2>
          </div>
          <div className="cta-actions">
            <Button variant="primary" onClick={() => navigate("/ask-quickcart")}>
              <Sparkles size={16} /> Open AI Assistant
            </Button>
            <Button variant="secondary" onClick={() => navigate("/recipes")}>
              Browse Recipes <ArrowRight size={16} />
            </Button>
          </div>
        </div>
      </Section>

      <footer className="premium-footer">
        <div className="footer-inner">
          <div className="footer-brand">
            <img src={logo} alt="QuickCart AI" className="footer-logo" />
            <div>
              <strong>QuickCart <span>AI</span></strong>
              <p>AI-powered grocery discovery and shopping preparation.</p>
            </div>
          </div>
          <nav aria-label="Footer navigation">
            <Link to="/">Home</Link>
            <Link to="/ask-quickcart">AI Assistant</Link>
            <Link to="/recipes">Recipes</Link>
            <Link to="/shopping-list">Shopping List</Link>
            <Link to="/basket">My Basket</Link>
            <Link to="/about">About</Link>
          </nav>
          <p className="footer-meta">Frontend portfolio project · React · TypeScript · Zustand</p>
        </div>
      </footer>
    </div>
  )
}

const STEPS = [
  { title: "Tell QuickCart AI what you need", desc: "Describe a recipe, trip, event or household list in plain language." },
  { title: "It understands your requirements", desc: "The assistant parses items, quantities, people and any budget you supply." },
  { title: "It prepares your shopping list", desc: "Ingredients are organised, deduplicated and checked against your pantry." },
  { title: "It recommends matching products", desc: "Products are matched from the catalogue with prices and availability." },
  { title: "You review and add to basket", desc: "Adjust quantities, remove duplicates and confirm your basket." },
  { title: "Checkout on your preferred platform", desc: "Hand off to Blinkit, Zepto or Instamart to complete purchase." },
]
