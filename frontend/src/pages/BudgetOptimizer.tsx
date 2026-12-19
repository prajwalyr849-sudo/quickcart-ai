// QuickCart AI — Budget Optimizer
// Plans a grocery basket within a specified budget.
import { useState } from "react"
import { ArrowRight, Zap, ShoppingBasket, Sparkles, LoaderCircle, Target } from "lucide-react"
import "./AskQuickCart.css"
import { Section, SectionHeader, Button, Card, CardBody, Badge, EmptyState, SourceTag } from "../components/ui"
import { useBasketStore } from "../store/basketStore"

interface BudgetInputs {
  budget: number
  people: number
  preference: string
}

const DEFAULT_INPUTS: BudgetInputs = {
  budget: 1000,
  people: 2,
  preference: "vegetarian",
}

const budgetItems: Array<{ name: string; price: number; packSize: string; category: string }> = [
  { name: "Basmati Rice", price: 120, packSize: "1 kg", category: "Rice & Grains" },
  { name: "Toor Dal", price: 140, packSize: "1 kg", category: "Dals & Pulses" },
  { name: "Milk", price: 52, packSize: "1 L", category: "Dairy & Eggs" },
  { name: "Fresh Vegetables", price: 100, packSize: "2 kg", category: "Vegetables" },
  { name: "Cooking Oil", price: 185, packSize: "1 L", category: "Oils & Spices" },
  { name: "Onions", price: 40, packSize: "1 kg", category: "Vegetables" },
  { name: "Potatoes", price: 35, packSize: "1 kg", category: "Vegetables" },
  { name: "Tea", price: 180, packSize: "250 g", category: "Beverages" },
  { name: "Biscuits", price: 55, packSize: "300 g", category: "Snacks & Biscuits" },
  { name: "Salt", price: 20, packSize: "1 kg", category: "Essentials" },
]

export default function BudgetOptimizer() {
  const [inputs, setInputs] = useState<BudgetInputs>({ ...DEFAULT_INPUTS })
  const [plan, setPlan] = useState<{
    budget: number
    people: number
    preference: string
    items: Array<{ name: string; price: number; packSize: string; category: string; quantity: number }>
    total: number
    remaining: number
  } | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const addItem = useBasketStore((state) => state.addItem)

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault()
    if (!inputs.budget || inputs.budget <= 0) {
      setError("Please enter a valid budget.")
      return
    }
    setLoading(true)
    setError(null)
    try {
      const selected = budgetItems.slice()
      // Greedy: pick cheapest first until budget is reached
      selected.sort((a, b) => a.price - b.price)
      const chosen: Array<{ name: string; price: number; packSize: string; category: string; quantity: number }> = []
      let total = 0
      for (const item of selected) {
        if (total + item.price <= inputs.budget) {
          chosen.push({ ...item, quantity: 1 })
          total += item.price
        }
      }
      setPlan({
        budget: inputs.budget,
        people: inputs.people,
        preference: inputs.preference,
        items: chosen,
        total,
        remaining: inputs.budget - total,
      })
    } catch {
      setError("Unable to optimize budget. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  const addAllToBasket = () => {
    if (!plan) return
    for (const item of plan.items) {
      addItem({
        id: `budget-${item.name.toLowerCase().replace(/\s+/g, "-")}`,
        name: item.name,
        brand: "Demo Catalogue",
        price: item.price,
        availability: "in_stock",
        packSize: item.packSize,
        category: item.category,
        imageUrl: "",
        tags: [item.category.toLowerCase(), "budget"],
        platform: "sample_catalogue",
        source: "sample",
      })
    }
  }

  return (
    <div className="ask-page">
      <aside className="demo-banner" role="status">
        <div className="demo-banner__icon" aria-hidden="true"><Target size={18} /></div>
        <div className="demo-banner__content">
          <div className="demo-banner__header">
            <span className="demo-banner__label">DEMO MODE</span>
            <span className="demo-banner__subtitle">Budget-aware grocery planning</span>
          </div>
          <p className="demo-banner__message">
            Set a budget and number of people. QuickCart AI selects items to maximize value within your budget. Prices are illustrative.
          </p>
        </div>
      </aside>

      <header className="page-heading ask-heading">
        <div>
          <span className="eyebrow">Budget Optimizer</span>
          <h1>Budget-aware grocery planning</h1>
        </div>
      </header>

      <div className="ask-layout">
        <section className="ask-chat" aria-label="Budget optimizer form">
          <form className="budget-form" onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-group">
                <label>Budget (₹) <span>*</span></label>
                <input
                  type="number"
                  min="100"
                  max="100000"
                  value={inputs.budget}
                  onChange={(e) => setInputs({ ...inputs, budget: Math.max(100, Number(e.target.value) || 100) })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Number of people</label>
                <input
                  type="number"
                  min="1"
                  max="20"
                  value={inputs.people}
                  onChange={(e) => setInputs({ ...inputs, people: Math.max(1, Number(e.target.value) || 1) })}
                />
              </div>
              <div className="form-group">
                <label>Dietary preference</label>
                <select
                  value={inputs.preference}
                  onChange={(e) => setInputs({ ...inputs, preference: e.target.value })}
                >
                  <option value="vegetarian">Vegetarian</option>
                  <option value="non-vegetarian">Non-vegetarian</option>
                  <option value="vegan">Vegan</option>
                </select>
              </div>
            </div>
            {error && <div className="list-error" role="alert">{error}</div>}
            <button type="submit" className="primary-button" disabled={loading}>
              {loading ? <LoaderCircle className="spin" size={18} /> : <ArrowRight size={18} />}
              {loading ? "Optimizing..." : "Optimize basket"}
            </button>
          </form>
        </section>

        {plan && (
          <section className="ask-sidebar" aria-label="Budget basket summary">
            <h2>
              <ShoppingBasket size={18} /> Optimized basket
            </h2>
            <p className="trip-meta">{plan.people} people · {plan.preference}</p>
            <ul className="ask-sidebar-list">
              {plan.items.map((item) => (
                <li key={item.name}>
                  <span>{item.name}</span>
                  <b>₹{item.price.toFixed(2)}</b>
                </li>
              ))}
            </ul>
            <div className="ask-sidebar-total">
              <span>Total</span>
              <strong>₹{plan.total.toFixed(2)}</strong>
            </div>
            <div className="ask-sidebar-total" style={{ color: "#15803d", fontWeight: 800 }}>
              <span>Remaining</span>
              <strong>₹{plan.remaining.toFixed(2)}</strong>
            </div>
            <button className="primary-button" type="button" onClick={addAllToBasket} disabled={loading}>
              <ShoppingBasket size={17} /> Add all to basket
            </button>
          </section>
        )}
      </div>

      {plan && (
        <section className="trip-section">
          <SectionHeader kicker="Optimized selection" title="Items within your budget" centered />
          <div className="recipe-grid">
            {plan.items.map((item) => (
              <Card key={item.name} raised className="feature-card">
                <CardBody>
                  <span className="feature-kicker">{item.category}</span>
                  <h3>{item.name}</h3>
                  <p>{item.packSize} · ₹{item.price.toFixed(2)}</p>
                  <Button variant="ghost" size="sm" onClick={() => addItem({
                    id: `budget-single-${item.name.toLowerCase().replace(/\s+/g, "-")}`,
                    name: item.name,
                    brand: "Demo Catalogue",
                    price: item.price,
                    availability: "in_stock",
                    packSize: item.packSize,
                    category: item.category,
                    imageUrl: "",
                    tags: [item.category.toLowerCase(), "budget"],
                    platform: "sample_catalogue",
                    source: "sample",
                  })}>
                    Add to basket <ArrowRight size={13} />
                  </Button>
                </CardBody>
              </Card>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}
