import { useEffect, useState } from "react"
import { useSearchParams } from "react-router-dom"
import { AlertCircle, LoaderCircle, PackageSearch, Plus } from "lucide-react"
import "./ProductGridPreview.css"
import { semanticProductSearch } from "../lib/api"
import type { ApiProduct, SearchResults } from "../lib/api"
import type { Product } from "../lib/types"
import { useBasketStore } from "../store/basketStore"
import { DEMO_PRODUCTS } from "../data/demoProducts"

const categories = [
  "Everything",
  "Fruits",
  "Vegetables",
  "Dairy & Eggs",
  "Rice & Grains",
  "Dals & Pulses",
  "Oils & Spices",
  "Snacks & Biscuits",
  "Beverages",
  "Bakery",
  "Household & Cleaning",
  "Personal Care",
]

const IMAGE_FALLBACK =
  "data:image/svg+xml;charset=UTF-8," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
      <rect width="800" height="600" fill="#f2f8f3"/>
      <circle cx="400" cy="270" r="82" fill="#dcebdd"/>
      <path d="M400 188c-52 24-78 70-78 126 0 58 35 98 78 98s78-40 78-98c0-56-26-102-78-126z" fill="#15803d"/>
      <text x="400" y="455" text-anchor="middle" fill="#647067" font-family="Arial" font-size="28">Product image unavailable</text>
    </svg>`,
  )


export default function ProductGridPreview() {
  const [searchParams] = useSearchParams()
  const initialQuery = searchParams.get("query") || ""
  const initialCategory = searchParams.get("category") || "All"
  const [query, setQuery] = useState(initialQuery)
  const [category, setCategory] = useState(initialCategory === "All" ? "Everything" : initialCategory)
  const [products, setProducts] = useState<ApiProduct[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [errorKind, setErrorKind] = useState<SearchResults["errorKind"]>()
  const [live, setLive] = useState(false)
  const [aiMatched, setAiMatched] = useState(false)
  const [searched, setSearched] = useState(false)
  const addItem = useBasketStore((state) => state.addItem)

  const fetchProducts = async (searchQuery: string) => {
    const trimmed = searchQuery.trim()
    if (!trimmed) {
      setError("Enter a product or ingredient to search.")
      setProducts([])
      return
    }
    setLoading(true)
    setError(null)
    setCategory("Everything")
    setSearched(true)
    try {
      const results = await semanticProductSearch(trimmed, 8)
      if (results.errorKind) {
        const localMatches = DEMO_PRODUCTS.filter((product) => {
          const searchable = `${product.name} ${product.brand || ""} ${product.category || ""} ${product.tags?.join(" ") || ""}`.toLowerCase()
          return trimmed.toLowerCase().split(/\s+/).some((token) => searchable.includes(token))
        })
        setProducts(localMatches.slice(0, 8))
        setLive(false)
        setAiMatched(false)
        setErrorKind(undefined)
        setError(localMatches.length ? null : "No demo products matched this search.")
        return
      }
      setProducts(results.products)
      setLive(results.live)
      setAiMatched((results as SearchResults & { aiMatched?: boolean }).aiMatched === true)
      setErrorKind(results.errorKind)
      if (results.errorKind) {
        setError(results.error || "The product service could not complete the search.")
      } else if (results.products.length === 0) {
        setError(null)
      } else {
        setError(null)
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (initialQuery) {
      fetchProducts(initialQuery)
    } else {
      setProducts(DEMO_PRODUCTS)
      setLive(false)
      setError(null)
      setErrorKind(undefined)
      setSearched(true)
    }
  }, [initialQuery])

  useEffect(() => {
    setQuery(initialQuery)
  }, [initialQuery])

  useEffect(() => {
    const categoryMap: Record<string, string> = {
      Dairy: "Dairy & Eggs",
      Grains: "Rice & Grains",
      Snacks: "Snacks & Biscuits",
      Household: "Household & Cleaning",
    }
    setCategory(initialCategory === "All" ? "Everything" : categoryMap[initialCategory] || initialCategory)
  }, [initialCategory])

  const displayed = category === "Everything"
    ? products
    : products.filter((product) => product.category === category)

  return (
    <div className="products-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">Product discovery</span>
          <h1>Find groceries</h1>
        </div>
        {searched && !loading && <span className={`source-badge ${live ? "live" : "sample"}`}>{live ? "Live provider results" : "Sample catalogue"}</span>}
        {aiMatched && !loading && <span className="source-badge ai-match">AI Matched</span>}
      </header>

      <form className="product-search" onSubmit={(event) => { event.preventDefault(); fetchProducts(query) }}>
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search milk, rice, vegetables..."
          aria-label="Search products"
        />
        <button type="submit" disabled={loading}>{loading ? <LoaderCircle className="spin" size={18} /> : "Search"}</button>
      </form>

      <div className="category-filter" aria-label="Filter by category">
        {categories.map((item) => (
          <button key={item} type="button" className={category === item ? "active" : ""} onClick={() => setCategory(item)}>{item}</button>
        ))}
      </div>

      {loading && (
        <div className="state-panel"><LoaderCircle className="spin" size={30} /><p>Searching grocery products...</p></div>
      )}
      {!loading && error && (
        <div className="state-panel error" role="alert">
          <AlertCircle size={28} />
          <h2>{errorKind === "auth" ? "Authentication required" : errorKind === "network" || errorKind === "timeout" ? "Cannot connect to product search" : "Unable to load products"}</h2>
          <p>{error}</p>
          <button className="retry-button" type="button" onClick={() => fetchProducts(query)}>Retry</button>
        </div>
      )}
      {!loading && !error && searched && displayed.length === 0 && (
        <div className="state-panel"><PackageSearch size={34} /><h2>No products found</h2><p>Try a different search term or category.</p></div>
      )}
      {!loading && !searched && (
        <div className="state-panel"><PackageSearch size={34} /><h2>Search for groceries</h2><p>Enter an ingredient or product name to see available matches.</p></div>
      )}

      {!loading && displayed.length > 0 && (
        <div className="product-grid">
          {displayed.map((product) => (
            <article className="product-card" key={product.id}>
              <div className="product-image">
                {product.imageUrl && !product.imageUrl.includes("quickcommerce.example.com") ? (
                  <img
                    src={product.imageUrl}
                    alt={`${product.name} - ${product.brand || "demo grocery product"}`}
                    loading="lazy"
                    onError={(event) => {
                      event.currentTarget.onerror = null
                      event.currentTarget.src = IMAGE_FALLBACK
                    }}
                  />
                ) : (
                  <PackageSearch size={38} />
                )}
                <span className={`source-tag ${product.source}`}>{product.source === "live" ? "Live" : "Sample"}</span>
              </div>
              <div className="product-details">
                <p className="product-brand">{product.brand || "Provider product"}</p>
                <h2>{product.name}</h2>
                <p className="pack-size">{product.packSize || "Pack size unavailable"}</p>
                {product.matchExplanation && (
                  <p className="match-explanation">{product.matchExplanation}</p>
                )}
                <div className="availability"><span /> {product.availability === "out_of_stock" ? "Currently unavailable" : "Available"}</div>
                <div className="product-bottom">
                  <strong>₹{product.price.toFixed(2)}</strong>
                  <button type="button" onClick={() => addItem(product as Product)} disabled={product.availability === "out_of_stock"} aria-label={`Add ${product.name} to basket`}>
                    <Plus size={17} /> Add
                  </button>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}
