import { useState } from "react"
import {
  ArrowRight,
  LoaderCircle,
  Plus,
  ShoppingBasket,
  Sparkles,
  AlertCircle,
  CheckCircle2,
  RotateCcw,
  Info,
  PackageSearch,
} from "lucide-react"
import "./AskQuickCart.css"
import logo from "../assets/logo.png"
import { askQuickCart } from "../lib/api"
import type { ProductRecommendation, AskQuickCartResponse } from "../lib/types"
import { useBasketStore } from "../store/basketStore"

const EXAMPLE_QUERIES = [
  "I'm planning a 5-day trip to Goa. What should I buy?",
  "I'm organizing a birthday party for 20 people.",
  "I want to start working out at home.",
  "My room has bed bugs. What products do I need?",
  "I'm moving into a new hostel room.",
  "Plan groceries for a family of 4 for a week.",
]

const WELCOME_PROMPTS = [
  { label: "Weekly groceries", hint: "Plan a week's worth of essentials", query: "Plan weekly groceries for a family of 4" },
  { label: "Recipe ingredients", hint: "Turn any recipe into a shopping list", query: "Ingredients for chicken biryani for 6 people" },
  { label: "Trip planning", hint: "Destination-based grocery basket", query: "I'm planning a 3-day trip to Manali" },
  { label: "Party planning", hint: "Celebration shopping list", query: "Birthday party snacks for 15 people" },
  { label: "Budget shopping", hint: "Shop within a specific budget", query: "Groceries under ₹1500 for 2 people" },
]

const IMAGE_FALLBACK =
  "data:image/svg+xml;charset=UTF-8," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
      <rect width="800" height="600" fill="#f2f8f3"/>
      <circle cx="400" cy="270" r="82" fill="#dcebdd"/>
      <text x="400" y="455" text-anchor="middle" fill="#647067" font-family="Arial" font-size="28">Product image unavailable</text>
    </svg>`,
  )

function isValidImageUrl(url: string): boolean {
  if (!url || typeof url !== "string") return false
  const trimmed = url.trim()
  if (!trimmed) return false
  if (trimmed.includes("quickcommerce.example.com")) return false
  try {
    const parsed = new URL(trimmed)
    return parsed.protocol === "http:" || parsed.protocol === "https:" || parsed.protocol === "data:"
  } catch {
    return false
  }
}

interface Message {
  id: string
  role: "user" | "assistant"
  content?: string
  response?: AskQuickCartResponse
  loading?: boolean
}

export default function AskQuickCart() {
  const [input, setInput] = useState("")
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const addItem = useBasketStore((state) => state.addItem)
  const basketItems = useBasketStore((state) => state.items)

  const getBasketQuantity = (productId: string | number) => {
    const item = basketItems.find((item) => item.id === productId)
    return item?.quantity || 0
  }

  const handleAdd = (product: ProductRecommendation) => {
    addItem({
      id: product.id,
      name: product.name,
      brand: product.brand,
      price: product.price,
      category: product.category,
      imageUrl: product.image_url || "",
      packSize: product.pack_size || "",
      availability: product.availability,
      tags: [],
      source: "sample" as const,
      platform: "sample_catalogue" as const,
      similarity: product.similarity,
      rankingScore: product.ranking_score,
      matchExplanation: product.match_explanation,
      matchingMethod: product.matching_method,
    })
  }

  const handleExample = (query: string) => {
    setInput(query)
  }

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()
    const query = input.trim()
    if (!query || loading) return

    const userMessage: Message = { id: `u_${Date.now()}`, role: "user", content: query }
    const typingMessage: Message = { id: `t_${Date.now()}`, role: "assistant", loading: true }
    setMessages((prev) => [...prev, userMessage, typingMessage])
    setLoading(true)
    setError(null)
    setInput("")

    try {
      const response = await askQuickCart(query)
      setMessages((prev) => {
        const filtered = prev.filter((m) => !m.loading)
        return [...filtered, { id: `a_${Date.now()}`, role: "assistant", response }]
      })
    } catch (err) {
      setMessages((prev) => prev.filter((m) => !m.loading))
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setMessages([])
    setError(null)
    setInput("")
  }

  return (
    <div className="ask-page">
      <aside className="ask-demo-banner" role="status">
        <span className="ask-demo-banner__icon" aria-hidden="true"><Info size={15} /></span>
        <p className="ask-demo-banner__text">
          <strong>DEMO MODE —</strong> Products currently use sample catalogue data. Prices are illustrative; no real order is placed.
        </p>
      </aside>

      <header className="page-heading ask-heading">
        <div>
          <span className="eyebrow">Ask QuickCart</span>
          <h1>Your AI personal shopping assistant</h1>
        </div>
        <button className="secondary-button reset-button" type="button" onClick={handleReset} aria-label="Reset conversation">
          <RotateCcw size={16} /> New conversation
        </button>
      </header>

      <div className="ask-layout">
        <section className="ask-chat" aria-label="Shopping conversation">
          {messages.length === 0 && !loading && (
            <div className="ask-empty">
              <div className="ask-empty-icon">
                <img src={logo} alt="QuickCart AI" className="ask-empty-logo" />
              </div>
              <h2>Hi, I'm QuickCart AI</h2>
              <p>Tell me what you need in plain language — I'll turn it into an organized shopping basket.</p>
              <div className="ask-examples">
                {WELCOME_PROMPTS.map((prompt) => (
                  <button key={prompt.label} type="button" className="ask-example-card" onClick={() => handleExample(prompt.query)}>
                    <span className="ask-example-card__body">
                      <strong>{prompt.label}</strong>
                      <span className="example-hint">{prompt.hint}</span>
                    </span>
                    <span className="ask-example-card__arrow" aria-hidden="true">
                      <ArrowRight size={15} />
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.length > 0 && (
            <div className="ask-message-list">
              {messages.map((message) => {
                if (message.loading) {
                  return (
                    <div className="ask-message assistant-message" key={message.id}>
                      <div className="ask-message-avatar assistant-avatar"><Sparkles size={16} /></div>
                      <div className="ask-message-body">
                        <div className="ask-typing"><LoaderCircle className="spin" size={18} /> Understanding your situation...</div>
                      </div>
                    </div>
                  )
                }
                if (message.role === "user") {
                  return (
                    <div className="ask-message user-message" key={message.id}>
                      <div className="ask-message-body">
                        <p>{message.content}</p>
                      </div>
                    </div>
                  )
                }
                const response = message.response
                if (!response) return null
                return <AssistantMessage key={message.id} response={response} onAdd={handleAdd} getQty={getBasketQuantity} />
              })}
            </div>
          )}

          {error && (
            <div className="ask-error" role="alert">
              <AlertCircle size={18} />
              <span>{error}</span>
            </div>
          )}

          <form className="ask-composer" onSubmit={handleSubmit}>
            <textarea
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Describe your situation... e.g. I'm planning a trip to Goa for 5 days."
              rows={2}
              disabled={loading}
              aria-label="Describe your shopping situation"
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault()
                  handleSubmit(event as unknown as React.FormEvent)
                }
              }}
            />
            <button type="submit" disabled={loading || !input.trim()}>
              {loading ? <LoaderCircle className="spin" size={18} /> : <ArrowRight size={18} />}
              {loading ? "Thinking..." : "Ask QuickCart"}
            </button>
          </form>
          <p className="ask-composer-hint">Press Enter to send · Shift+Enter for a new line</p>
        </section>

        <aside className="ask-sidebar" aria-label="Basket summary">
          <div className="ask-sidebar__head">
            <h2><ShoppingBasket size={18} /> Basket</h2>
            <span className="ask-sidebar__count">
              {basketItems.reduce((sum, i) => sum + (i.quantity || 1), 0)}
            </span>
          </div>
          {basketItems.length === 0 ? (
            <div className="ask-sidebar-empty">
              <span className="ask-sidebar-empty__icon"><PackageSearch size={24} /></span>
              <p>Your basket is empty. Add recommended products from the conversation.</p>
            </div>
          ) : (
            <ul className="ask-sidebar-list">
              {basketItems.map((item) => (
                <li key={item.id}>
                  <span className="ask-sidebar-item__name">{item.name}</span>
                  <b className="ask-sidebar-item__price">₹{(item.price * (item.quantity || 1)).toFixed(2)}</b>
                </li>
              ))}
            </ul>
          )}
          <div className="ask-sidebar-total">
            <span>Estimated total</span>
            <strong>₹{basketItems.reduce((sum, i) => sum + i.price * (i.quantity || 1), 0).toFixed(2)}</strong>
          </div>
        </aside>
      </div>
    </div>
  )
}

function AssistantMessage({
  response,
  onAdd,
  getQty,
}: {
  response: AskQuickCartResponse
  onAdd: (product: ProductRecommendation) => void
  getQty: (productId: string | number) => number
}) {
  const understanding = response.understanding
  const categoryLabel: Record<string, string> = {
    travel: "Travel",
    home_problems: "Home problems",
    personal_care: "Personal care",
    events: "Events",
    fitness: "Fitness",
    daily_essentials: "Daily essentials",
  }

  return (
    <div className="ask-message assistant-message">
      <div className="ask-message-avatar assistant-avatar"><Sparkles size={16} /></div>
      <div className="ask-message-body">
        <div className="assistant-response">
          <div className="assistant-intent">
            <span className="intent-badge">{categoryLabel[understanding.intent_category] || understanding.intent_category}</span>
            {understanding.destination && <span className="intent-meta">Destination: {understanding.destination}</span>}
            {understanding.duration_days && <span className="intent-meta">Duration: {understanding.duration_days} days</span>}
            {understanding.num_people && <span className="intent-meta">People: {understanding.num_people}</span>}
            {understanding.budget_inr && <span className="intent-meta">Budget: ₹{understanding.budget_inr.toLocaleString()}</span>}
            <span className="intent-confidence">{Math.round(understanding.confidence * 100)}% understood</span>
          </div>

          {understanding.shopping_requirements.length > 0 && (
            <div className="assistant-requirements">
              <h3>Shopping list</h3>
              <ol>
                {understanding.shopping_requirements.map((req) => (
                  <li key={req}>{req}</li>
                ))}
              </ol>
            </div>
          )}

          {response.recommendations.length > 0 && (
            <div className="assistant-products">
              <h3>Recommended products</h3>
              <div className="recommendation-grid">
                {response.recommendations.map((product) => (
                  <RecommendationCard key={product.id} product={product} onAdd={onAdd} qty={getQty(product.id)} />
                ))}
              </div>
            </div>
          )}

          {response.unavailable_requirements.length > 0 && (
            <div className="assistant-unavailable">
              <h3>Not available in catalogue</h3>
              <ul>
                {response.unavailable_requirements.map((req) => (
                  <li key={req}>{req}</li>
                ))}
              </ul>
            </div>
          )}

          {response.low_confidence_requirements.length > 0 && (
            <div className="assistant-low-confidence">
              <h3>Low-confidence matches</h3>
              <ul>
                {response.low_confidence_requirements.map((req) => (
                  <li key={req}>{req}</li>
                ))}
              </ul>
            </div>
          )}

          {response.safety_notes.length > 0 && (
            <div className="assistant-safety">
              <h3><Info size={15} /> Safety notes</h3>
              <ul>
                {response.safety_notes.map((note) => (
                  <li key={note}>{note}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="assistant-total">
            <span>Estimated total (recommended items)</span>
            <strong>₹{response.estimated_total.toFixed(2)}</strong>
          </div>
        </div>
      </div>
    </div>
  )
}

function RecommendationCard({
  product,
  onAdd,
  qty,
}: {
  product: ProductRecommendation
  onAdd: (product: ProductRecommendation) => void
  qty: number
}) {
  return (
    <article className="recommendation-card">
      <div className="recommendation-image">
        {isValidImageUrl(product.image_url || "") ? (
          <img
            src={product.image_url}
            alt={product.name}
            loading="lazy"
            onError={(event) => {
              event.currentTarget.onerror = null
              event.currentTarget.src = IMAGE_FALLBACK
            }}
          />
        ) : (
          <PackageSearch size={34} />
        )}
        <span className={`match-badge ${product.confidence_tier}`}>
          {product.confidence_tier === "high" ? "High match" : product.confidence_tier === "medium" ? "Medium match" : "Low match"}
        </span>
      </div>
      <div className="recommendation-info">
        <p className="recommendation-brand">{product.brand}</p>
        <h4>{product.name}</h4>
        <span className="recommendation-pack">{product.pack_size || "Pack size unavailable"}</span>
        <p className="recommendation-why">{product.why_recommended}</p>
        <div className="recommendation-meta">
          <span>₹{product.price.toFixed(2)}</span>
          {product.suggested_quantity && product.suggested_quantity > 1 && (
            <span className="suggested-qty">Qty {product.suggested_quantity}</span>
          )}
        </div>
        {product.availability === "out_of_stock" && <span className="out-of-stock">Unavailable</span>}
        <button
          type="button"
          className="add-to-basket"
          onClick={() => onAdd(product)}
          disabled={product.availability === "out_of_stock" || qty > 0}
          aria-label={qty > 0 ? `${product.name} already in basket` : `Add ${product.name} to basket`}
        >
          {qty > 0 ? <><CheckCircle2 size={15} /> In basket</> : <><Plus size={15} /> Add</>}
        </button>
      </div>
    </article>
  )
}
