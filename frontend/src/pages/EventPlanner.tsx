// QuickCart AI — Event & Celebration Planner
// Generates a realistic, personalised shopping list for events using actual
// products from the sample catalogue or live retailer catalogues
// (Blinkit, Zepto, Swiggy Instamart via QuickCommerceAPI).
// Prices are illustrative catalogue estimates when live provider data is
// unavailable; no real order is placed.
import { useCallback, useMemo, useState } from "react"
import {
  ArrowRight,
  Calendar,
  Gift,
  Users,
  Clock3,
  Droplets,
  ShoppingBasket,
  LoaderCircle,
  DollarSign,
  Trash2,
  Edit,
  RefreshCw,
  Sun,
  Utensils,
  MapPin,
  Wine,
  Glasses,
  Cake,
  Briefcase,
} from "lucide-react"
import "./TripEventPlanner.css"
import { Section, SectionHeader, Button, Card, CardImage, Badge, DemoBanner } from "../components/ui"
import eventPlanner from "../assets/event-planner.png"
import { categoryImageFor } from "../lib/categoryImages"
import { useBasketStore } from "../store/basketStore"
import { planEvent } from "../lib/api"
import { describeEventPlanError, parseExistingSupplies } from "../lib/eventPlanner"
import type {
  EventPlanRequest,
  EventPlanResponse,
  EventLineItem,
  EventBasketCategory,
  RetailerProduct,
  RequirementRetailerMatch,
} from "../lib/types"

interface EventPlanInputs {
  occasion: string
  numGuests: number
  eventType: string
  durationHours: number
  foodPreferences: string
  dietaryRequirements: string[]
  menuChoices: string[]
  includeSnacks: boolean
  includeBeverages: boolean
  includeDessert: boolean
  includeDinnerware: boolean
  budgetInr?: number
  indoorOutdoor: string
  existingSupplies: string[]
  useLive: boolean
  livePlatforms: string[]
}

const DEFAULT_INPUTS: EventPlanInputs = {
  occasion: "",
  numGuests: 10,
  eventType: "birthday",
  durationHours: 3,
  foodPreferences: "mixed",
  dietaryRequirements: [],
  menuChoices: [],
  includeSnacks: true,
  includeBeverages: true,
  includeDessert: true,
  includeDinnerware: true,
  budgetInr: undefined,
  indoorOutdoor: "indoor",
  existingSupplies: [],
  useLive: false,
  livePlatforms: [],
}

const EVENT_TYPES: Array<{ id: string; label: string; hint: string }> = [
  { id: "birthday", label: "Birthday", hint: "Cake, drinks and celebration essentials" },
  { id: "party", label: "Party / gathering", hint: "Drinks, snacks and disposables for a crowd" },
  { id: "dinner", label: "Dinner party", hint: "Main course, sides, beverages and dinnerware" },
  { id: "barbecue", label: "Barbecue / cookout", hint: "Grill items, buns, condiments and drinks" },
  { id: "picnic", label: "Picnic", hint: "Sandwiches, fruits, water and outdoor essentials" },
  { id: "cocktail", label: "Cocktail party", hint: "Finger foods, mocktails and napkins" },
  { id: "anniversary", label: "Anniversary", hint: "Cake, drinks and romantic essentials" },
  { id: "baby_shower", label: "Baby shower", hint: "Cake, snacks and celebration decor" },
  { id: "house_warming", label: "House warming", hint: "Snacks, drinks and home essentials" },
  { id: "other", label: "Other", hint: "Custom event with tailored quantities" },
]

const FOOD_PREFERENCE_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "mixed", label: "Mixed (vegetarian + non-vegetarian)" },
  { value: "vegetarian", label: "Vegetarian only" },
  { value: "non_vegetarian", label: "Non-vegetarian only" },
  { value: "vegan", label: "Vegan only" },
]

const INDOOR_OUTDOOR_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "indoor", label: "Indoor" },
  { value: "outdoor", label: "Outdoor" },
  { value: "mixed", label: "Indoor & outdoor" },
]

const PLATFORM_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "blinkit", label: "Blinkit" },
  { value: "zepto", label: "Zepto" },
  { value: "instamart", label: "Swiggy Instamart" },
]

function field(
  icon: React.ReactNode,
  label: string,
  input: React.ReactNode,
  hint: string,
  options: { required?: boolean; full?: boolean } = {},
) {
  const isRequired = options.required !== false
  return (
    <div className={`ep-form-field${options.full ? " full" : ""}`}>
      <div className="ep-field-wrapper">
        <span className="ep-label">
          {icon}
          <span className="ep-label-text">{label}</span>
          {isRequired ? (
            <span className="ep-required" aria-hidden="true">*</span>
          ) : (
            <span className="ep-optional">Optional</span>
          )}
        </span>
        {input}
      </div>
      <p className="ep-hint">{hint}</p>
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
  options: { required?: boolean } = {},
) {
  const isRequired = options.required !== false
  return field(
    icon,
    label,
    <input
      type="number"
      min={min}
      max={max}
      value={value}
      required={isRequired}
      onChange={(e) => onChange(Math.max(min, Number(e.target.value) || min))}
      className="ep-field-input"
    />,
    hint,
    options,
  )
}

function selectField(
  icon: React.ReactNode,
  label: string,
  hint: string,
  value: string,
  onChange: (v: string) => void,
  options: Array<{ value: string; label: string }>,
  fieldOptions: { required?: boolean } = {},
) {
  return field(
    icon,
    label,
    <select
      value={value}
      onChange={e => onChange(e.target.value)}
      className="ep-field-select"
    >
      {options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>,
    hint,
    fieldOptions,
  )
}

function checkboxField(
  icon: React.ReactNode,
  label: string,
  hint: string,
  checked: boolean,
  onChange: (v: boolean) => void,
) {
  return (
    <div className="ep-form-field full">
      <label className="ep-field-wrapper ep-checkbox-row">
        <input
          type="checkbox"
          checked={checked}
          onChange={e => onChange(e.target.checked)}
          className="ep-checkbox-input"
        />
        <span className="ep-label">
          {icon}
          <span className="ep-label-text">{label}</span>
        </span>
      </label>
      <p className="ep-hint">{hint}</p>
    </div>
  )
}

function usableProductImageUrl(url: string | undefined): string {
  const trimmed = (url || "").trim()
  if (!trimmed || trimmed.includes("quickcommerce.example.com")) return ""
  if (
    trimmed.startsWith("http://") ||
    trimmed.startsWith("https://") ||
    trimmed.startsWith("data:")
  ) {
    return trimmed
  }
  return ""
}

export default function EventPlanner() {
  const [inputs, setInputs] = useState<EventPlanInputs>({ ...DEFAULT_INPUTS })
  const [plan, setPlan] = useState<EventPlanResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [existingSuppliesText, setExistingSuppliesText] = useState("")
  const [editingId, setEditingId] = useState<string | null>(null)
  const [customPacks, setCustomPacks] = useState<Record<string, number>>({})
  const [removedIds, setRemovedIds] = useState<Set<string>>(new Set())
  const [selectedRetailer, setSelectedRetailer] = useState<string | null>(null)
  const addItem = useBasketStore((state) => state.addItem)

  const setField = (key: keyof EventPlanInputs, value: any) =>
    setInputs((prev) => ({ ...prev, [key]: value }))

  const handleSubmit = async (event?: React.FormEvent) => {
    event?.preventDefault()
    if (!inputs.occasion.trim()) {
      setError("Please enter the occasion.")
      return
    }
    setLoading(true)
    setError(null)
    setEditingId(null)
    setCustomPacks({})
    setRemovedIds(new Set())
    setSelectedRetailer(null)
    try {
      const existingSupplies = parseExistingSupplies(existingSuppliesText)
      const selectedCategories = [
        inputs.includeSnacks ? "snacks" : null,
        inputs.includeBeverages ? "beverages" : null,
        inputs.includeDessert ? "dessert" : null,
        inputs.includeDinnerware ? "dinnerware" : null,
      ].filter((value): value is string => value !== null)
      const request: EventPlanRequest = {
        occasion: inputs.occasion.trim(),
        num_guests: inputs.numGuests,
        event_type: inputs.eventType,
        duration_hours: inputs.durationHours,
        food_preferences: inputs.foodPreferences,
        dietary_requirements: inputs.dietaryRequirements,
        menu_choices: inputs.menuChoices,
        selected_categories: selectedCategories,
        include_snacks: inputs.includeSnacks,
        include_beverages: inputs.includeBeverages,
        include_dessert: inputs.includeDessert,
        include_dinnerware: inputs.includeDinnerware,
        budget_inr: inputs.budgetInr && inputs.budgetInr > 0 ? inputs.budgetInr : undefined,
        indoor_outdoor: inputs.indoorOutdoor,
        existing_supplies: existingSupplies,
        use_live: inputs.useLive,
        live_platforms: inputs.livePlatforms,
      }
      const response = await planEvent(request)
      setPlan(response)
    } catch (err) {
      setError(describeEventPlanError(err))
    } finally {
      setLoading(false)
    }
  }

  const regenerate = useCallback(() => {
    void handleSubmit()
  }, [handleSubmit])

  const packsFor = (item: EventLineItem): number =>
    customPacks[item.id] ?? item.packs_needed

  const lineTotalFor = (item: EventLineItem): number =>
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

  const addSingleToBasket = (item: EventLineItem) => {
    addItem({
      id: `event-${item.id}`,
      name: item.name,
      brand: item.brand,
      price: item.unit_price,
      availability: item.availability,
      packSize: item.pack_size,
      category: item.category,
      imageUrl: item.image_url,
      tags: item.tags,
      platform: item.platform,
      source: item.source as "live" | "sample",
      quantity: packsFor(item),
      deeplink: item.deeplink,
    })
  }

  const addRetailerProductToBasket = (
    match: RequirementRetailerMatch,
    product: RetailerProduct,
  ) => {
    addItem({
      id: `event-live-${product.platform}-${product.name}`,
      name: product.name,
      brand: product.brand,
      price: product.price,
      availability: product.availability,
      packSize: product.pack_size,
      category: match.requirement_name || match.requirement_key,
      imageUrl: product.image_url,
      tags: [],
      platform: product.platform,
      source: product.source === "live" ? "live" : "sample",
      quantity: 1,
      deeplink: product.deeplink,
    })
  }

  const addAllToBasket = () => {
    if (!plan) return
    for (const cat of plan.basket) {
      for (const item of cat.items) {
        if (isRemoved(item.id)) continue
        addItem({
          id: `event-${item.id}`,
          name: item.name,
          brand: item.brand,
          price: item.unit_price,
          availability: item.availability,
          packSize: item.pack_size,
          category: item.category,
          imageUrl: item.image_url,
          tags: item.tags,
          platform: item.platform,
          source: item.source as "live" | "sample",
          quantity: packsFor(item),
          deeplink: item.deeplink,
        })
      }
    }
  }

  const activeItems = useMemo(() => {
    const items: Array<{ category: string; item: EventLineItem }> = []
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

  const liveProviders = useMemo(() => {
    if (!plan || !plan.retailer_comparison) return []
    const platforms = new Set<string>()
    for (const match of plan.retailer_comparison) {
      for (const p of match.products_by_retailer) {
        platforms.add(p.platform)
      }
    }
    return [...platforms]
  }, [plan])

  const demoNotice = (
    <DemoBanner
      label={plan && !plan.demo_mode ? "LIVE PRICES" : "DEMO MODE"}
      subtitle="Event & celebration planner"
      message={
        plan?.live_search_message
          ? plan.live_search_message
          : plan && !plan.demo_mode
            ? "Product prices and availability are fetched live from connected retailer catalogues. No real order is placed."
            : "Prices are illustrative catalogue estimates — not live retailer prices, and no real order is placed. Enable live search to see actual Blinkit, Zepto or Instamart prices (requires QUICKCOMMERCE_API_KEY on the backend)."
      }
      icon={<Gift size={18} />}
    />
  )

  const priceBasisBadge = (item: EventLineItem) => (
    <Badge
      variant={item.price_basis === "live_estimate" ? "live" : "sample"}
      className="ep-item-source"
    >
      {item.price_basis === "live_estimate" ? "Live estimate" : "Illustrative"}
    </Badge>
  )

  const formatQty = (qty: number, unit: string): string => {
    const g = Math.round(qty)
    return g === 1 ? `${g} ${unit}` : `${g} ${unit}`
  }

  if (loading) {
    return (
      <div className="ep-page">
        {demoNotice}
        <Section sm className="ep-loading-section">
          <div className="ep-loading-panel" role="status" aria-label="Planning event basket">
            <LoaderCircle className="spin" size={30} />
            <h2>Planning your event basket</h2>
            <p>
              We're calculating quantities and matching products for{" "}
              {inputs.occasion || "your event"}.
            </p>
          </div>
        </Section>
      </div>
    )
  }

  return (
    <div className="ep-page">
      {demoNotice}

      {!plan && (
        <>
          <Section>
            <div className="ep-hero">
              <div className="ep-hero-content">
                <span className="ep-hero-kicker">Event & Celebration Planner</span>
                <h1>Plan smarter. Celebrate better.</h1>
                <p>
                  Generate a personalised shopping list for your event. Tell us the
                  occasion, guest count, duration and preferences, and we'll build an
                  intelligent basket with real product quantities and prices.
                </p>
                <Button variant="secondary" size="md" onClick={() => setError(null)}>
                  Start over <ArrowRight size={15} />
                </Button>
              </div>
              <div className="ep-hero-visual">
                <CardImage
                  src={eventPlanner}
                  alt="Event celebration"
                  height={420}
                  className="ep-hero-image"
                />
              </div>
            </div>
          </Section>

          <Section sm className="ep-form-section">
            <SectionHeader
              kicker="Plan your event"
              title="Event details"
              description={
                "Enter the occasion, how many guests are coming, how long the event " +
                "lasts and your food preferences. We'll calculate realistic quantities " +
                "and match them to actual products."
              }
            />
            <form className="event-form" onSubmit={handleSubmit}>
              <div className="ep-form-grid">
                {field(
                  <Gift size={16} />,
                  "Occasion",
                  <input
                    value={inputs.occasion}
                    onChange={e => setField("occasion", e.target.value)}
                    placeholder="e.g. Suhas's 20th Birthday"
                    required
                    className="ep-field-input"
                  />,
                  "What are you celebrating?"
                )}
                {numberField(
                  <Users size={16} />,
                  "Number of guests",
                  "How many people will attend?",
                  inputs.numGuests,
                  v => setField("numGuests", v),
                  1,
                  500,
                )}
                {selectField(
                  <Calendar size={16} />,
                  "Event type",
                  "Different events need different quantities and items.",
                  inputs.eventType,
                  v => setField("eventType", v),
                  EVENT_TYPES.map(o => ({ value: o.id, label: o.label })),
                )}
                {numberField(
                  <Clock3 size={16} />,
                  "Duration (hours)",
                  "How long will the event run? Affects drink and ice quantities.",
                  inputs.durationHours,
                  v => setField("durationHours", v),
                  1,
                  24,
                )}
                {selectField(
                  <Utensils size={16} />,
                  "Food preferences",
                  "Affects which food categories are included.",
                  inputs.foodPreferences,
                  v => setField("foodPreferences", v),
                  FOOD_PREFERENCE_OPTIONS,
                )}
                {selectField(
                  <MapPin size={16} />,
                  "Setting",
                  "Outdoor events include ice and additional disposables.",
                  inputs.indoorOutdoor,
                  v => setField("indoorOutdoor", v),
                  INDOOR_OUTDOOR_OPTIONS,
                )}
                {field(
                  <DollarSign size={16} />,
                  "Budget (max)",
                  <input
                    type="number"
                    min={0}
                    step="100"
                    value={inputs.budgetInr ?? ""}
                    onChange={e => {
                      const raw = e.target.value
                      const parsed = Number(raw)
                      setField(
                        "budgetInr",
                        raw.trim() === "" || !Number.isFinite(parsed) || parsed <= 0
                          ? undefined
                          : parsed,
                      )
                    }}
                    placeholder="No limit"
                    className="ep-field-input"
                  />,
                  "Optional maximum spend in ₹. Used only as a ceiling, never as a spending target.",
                  { required: false },
                )}
                <div className="ep-form-field full ep-categories-heading">
                  <span className="ep-label">
                    <ShoppingBasket size={16} />
                    <span className="ep-label-text">Shopping categories</span>
                  </span>
                  <p className="ep-hint">
                    Choose which categories to include. Deselect any category you do not need.
                  </p>
                </div>
                {checkboxField(
                  <Sun size={16} />,
                  "Snacks & finger foods",
                  "Chips, biscuits, namkeen and other finger foods for guests.",
                  inputs.includeSnacks,
                  v => setField("includeSnacks", v),
                )}
                {checkboxField(
                  <Droplets size={16} />,
                  "Beverages",
                  "Soft drinks, water and juice calculated per guest per hour.",
                  inputs.includeBeverages,
                  v => setField("includeBeverages", v),
                )}
                {checkboxField(
                  <Cake size={16} />,
                  "Cake / dessert",
                  "Cake or dessert for the celebration.",
                  inputs.includeDessert,
                  v => setField("includeDessert", v),
                )}
                {checkboxField(
                  <Wine size={16} />,
                  "Dinnerware (plates, cups, napkins, cutlery)",
                  "Disposable plates, cups, napkins and cutlery for all guests.",
                  inputs.includeDinnerware,
                  v => setField("includeDinnerware", v),
                )}
                {checkboxField(
                  <Glasses size={16} />,
                  "Use live retailer prices",
                  "Search Blinkit, Zepto and Swiggy Instamart for actual prices. Requires QUICKCOMMERCE_API_KEY to be configured on the backend; falls back to clearly marked DEMO results if live search is unavailable.",
                  inputs.useLive,
                  checked => {
                    setField("useLive", checked)
                    if (checked && inputs.livePlatforms.length === 0) {
                      setField("livePlatforms", PLATFORM_OPTIONS.map(p => p.value))
                    }
                  },
                )}
                {inputs.useLive && (
                  <div className="ep-form-field full">
                    <div className="ep-field-wrapper">
                      <span className="ep-label">
                        <span className="ep-label-text">Retailer platforms</span>
                      </span>
                      <div className="ep-platform-select">
                        {PLATFORM_OPTIONS.map((p) => {
                          const checked = inputs.livePlatforms.includes(p.value)
                          return (
                            <label
                              key={p.value}
                              className={`ep-platform-chip${checked ? " ep-platform-chip--checked" : ""}`}
                            >
                              <input
                                type="checkbox"
                                checked={checked}
                                onChange={e => {
                                  const next = e.target.checked
                                    ? [...inputs.livePlatforms, p.value]
                                    : inputs.livePlatforms.filter(x => x !== p.value)
                                  setField("livePlatforms", next)
                                }}
                                className="ep-platform-checkbox"
                              />
                              <span>{p.label}</span>
                            </label>
                          )
                        })}
                      </div>
                    </div>
                    <p className="ep-hint">
                      Select the retailers to compare. If none are selected, all supported platforms are searched.
                    </p>
                  </div>
                )}
                {field(
                  <Briefcase size={16} />,
                  "Existing supplies",
                  <input
                    value={existingSuppliesText}
                    onChange={e => {
                      setExistingSuppliesText(e.target.value)
                      setField("existingSupplies", parseExistingSupplies(e.target.value))
                    }}
                    placeholder="e.g. plates, cups, napkins"
                    className="ep-field-input"
                  />,
                  "Items you already have will be excluded from the shopping list. Separate multiple items with commas.",
                  { required: false, full: true },
                )}
                {error && (
                  <div className="ep-error" role="alert">
                    <span className="ep-error-icon">!</span> {error}
                  </div>
                )}
                <div className="ep-actions">
                  <Button
                    variant="primary"
                    size="md"
                    block
                    loading={loading}
                    type="submit"
                  >
                    {loading && <LoaderCircle className="spin" size={18} />}
                    {loading ? "Planning event..." : "Generate event basket"}
                  </Button>
                </div>
                <div className="ep-info">
                  <span className="ep-info-icon"><Briefcase size={20} /></span>
                  <p>
                    Baskets are personalised to your event context. Adding items places
                    products into your basket — no real order is submitted.
                  </p>
                </div>
              </div>
            </form>
          </Section>
        </>
      )}

      {plan && (
        <>
          <Section>
            <SectionHeader
              kicker="Event summary"
              title={`Shopping basket for ${plan.occasion}`}
              description={
                `${plan.num_guests} guest(s) · ${plan.event_type} · ${plan.duration_hours} hour(s)` +
                (plan.budget.max_budget != null ? ` · Max budget ₹${plan.budget.max_budget}` : "")
              }
              action={
                <Button variant="ghost" size="md" onClick={() => setPlan(null)}>
                  Plan another event <ArrowRight size={15} />
                </Button>
              }
            />

            <div className="ep-summary-grid">
              <Card raised className="ep-summary-card">
                <span className="ep-summary-label">Guests</span>
                <span className="ep-summary-value">{plan.num_guests}</span>
              </Card>
              <Card raised className="ep-summary-card">
                <span className="ep-summary-label">Duration</span>
                <span className="ep-summary-value">{plan.duration_hours} hrs</span>
              </Card>
              <Card raised className="ep-summary-card">
                <span className="ep-summary-label">Event type</span>
                <span className="ep-summary-value">{plan.event_type}</span>
              </Card>
              <Card raised className="ep-cost-card">
                <span className="ep-summary-label">Estimated total</span>
                <span className="ep-summary-value ep-summary-value--big">
                  ₹{plan.estimated_total.toFixed(2)}
                </span>
              </Card>
              {budget?.max_budget != null && (
                <Card raised className="ep-cost-card">
                  <span className="ep-summary-label">Remaining budget</span>
                  <span className="ep-summary-value ep-summary-value--big">
                    ₹{remaining?.toFixed(2) ?? "0.00"}
                  </span>
                </Card>
              )}
            </div>

            {budget?.budget_note && (
              <div className="ep-info">
                <span className="ep-info-icon"><DollarSign size={20} /></span>
                <p>{budget.budget_note}</p>
              </div>
            )}
            {plan.live_search_attempted && plan.live_search_message && (
              <div className="ep-info ep-live-status" role="status">
                <span className="ep-info-icon"><Glasses size={20} /></span>
                <p>{plan.live_search_message}</p>
              </div>
            )}
          </Section>

          {/* Retailer comparison */}
          {plan.retailer_comparison && plan.retailer_comparison.length > 0 && (
            <Section sm>
              <SectionHeader
                kicker="Retailer comparison"
                title="Compare prices across retailers"
                description={
                  "Same products compared across Blinkit, Zepto and Swiggy Instamart. " +
                  "Only comparable pack sizes are shown side by side."
                }
                action={
                  <Button variant="ghost" size="md" onClick={regenerate}>
                    <RefreshCw size={16} /> Refresh prices
                  </Button>
                }
              />
              <div className="ep-comparison-grid">
                {plan.retailer_comparison.map((match) => (
                  <section key={match.requirement_key} className="ep-comparison-card">
                    <div className="ep-comparison-header">
                      <span className="ep-comparison-req">{match.requirement_name}</span>
                      <span className="ep-comparison-qty">
                        {match.required_quantity} {match.required_unit}
                      </span>
                    </div>
                    {match.products_by_retailer.length === 0 && (
                      <div className="ep-comparison-empty">
                        No live products found for this item.
                      </div>
                    )}
                    {match.products_by_retailer.map((p) => (
                      <div
                        key={`${p.platform}-${p.name}`}
                        className={`ep-comparison-row${p.platform === selectedRetailer ? " ep-selected" : ""}`}
                        onClick={() => setSelectedRetailer(p.platform === selectedRetailer ? null : p.platform)}
                      >
                        <div className="ep-comparison-retailer">
                          <span className="ep-retailer-name">{p.retailer}</span>
                          <span className="ep-retailer-price">₹{p.price.toFixed(2)}</span>
                        </div>
                        <div className="ep-comparison-pack">
                          <span>{p.pack_size}</span>
                          <Badge variant={p.source === "live" ? "live" : "sample"}>
                            {p.source === "live" ? "Live" : "Sample"}
                          </Badge>
                        </div>
                        <div className="ep-comparison-availability">
                          <span>{p.availability}</span>
                        </div>
                        <div className="ep-comparison-action">
                          <Button variant="ghost" size="sm" onClick={(e) => {
                            e.stopPropagation()
                            addRetailerProductToBasket(match, p)
                          }}>
                            Add
                          </Button>
                        </div>
                      </div>
                    ))}
                    {match.best_price_retailer && match.best_price != null && (
                      <div className="ep-comparison-best">
                        Best price: {match.best_price_retailer} — ₹{match.best_price.toFixed(2)}
                      </div>
                    )}
                  </section>
                ))}
              </div>
              {liveProviders.length > 0 && (
                <div className="ep-info">
                  <span className="ep-info-icon"><Glasses size={20} /></span>
                  <p>
                    Live products compared from: {liveProviders.join(", ")}.{" "}
                    {plan.demo_mode
                      ? "Items without live retailer data use clearly marked illustrative sample estimates."
                      : ""}
                  </p>
                </div>
              )}
            </Section>
          )}

          {/* Grouped shopping list */}
          <Section sm>
            <SectionHeader
              kicker="Grouped shopping list"
              title="What's in your event basket"
              description={
                "Every item includes a calculated quantity, pack size and price. " +
                "Adjust pack quantities, replace products or remove items; totals recompute automatically."
              }
            />
            <div className="ep-items-section">
              {activeItems.length === 0 ? (
                <div className="te-empty">
                  <h2>No items</h2>
                  <p>All items have been removed. Regenerate to restore them.</p>
                </div>
              ) : (
                <>
                  {(() => {
                    const grouped = new Map<string, EventLineItem[]>()
                    for (const { category, item } of activeItems) {
                      const arr = grouped.get(category) ?? []
                      arr.push(item)
                      grouped.set(category, arr)
                    }
                    return [...grouped.entries()].map(([category, items]) => (
                      <section key={category} className="ep-category-section">
                        <span className="ep-category-label">{category}</span>
                        <div className="te-items-grid">
                          {items.map((item) => {
                            const editing = editingId === item.id
                            const packs = packsFor(item)
                            const lineTotal = lineTotalFor(item)
                            const imageSrc = usableProductImageUrl(item.image_url)
                            return (
                              <Card
                                key={item.id}
                                raised
                                className="te-item-card ep-editable"
                              >
                                <div className="te-item-image">
                                  {imageSrc ? (
                                    <img
                                      src={imageSrc}
                                      alt={item.name}
                                      loading="lazy"
                                      className="te-item-image-img"
                                      onError={(event) => {
                                        const image = event.currentTarget
                                        if (image.dataset.fb === "1") return
                                        image.dataset.fb = "1"
                                        image.src = categoryImageFor(item.category)
                                      }}
                                    />
                                  ) : (
                                    <CardImage
                                      src={categoryImageFor(item.category)}
                                      alt={item.name}
                                      height={120}
                                      className="te-item-image-img"
                                    />
                                  )}
                                  <div className="te-item-badges">
                                    {priceBasisBadge(item)}
                                    <Badge
                                      variant={item.source === "live" ? "live" : "sample"}
                                      className="ep-item-retailer"
                                    >
                                      {item.retailer || item.platform}
                                    </Badge>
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
                                  <span className="te-item-brand">{item.brand}</span>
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
                        <div className="ep-category-total">
                          <span>Category subtotal: </span>
                          <span className="ep-category-total-value">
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
                    {plan.unavailable_items.join(", ")}. These were not substituted
                    with unrelated items.
                  </p>
                </div>
              )}
            </div>
          </Section>

          {/* Notes */}
          {plan.notes.length > 0 && (
            <Section sm>
              <SectionHeader kicker="Planning notes" title="Notes" />
              <ul className="ep-notes">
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
