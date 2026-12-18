import { useState } from "react"
import { ArrowRight, ClipboardList, Leaf, Search, ShoppingBasket, Sparkles, WandSparkles, Clock3, Users } from "lucide-react"
import { Link, useNavigate } from "react-router-dom"
import "./Home.css"
import heroGrocery from "../assets/hero-grocery.png"
import groceryCollection from "../assets/grocery-collection.png"
import shoppingLifestyle from "../assets/shopping-lifestyle..png"
import fruits from "../assets/categories/fruits.jpeg"
import vegetables from "../assets/categories/vegetables.jpeg"
import dairy from "../assets/categories/dairy.jpeg"
import grains from "../assets/categories/grains.jpeg"
import snacks from "../assets/categories/snacks.jpeg"
import beverages from "../assets/categories/beverages.jpeg"
import household from "../assets/categories/household.jpeg"
import logo from "../assets/logo.png"
import { planRecipe, searchProductsBackend } from "../lib/api"
import type { ApiProduct, RecipePlanResponse } from "../lib/api"
import type { Product } from "../lib/types"
import { useBasketStore } from "../store/basketStore"
import { DEMO_PRODUCTS } from "../data/demoProducts"

const categories = [
  { name: "Fruits", image: fruits, subtitle: "Fresh & seasonal" },
  { name: "Vegetables", image: vegetables, subtitle: "Farm fresh" },
  { name: "Dairy", image: dairy, subtitle: "Milk, cheese & more" },
  { name: "Grains", image: grains, subtitle: "Everyday staples" },
  { name: "Snacks", image: snacks, subtitle: "Tasty bites" },
  { name: "Beverages", image: beverages, subtitle: "Refresh & recharge" },
  { name: "Household", image: household, subtitle: "Daily essentials" },
]

const recipeSuggestions = ["Paneer butter masala", "Vegetable pulao", "Masala dosa"]

const recipeImages: Record<string, string> = {
  "chicken biryani": "https://commons.wikimedia.org/wiki/Special:FilePath/Chicken_Biryani.jpg?width=1000",
  "paneer butter masala": "https://commons.wikimedia.org/wiki/Special:FilePath/Paneer_Butter_Masala.jpg?width=1000",
  "vegetable pulao": "https://commons.wikimedia.org/wiki/Special:FilePath/Vegetable_Pulao.jpg?width=1000",
  "masala dosa": "https://commons.wikimedia.org/wiki/Special:FilePath/Masala_Dosa.jpg?width=1000",
}

export default function Home() {
  const navigate = useNavigate()
  const addItem = useBasketStore((state) => state.addItem)
  const [quickQuery, setQuickQuery] = useState("")
  const [quickProducts, setQuickProducts] = useState<ApiProduct[]>([])
  const [quickLoading, setQuickLoading] = useState(false)
  const [quickError, setQuickError] = useState<string | null>(null)
  const [quickLive, setQuickLive] = useState(false)
  const [recipeText, setRecipeText] = useState("")
  const [servings, setServings] = useState(4)
  const [recipeLoading, setRecipeLoading] = useState(false)
  const [recipeError, setRecipeError] = useState<string | null>(null)
  const [recipePlan, setRecipePlan] = useState<RecipePlanResponse | null>(null)
  const [selectedIngredients, setSelectedIngredients] = useState<string[]>([])
  const recipeImage = recipePlan
    ? recipeImages[recipePlan.recipe.name.toLowerCase()] || groceryCollection
    : groceryCollection

  const runQuickSearch = async (event: React.FormEvent) => {
    event.preventDefault()
    const query = quickQuery.trim()
    if (!query) {
      setQuickError("Enter a product or ingredient.")
      return
    }
    setQuickLoading(true)
    setQuickError(null)
    try {
      const results = await searchProductsBackend(query)
      setQuickProducts(results.products.slice(0, 3))
      setQuickLive(results.live)
      setQuickError(results.errorKind ? (results.error || "Unable to complete the search.") : null)
    } finally {
      setQuickLoading(false)
    }
  }

  const runRecipePlan = async (event: React.FormEvent) => {
    event.preventDefault()
    const query = recipeText.trim()
    if (!query) {
      setRecipeError("Enter a dish to build your shopping list.")
      return
    }
    setRecipeLoading(true)
    setRecipeError(null)
    setRecipePlan(null)
    try {
      const result = await planRecipe(query, servings)
      if (!result.parsed_successfully) throw new Error(result.error || "This recipe could not be planned.")
      setRecipePlan(result)
      setSelectedIngredients(result.ingredients.map((ingredient) => ingredient.name))
    } catch (error) {
      setRecipeError(error instanceof Error ? error.message : "Recipe planning is unavailable.")
    } finally {
      setRecipeLoading(false)
    }
  }

  return (
    <div className="home-page">
      <aside className="demo-banner" role="status">
        <strong>DEMO MODE — Instamart MCP Integration in Progress</strong>
        <p>QuickCart AI is currently running in DEMO MODE.</p>
        <p>We are working on integrating Instamart MCP to enable live product search, real-time availability, delivery address integration and actual shopping workflows.</p>
        <p>Until the Instamart MCP integration is completed and verified, this application uses demo product data and simulated checkout functionality.</p>
        <p>No real orders or payments are being placed.</p>
        <p>Thank you for exploring QuickCart AI!</p>
      </aside>
      <section className="premium-hero">
        <div className="hero-copy">
          <span className="ai-badge"><Sparkles size={15} /> AI-powered grocery shopping</span>
          <h1>Your groceries.<br /><span>Smarter shopping.</span></h1>
          <p>Discover fresh groceries, turn recipes into shopping lists, and build a basket that fits the way you shop.</p>
          <div className="hero-actions">
            <Link className="primary-button" to="/products">Start Shopping <ArrowRight size={18} /></Link>
            <a className="secondary-button" href="#recipe-planner"><WandSparkles size={18} /> Build with a Recipe</a>
          </div>
          <div className="hero-trust">
            <span><Search size={16} /> Smart discovery</span>
            <span><ClipboardList size={16} /> Recipe lists</span>
            <span><ShoppingBasket size={16} /> One basket</span>
          </div>
        </div>
        <div className="hero-art">
          <div className="hero-art-shape" />
          <div className="hero-image-wrap">
            <img src={heroGrocery} alt="Premium grocery basket with fresh fruit" />
          </div>
          <div className="hero-float-card">
            <span><Leaf size={17} /></span>
            <div><strong>Fresh choice</strong><small>Everything in one place</small></div>
          </div>
        </div>
      </section>

      <section className="category-showcase" id="categories">
        <div className="section-heading">
          <div>
            <span className="section-kicker">Explore categories</span>
            <h2>What are you shopping for?</h2>
          </div>
          <Link to="/products">View all products <ArrowRight size={17} /></Link>
        </div>
        <div className="premium-category-grid">
          {categories.map((category) => (
            <Link
              key={category.name}
              className="premium-category-card"
              to={`/products?category=${encodeURIComponent(category.name)}`}
              aria-label={`${category.name}: ${category.subtitle}`}
            >
              <img src={category.image} alt={`${category.name} - ${category.subtitle}`} loading="lazy" />
              <div className="category-overlay">
                <div><strong>{category.name}</strong><span>{category.subtitle}</span></div>
                <ArrowRight size={17} />
              </div>
            </Link>
          ))}
        </div>
      </section>

      <section className="recipe-planner" id="recipe-planner">
        <div className="recipe-planner-copy">
          <span className="section-kicker light">AI Recipe Planner</span>
          <h2>What's cooking today?</h2>
          <p>Tell QuickCart what you want to cook. We'll turn the recipe into a shopping list.</p>
          <form className="recipe-form" onSubmit={runRecipePlan}>
            <label htmlFor="recipe-dish">Dish or recipe</label>
            <input
              id="recipe-dish"
              value={recipeText}
              onChange={(event) => setRecipeText(event.target.value)}
              placeholder="Try Paneer butter masala"
            />
            <div className="recipe-form-row">
              <label>
                <span>Servings</span>
                <input
                  type="number"
                  min="1"
                  max="20"
                  value={servings}
                  onChange={(event) => setServings(Math.max(1, Number(event.target.value) || 1))}
                />
              </label>
              <button type="submit" disabled={recipeLoading}>
                {recipeLoading ? "Planning..." : "Generate shopping list"} <ArrowRight size={17} />
              </button>
            </div>
          </form>
          <div className="recipe-suggestions">
            <span>Popular:</span>
            {recipeSuggestions.map((suggestion) => (
              <button type="button" key={suggestion} onClick={() => setRecipeText(suggestion)}>{suggestion}</button>
            ))}
          </div>
          {recipeError && <p className="recipe-error" role="alert">{recipeError}</p>}
          {recipePlan && (
            <div className="recipe-result">
              <div className="recipe-result-heading">
                <div><strong>{recipePlan.recipe.name}</strong><span><Users size={14} /> {recipePlan.servings} servings · <Clock3 size={14} /> {recipePlan.cooking_time} min</span></div>
              </div>
              <div className="ingredient-chips">
                {recipePlan.ingredients.map((ingredient, index) => {
                  const checked = selectedIngredients.includes(ingredient.name)
                  const matches = recipePlan.matched_products?.[ingredient.name] || []
                  return (
                    <label className="ingredient-check" key={`${ingredient.name}-${ingredient.unit}-${index}`}>
                      <input
                        type="checkbox"
                        checked={checked}
                        onChange={(event) =>
                          setSelectedIngredients((current) =>
                            event.target.checked
                              ? [...current, ingredient.name]
                              : current.filter((name) => name !== ingredient.name),
                          )
                        }
                      />
                      <span>
                        <strong>{ingredient.name}</strong> · {ingredient.quantity} {ingredient.unit}
                        {matches.length > 0 ? ` · ${matches[0].name}` : " · Unmatched"}
                      </span>
                    </label>
                  )
                })}
              </div>
              <button
                type="button"
                className="recipe-add-selected"
                onClick={() => {
                  selectedIngredients.forEach((name) => {
                    const matches = recipePlan.matched_products?.[name] || []
                    const match = matches[0]
                    if (!match) return
                    const demoProduct = DEMO_PRODUCTS.find((product) =>
                      product.name.toLowerCase().includes(match.name.toLowerCase()) ||
                      match.name.toLowerCase().includes(product.name.toLowerCase()),
                    )
                    if (demoProduct) addItem(demoProduct)
                  })
                }}
              >
                Add selected matched products
              </button>
              <Link to="/shopping-list">Open shopping list <ArrowRight size={16} /></Link>
            </div>
          )}
        </div>
        <div className="recipe-planner-visual">
          <img
            src={recipeImage}
            alt={recipePlan ? `Prepared ${recipePlan.recipe.name}` : "Fresh ingredients gathered for recipe planning"}
            loading="lazy"
          />
        </div>
      </section>

      <section className="quick-search-section">
        <div className="section-heading">
          <div><span className="section-kicker">Quick discovery</span><h2>Find groceries instantly</h2></div>
          {quickProducts.length > 0 && <span className={`source-badge ${quickLive ? "live" : "demo"}`}>{quickLive ? "Live results" : "Sample catalogue"}</span>}
        </div>
        <form className="premium-search-form" onSubmit={runQuickSearch}>
          <Search size={19} />
          <input value={quickQuery} onChange={(event) => setQuickQuery(event.target.value)} placeholder="Search milk, rice, vegetables..." aria-label="Quick search" />
          <button type="submit" disabled={quickLoading}>{quickLoading ? "Searching..." : "Search"}</button>
        </form>
        {quickError && <p className="quick-search-error" role="alert">{quickError}</p>}
        {quickProducts.length > 0 && (
          <div className="quick-product-grid">
            {quickProducts.map((product) => (
              <article className="quick-product" key={product.id}>
                <div><span>{product.brand || "Provider"}</span><h3>{product.name}</h3><p>{product.packSize || "Pack size unavailable"} · ₹{product.price.toFixed(2)}</p></div>
                <button type="button" onClick={() => addItem(product as Product)} disabled={product.availability === "out_of_stock"}><ShoppingBasket size={16} /> Add</button>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="smart-shopping">
        <div className="section-heading centered">
          <div><span className="section-kicker">Built for easier shopping</span><h2>Smarter from search to basket</h2></div>
        </div>
        <div className="smart-feature-grid">
          <article><span>01</span><Search size={24} /><h3>Smart product search</h3><p>Search the live or configured provider catalogue and local demo fallback.</p></article>
          <article><span>02</span><WandSparkles size={24} /><h3>Recipe planning</h3><p>Convert supported local recipes into scaled ingredient lists.</p></article>
          <article><span>03</span><ShoppingBasket size={24} /><h3>Persistent basket</h3><p>Add products, adjust quantities and keep the basket across refreshes.</p></article>
        </div>
      </section>

      <section className="lifestyle-banner">
        <img src={shoppingLifestyle} alt="Fresh groceries prepared for a convenient shopping trip" loading="lazy" />
        <div><span className="section-kicker light">Shop with confidence</span><h2>Fresh choices. One organised basket.</h2><p>Your shopping stays saved on this device, ready when you are.</p><Link className="secondary-button light-button" to="/basket">View Basket <ArrowRight size={18} /></Link></div>
      </section>

      <footer className="premium-footer">
        <div className="footer-brand"><img src={logo} alt="QuickCart AI" /> <div><strong>QuickCart <span>AI</span></strong><p>AI-powered grocery discovery and shopping preparation.</p></div></div>
        <nav aria-label="Footer navigation"><Link to="/">Home</Link><Link to="/products">Products</Link><Link to="/shopping-list">Shopping List</Link><Link to="/basket">Basket</Link><Link to="/about">About</Link></nav>
        <p className="footer-meta">Frontend portfolio project · React · TypeScript · Zustand</p>
      </footer>
    </div>
  )
}
