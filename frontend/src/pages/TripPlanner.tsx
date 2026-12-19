// QuickCart AI — Trip Planner
// Generates a realistic, personalised grocery basket for travel:
// destination, duration, travellers, meals per day, budget, accommodation
// and travel context, with a day-by-day meal plan and intelligent quantities.
// Prices are illustrative catalogue estimates — no live retailer data and no
// real order is placed.
import { useCallback, useMemo, useState } from "react"
import {
  ArrowRight,
  Briefcase,
  Clock3,
  MapPin,
  Users,
  ShoppingBasket,
  LoaderCircle,
  DollarSign,
  Trash2,
  Edit,
  RefreshCw,
  Sun,
  Snowflake,
  Bed,
  Flame,
  Utensils,
  Moon,
} from "lucide-react"
import "./TripEventPlanner.css"
import {
  Section,
  SectionHeader,
  Button,
  Card,
  CardImage,
  Badge,
  DemoBanner,
} from "../components/ui"
import tripPlanner from "../assets/trip-planner.png"
import { categoryImageFor } from "../lib/categoryImages"
import { useBasketStore } from "../store/basketStore"
import { planTrip } from "../lib/api"
import type {
  TripPlanRequest,
  TripPlanResponse,
  TripLineItem,
  DayMealPlan,
  AccommodationContext,
} from "../lib/types"

interface TripPlanInputs {
  destination: string
  durationDays: number
  travellers: number
  mealsPerDay: number
  budget?: number
  accommodationType: string
  hasKitchen: boolean
  hasRefrigeration: boolean
  mealsProvided: boolean
  transportMode: string
  foodArrangement: string
}

const DEFAULT_INPUTS: TripPlanInputs = {
  destination: "",
  durationDays: 3,
  travellers: 1,
  mealsPerDay: 2,
  budget: undefined,
  accommodationType: "hotel",
  hasKitchen: false,
  hasRefrigeration: true,
  mealsProvided: false,
  transportMode: "road",
  foodArrangement: "mixed",
}

const ACCOMMODATION_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "hotel", label: "Hotel" },
  { value: "resort", label: "Resort" },
  { value: "hostel", label: "Hostel" },
  { value: "self_catering", label: "Self-catering / apartment" },
  { value: "other", label: "Other" },
]

const TRANSPORT_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "road", label: "Road trip (car / bus)" },
  { value: "train", label: "Train" },
  { value: "flight", label: "Flight" },
  { value: "other", label: "Other" },
]

const FOOD_ARRANGEMENT_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "grocery_based", label: "Grocery-based meals (cook yourself)" },
  { value: "ready_to_eat", label: "Ready-to-eat food" },
  { value: "snacks_beverages", label: "Snacks and beverages only" },
  { value: "mixed", label: "Mixed (groceries + ready-to-eat)" },
]

function required(label: string) {
  return <span>{label} <span className="tp-required">*</span></span>
}

function field(
  icon: React.ReactNode,
  label: string,
  input: React.ReactNode,
  hint: string,
) {
  return (
    <div className="te-form-field">
      <div className="te-field-wrapper">
        <span className="te-label">{icon} {required(label)}</span>
        {input}
      </div>
      <p className="te-hint">{hint}</p>
    </div>
  )
}

function numberField(
  icon: React.ReactNode,
  label: string,
  hint: string,
  value: number,
  onChange: (v: number) => void,
  min: number,
  max: number,
) {
  return field(
    icon,
    label,
    <input
      type="number"
      min={min}
      max={max}
      value={value}
      onChange={(e) => onChange(Math.max(min, Number(e.target.value) || min))}
      className="te-field-input"
    />,
    hint,
  )
}

function selectField(
  icon: React.ReactNode,
  label: string,
  hint: string,
  value: string,
  onChange: (v: string) => void,
  options: Array<{ value: string; label: string }>,
) {
  return field(
    icon,
    label,
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="te-field-select"
    >
      {options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>,
    hint,
  )
}

export default function TripPlanner() {
  const [inputs, setInputs] = useState<TripPlanInputs>({ ...DEFAULT_INPUTS })
  const [plan, setPlan] = useState<TripPlanResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [editingId, setEditingId] = useState<string | null>(null)
  const [customPacks, setCustomPacks] = useState<Record<string, number>>({})
  const [removedIds, setRemovedIds] = useState<Set<string>>(new Set())
  const addItem = useBasketStore((state) => state.addItem)

  const setField = (key: keyof TripPlanInputs, value: any) =>
    setInputs((prev) => ({ ...prev, [key]: value }))

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!inputs.destination.trim()) {
      setError("Please enter a destination.")
      return
    }
    setLoading(true)
    setError(null)
    setEditingId(null)
    setCustomPacks({})
    setRemovedIds(new Set())
    try {
      const request: TripPlanRequest = {
        destination: inputs.destination.trim(),
        duration_days: inputs.durationDays,
        travellers: inputs.travellers,
        meals_per_day: inputs.mealsPerDay,
        budget_inr: inputs.budget && inputs.budget > 0 ? inputs.budget : undefined,
        accommodation: {
          accommodation_type: inputs.accommodationType,
          has_kitchen: inputs.hasKitchen,
          has_refrigeration: inputs.hasRefrigeration,
          meals_provided: inputs.mealsProvided,
          transport_mode: inputs.transportMode,
        },
        food_arrangement: inputs.foodArrangement,
      }
      const response = await planTrip(request)
      setPlan(response)
    } catch {
      setError("Unable to generate trip plan. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  const regenerate = useCallback(() => {
    handleSubmit(new Event("submit") as unknown as React.FormEvent)
  }, [handleSubmit])

  const packsFor = (item: TripLineItem): number =>
    customPacks[item.id] ?? item.packs_needed

  const lineTotalFor = (item: TripLineItem): number =>
    Math.round(packsFor(item) * item.unit_price * 100) / 100

  const updatePacks = (itemId: string, value: number) => {
    const packs = Math.max(1, value)
    setCustomPacks((prev) => ({ ...prev, [itemId]: packs }))
  }

  const toggleRemove = (itemId: string) => {
    setRemovedIds((prev) => {
      const next = new Set(prev)
      if (next.has(itemId)) next.delete(itemId)
      else next.add(itemId)
      return next
    })
  }

  const isRemoved = (itemId: string) => removedIds.has(itemId)

  const addSingleToBasket = (item: TripLineItem) => {
    addItem({
      id: `trip-${item.id}`,
      name: item.name,
      brand: item.brand,
      price: item.unit_price,
      availability: item.availability,
      packSize: item.pack_size,
      category: item.category,
      imageUrl: item.image_url,
      tags: item.tags,
      platform: "sample_catalogue",
      source: "sample",
      quantity: packsFor(item),
    })
  }

  const addAllToBasket = () => {
    if (!plan) return
    for (const cat of plan.basket) {
      for (const item of cat.items) {
        if (isRemoved(item.id)) continue
        addItem({
          id: `trip-${item.id}`,
          name: item.name,
          brand: item.brand,
          price: item.unit_price,
          availability: item.availability,
          packSize: item.pack_size,
          category: item.category,
          imageUrl: item.image_url,
          tags: item.tags,
          platform: "sample_catalogue",
          source: "sample",
          quantity: packsFor(item),
        })
      }
    }
  }

  const activeItems = useMemo(() => {
    const items: Array<{ category: string; item: TripLineItem }> = []
    if (!plan) return items
    for (const cat of plan.basket) {
      for (const item of cat.items) {
        if (!isRemoved(item.id)) items.push({ category: cat.category, item })
      }
    }
    return items
  }, [plan, removedIds])

  const planTotal = useMemo(() => {
    let sum = 0
    for (const { item } of activeItems) sum += lineTotalFor(item)
    return Math.round(sum * 100) / 100
  }, [activeItems])

  const budget = plan?.budget
  const remaining = budget?.remaining_budget

  const demoNotice = (
    <DemoBanner
      label="DEMO MODE"
      subtitle="Travel grocery planner"
      message={
        "Prices are illustrative catalogue estimates — not live retailer prices, " +
        "and no real order is placed. The budget is a maximum ceiling, not a " +
        "target to spend."
      }
      icon={<MapPin size={18} />}
    />
  )

  const priceBasisBadge = (item: TripLineItem) => (
    <Badge
      variant={item.price_basis === "live_estimate" ? "live" : "sample"}
      className="te-item-source"
    >
      {item.price_basis === "live_estimate" ? "Live estimate" : "Illustrative"}
    </Badge>
  )

  if (loading) {
    return (
      <div className="te-page">
        {demoNotice}
        <Section sm className="tp-loading-section">
          <div className="tp-loading-panel" role="status" aria-label="Planning trip">
            <LoaderCircle className="spin" size={30} />
            <h2>Planning your trip basket</h2>
            <p>
              We're preparing grocery recommendations for{" "}
              {inputs.destination || "your destination"}.
            </p>
          </div>
        </Section>
      </div>
    )
  }

  return (
    <div className="te-page">
      {demoNotice}

      {!plan && (
        <>
          <Section>
            <div className="te-hero">
              <div className="te-hero-content">
                <span className="te-hero-kicker">Trip Planner</span>
                <h1>Plan smarter. Travel better.</h1>
                <p>
                  Generate a personalised grocery basket for your trip. Tell us your
                  destination, duration, travellers, meals and where you're staying,
                  and we'll build an intelligent shopping list with quantities.
                </p>
                <Button variant="secondary" size="md" onClick={() => setError(null)}>
                  Start over <ArrowRight size={15} />
                </Button>
              </div>
              <div className="te-hero-visual">
                <CardImage
                  src={tripPlanner}
                  alt="Travel destination"
                  height={420}
                  className="te-hero-image"
                />
              </div>
            </div>
          </Section>

          <Section sm className="tp-form-section">
            <SectionHeader
              kicker="Plan your trip"
              title="Trip details"
              description={
                "Enter your destination, how long you're staying, how many people " +
                "are travelling and where you'll be eating."
              }
            />
            <form className="trip-form" onSubmit={handleSubmit}>
              <div className="te-form-grid">
                {field(
                  <MapPin size={16} />,
                  "Destination",
                  <input
                    value={inputs.destination}
                    onChange={(e) => setField("destination", e.target.value)}
                    placeholder="e.g. Goa, Manali, Delhi"
                    required
                    className="te-field-input"
                  />,
                  "Where are you travelling to?"
                )}
                {numberField(
                  <Clock3 size={16} />,
                  "Duration (days)",
                  "Length of your stay",
                  inputs.durationDays,
                  (v) => setField("durationDays", v),
                  1,
                  30,
                )}
                {numberField(
                  <Users size={16} />,
                  "Travellers",
                  "Number of people travelling",
                  inputs.travellers,
                  (v) => setField("travellers", v),
                  1,
                  20,
                )}
                {numberField(
                  <ArrowRight size={16} />,
                  "Meals per day",
                  "Meals to cover with groceries each day",
                  inputs.mealsPerDay,
                  (v) => setField("mealsPerDay", v),
                  1,
                  4,
                )}
                {numberField(
                  <DollarSign size={16} />,
                  "Budget (optional, maximum)",
                  "Maximum spend in ₹. The basket will not try to spend this fully.",
                  inputs.budget ?? 0,
                  (v) => setField("budget", v > 0 ? v : undefined),
                  0,
                  1000000,
                )}
                {selectField(
                  <Bed size={16} />,
                  "Accommodation",
                  "Where you'll be staying affects what you can cook/store.",
                  inputs.accommodationType,
                  (v) => setField("accommodationType", v),
                  ACCOMMODATION_OPTIONS,
                )}
                {selectField(
                  <Flame size={16} />,
                  "Transport",
                  "How you're travelling affects how much you can carry.",
                  inputs.transportMode,
                  (v) => setField("transportMode", v),
                  TRANSPORT_OPTIONS,
                )}
                {selectField(
                  <Utensils size={16} />,
                  "Food arrangement",
                  "How you plan to eat on the trip.",
                  inputs.foodArrangement,
                  (v) => setField("foodArrangement", v),
                  FOOD_ARRANGEMENT_OPTIONS,
                )}
                <div className="te-form-field full">
                  <div className="te-field-wrapper" style={{ alignItems: "start", gap: "10px" }}>
                    <input
                      type="checkbox"
                      checked={inputs.hasKitchen}
                      onChange={(e) => setField("hasKitchen", e.target.checked)}
                      className="te-field-input"
                      style={{ width: 18, height: 18, paddingLeft: 0 } as any}
                    />
                    <span className="te-label">
                      <Sun size={16} /> Access to a kitchen
                    </span>
                  </div>
                  <p className="te-hint">
                    When off, raw cooking ingredients (rice, dal, vegetables, oil)
                    are excluded and ready-to-eat options are suggested.
                  </p>
                </div>
                <div className="te-form-field full">
                  <div className="te-field-wrapper" style={{ alignItems: "start", gap: "10px" }}>
                    <input
                      type="checkbox"
                      checked={inputs.hasRefrigeration}
                      onChange={(e) => setField("hasRefrigeration", e.target.checked)}
                      className="te-field-input"
                      style={{ width: 18, height: 18, paddingLeft: 0 } as any}
                    />
                    <span className="te-label">
                      <Snowflake size={16} /> Refrigeration available
                    </span>
                  </div>
                  <p className="te-hint">
                    When off, perishable items (milk, eggs, fruits, vegetables) are
                    limited and shelf-stable items are preferred.
                  </p>
                </div>
                <div className="te-form-field full">
                  <div className="te-field-wrapper" style={{ alignItems: "start", gap: "10px" }}>
                    <input
                      type="checkbox"
                      checked={inputs.mealsProvided}
                      onChange={(e) => setField("mealsProvided", e.target.checked)}
                      className="te-field-input"
                      style={{ width: 18, height: 18, paddingLeft: 0 } as any}
                    />
                    <span className="te-label">
                      <Bed size={16} /> Meals provided by accommodation
                    </span>
                  </div>
                  <p className="te-hint">
                    When on, grocery quantities are reduced because some meals are
                    covered by your stay.
                  </p>
                </div>
              </div>
              {error && (
                <div className="te-error" role="alert">
                  <span className="te-error-icon">!</span> {error}
                </div>
              )}
              <div className="te-actions tp-actions">
                <Button variant="primary" size="md" block loading={loading} type="submit">
                  {loading ? <LoaderCircle className="spin" size={18} /> : <ArrowRight size={18} />}
                  {loading ? "Planning trip..." : "Generate trip basket"}
                </Button>
              </div>
              <div className="te-info">
                <span className="te-info-icon"><Briefcase size={20} /></span>
                <p>
                  Baskets are personalised to your trip context. Adding items places
                  illustrative demo catalogue products into your basket — no real
                  order is submitted.
                </p>
              </div>
            </form>
          </Section>
        </>
      )}

      {plan && (
        <>
          <Section>
            <SectionHeader
              kicker="Trip summary"
              title={`Grocery basket for ${plan.summary.destination}`}
              description={
                `${plan.summary.duration_days} day${
                  plan.summary.duration_days > 1 ? "s" : ""
                } · ${plan.summary.travellers} traveller${
                  plan.summary.travellers > 1 ? "s" : ""
                } · ${plan.summary.meals_per_day} main meals/day${
                  plan.summary.meals_per_day >= 4
                    ? " + evening snacks"
                    : ""
                } · ${plan.summary.total_meals} meal occasions` +
                (budget?.max_budget != null ? ` · Max budget ₹${budget.max_budget}` : "")
              }
              action={
                <Button variant="ghost" size="md" onClick={() => setPlan(null)}>
                  Plan another trip <ArrowRight size={15} />
                </Button>
              }
            />

            <div className="tp-summary-grid">
              <Card raised className="tp-summary-card">
                <span className="tp-summary-label">Duration</span>
                <span className="tp-summary-value">
                  {plan.summary.duration_days} day{plan.summary.duration_days > 1 ? "s" : ""}
                </span>
              </Card>
              <Card raised className="tp-summary-card">
                <span className="tp-summary-label">Travellers</span>
                <span className="tp-summary-value">{plan.summary.travellers}</span>
              </Card>
              <Card raised className="tp-summary-card">
                <span className="tp-summary-label">Meals per day</span>
                <span className="tp-summary-value">{plan.summary.meals_per_day}</span>
              </Card>
              <Card raised className="tp-cost-card">
                <span className="tp-summary-label">Estimated grocery spend</span>
                <span className="tp-summary-value tp-summary-value--big">
                  ₹{plan.estimated_total.toFixed(2)}
                </span>
              </Card>
              {budget?.max_budget != null && (
                <Card raised className="tp-cost-card">
                  <span className="tp-summary-label">Remaining budget</span>
                  <span className="tp-summary-value tp-summary-value--big">
                    ₹{remaining?.toFixed(2) ?? "0.00"}
                  </span>
                </Card>
              )}
            </div>

            {budget?.budget_note && (
              <div className="te-info">
                <span className="te-info-icon"><DollarSign size={20} /></span>
                <p>{budget.budget_note}</p>
              </div>
            )}
          </Section>

          {/* Water info */}
          <Section sm>
            <SectionHeader
              kicker="Drinking water"
              title="Water planning"
              description="Drinking water is calculated per traveller per day and tracked separately from water available at your accommodation or purchased during travel."
            />
            <div className="tp-summary-grid">
              <Card raised className="tp-summary-card">
                <span className="tp-summary-label">Drinking water needed</span>
                <span className="tp-summary-value tp-summary-value--big">
                  {plan.water.drinking_water_l} L
                </span>
              </Card>
              <Card raised className="tp-summary-card">
                <span className="tp-summary-label">Basis</span>
                <span className="tp-summary-value">
                  2.5 L per person per day
                </span>
              </Card>
            </div>
            <p className="te-hint">{plan.water.accommodation_water_note}</p>
          </Section>

          {/* Meal plan by day */}
          <Section sm>
            <SectionHeader
              kicker="Meal plan"
              title="Meals by day"
              description={
                "Suggestions for each day. Where accommodation provides meals or no " +
                "kitchen/refrigeration is available, suggestions adjust automatically."
              }
              action={
                <Button variant="ghost" size="md" onClick={regenerate}>
                  <RefreshCw size={16} /> Regenerate
                </Button>
              }
            />
            <div className="tp-meal-plan">
              {plan.meal_plan.map((day) => {
                const hasRestrictions = day.notes.length > 0
                return (
                  <Card key={`day-${day.day}`} raised className="tp-day-card">
                    <div className="tp-day-header">
                      <div className="tp-day-info">
                        <span className="tp-day-title">Day {day.day}</span>
                        {hasRestrictions && (
                          <span className="tp-day-badge">
                            <Clock3 size={12} />
                            {day.notes.join("; ")}
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="tp-meals-grid">
                      {[
                        { key: "breakfast", label: "Breakfast", icon: <Sun size={14} /> },
                        { key: "lunch", label: "Lunch", icon: <Flame size={14} /> },
                        { key: "dinner", label: "Dinner", icon: <Moon size={14} /> },
                        {
                          key: "evening_snack",
                          label: "Evening Snacks",
                          icon: <Utensils size={14} />,
                          supplementary: true,
                        },
                      ]
                        .filter(
                          (m) =>
                            !m.supplementary ||
                            plan.summary.meals_per_day >= 4,
                        )
                        .map((meal) => {
                          const items = day[meal.key as keyof DayMealPlan] as string[]
                          return (
                            <div key={meal.key} className="tp-meal-cell">
                              <div className="tp-meal-label">
                                {meal.icon}
                                <span>{meal.label}</span>
                              </div>
                              <span className="tp-meal-items">
                                {items.length > 0 ? items.join(", ") : "—"}
                              </span>
                            </div>
                          )
                        })}
                    </div>
                  </Card>
                )
              })}
            </div>
          </Section>

          {/* Grouped shopping list */}
          <Section sm>
            <SectionHeader
              kicker="Grouped shopping list"
              title="What's in your trip basket"
              description={
                "Every item includes a calculated quantity, pack size and price. " +
                "Adjust pack quantities or remove items; totals recompute automatically."
              }
            />
            <div className="tp-items-section">
              {activeItems.length === 0 ? (
                <div className="te-empty">
                  <h2>No items</h2>
                  <p>All items have been removed. Regenerate to restore them.</p>
                </div>
              ) : (
                <>
                  {/* Group by category preserving order */}
                  {(() => {
                    const grouped = new Map<string, TripLineItem[]>()
                    for (const { category, item } of activeItems) {
                      const arr = grouped.get(category) ?? []
                      arr.push(item)
                      grouped.set(category, arr)
                    }
                    return [...grouped.entries()].map(([category, items]) => (
                      <section key={category} className="tp-category-section">
                        <span className="tp-category-label">{category}</span>
                        <div className="te-items-grid">
                          {items.map((item) => {
                            const editing = editingId === item.id
                            const packs = packsFor(item)
                            const lineTotal = lineTotalFor(item)
                            return (
                              <Card
                                key={item.id}
                                raised
                                className="te-item-card tp-editable"
                              >
                                <div className="te-item-image">
                                  <img
                                    src={categoryImageFor(item.category)}
                                    alt={item.name}
                                    loading="lazy"
                                    className="te-item-image-img"
                                    onError={(event) => {
                                      const image = event.currentTarget
                                      if (image.dataset.fb === "1") return
                                      image.dataset.fb = "1"
                                      image.src = tripPlanner
                                    }}
                                  />
                                  <div className="te-item-badges">
                                    {priceBasisBadge(item)}
                                    {isRemoved(item.id) && (
                                      <Badge variant="sample" className="te-item-source">
                                        Removed
                                      </Badge>
                                    )}
                                  </div>
                                </div>
                                <div className="te-item-body">
                                  <span className="te-item-category">{item.category}</span>
                                  <h3>{item.name}</h3>
                                  <span className="te-item-qty">
                                    {editing ? (
                                      <input
                                        type="number"
                                        min={1}
                                        value={packs}
                                        onChange={(e) =>
                                          updatePacks(item.id, Math.max(1, Number(e.target.value) || 1))
                                        }
                                        className="te-field-input"
                                        style={{ width: 70 } as any}
                                      />
                                    ) : (
                                      `${packs} × ${item.pack_size}`
                                    )}
                                    <span className="te-item-reason">
                                      {item.reason}
                                    </span>
                                  </span>
                                  <div className="te-item-line">
                                    <span className="te-item-unit">
                                      ₹{item.unit_price.toFixed(2)} each
                                    </span>
                                    <span className="te-item-line-total">
                                      ₹{lineTotal.toFixed(2)}
                                    </span>
                                    {item.availability && item.availability !== "in_stock" && (
                                      <span className="te-item-availability">
                                        {item.availability}
                                      </span>
                                    )}
                                  </div>
                                  <div className="te-item-actions">
                                    {editing ? (
                                      <>
                                        <Button
                                          variant="ghost"
                                          size="sm"
                                          onClick={() => setEditingId(null)}
                                        >
                                          Cancel
                                        </Button>
                                        <Button
                                          variant="primary"
                                          size="sm"
                                          onClick={() => setEditingId(null)}
                                        >
                                          Save
                                        </Button>
                                      </>
                                    ) : (
                                      <>
                                        <Button
                                          variant="ghost"
                                          size="sm"
                                          onClick={() => setEditingId(item.id)}
                                        >
                                          <Edit size={14} /> Edit
                                        </Button>
                                        {isRemoved(item.id) ? (
                                          <Button
                                            variant="ghost"
                                            size="sm"
                                            onClick={() => toggleRemove(item.id)}
                                          >
                                            Restore
                                          </Button>
                                        ) : (
                                          <Button
                                            variant="ghost"
                                            size="sm"
                                            onClick={() => toggleRemove(item.id)}
                                          >
                                            <Trash2 size={14} /> Remove
                                          </Button>
                                        )}
                                        <Button
                                          variant="primary"
                                          size="sm"
                                          block
                                          onClick={() => addSingleToBasket(item)}
                                        >
                                          Add to basket <ArrowRight size={13} />
                                        </Button>
                                      </>
                                    )}
                                  </div>
                                </div>
                              </Card>
                            )
                          })}
                        </div>
                        <div className="tp-category-total">
                          <span>Category subtotal: </span>
                          <span className="tp-category-total-value">
                            ₹{items.reduce((s, it) => s + lineTotalFor(it), 0).toFixed(2)}
                          </span>
                        </div>
                      </section>
                    ))
                  })()}
                </>
              )}
            </div>
            <div className="te-actions">
              <Button
                variant="primary"
                size="md"
                block
                loading={loading}
                onClick={addAllToBasket}
              >
                <ShoppingBasket size={17} />
                Add all {activeItems.length} items to basket
              </Button>
              {plan.unavailable_items.length > 0 && (
                <div className="te-info" style={{ marginTop: 12 }}>
                  <span className="te-info-icon"><Trash2 size={20} /></span>
                  <p>
                    No suitable catalogue product was found for:{" "}
                    {plan.unavailable_items.join(", ")}. These were not " +
                    "substituted with unrelated items.
                  </p>
                </div>
              )}
            </div>
          </Section>

          {/* Notes */}
          {plan.notes.length > 0 && (
            <Section sm>
              <SectionHeader kicker="Planning notes" title="Notes" />
              <ul className="tp-notes">
                {plan.notes.map((note, i) => (
                  <li key={i}>{note}</li>
                ))}
              </ul>
            </Section>
          )}
        </>
      )}
    </div>
  )
}
