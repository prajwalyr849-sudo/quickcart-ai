import { useEffect, useState } from "react"
import { useSearchParams } from "react-router-dom"
import { AlertCircle, LoaderCircle, PackageSearch, Plus, Minus, Database, Globe } from "lucide-react"
import "./ProductGridPreview.css"
import { unifiedProductSearch, type UnifiedSearchResponse } from "../lib/api"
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


function isValidImageUrl(url: string): boolean {
  if (!url || typeof url !== "string") return false
  const trimmed = url.trim()
  if (!trimmed) return false
  // Reject demo placeholder URLs
  if (trimmed.includes("quickcommerce.example.com")) return false
  // Must be a valid HTTP/HTTPS URL or data URI
  try {
    const parsed = new URL(trimmed)
    return parsed.protocol === "http:" || parsed.protocol === "https:" || parsed.protocol === "data:"
  } catch {
    return false
  }
}


export default function ProductGridPreview() {
  const [searchParams] = useSearchParams()
  const initialQuery = searchParams.get("query") || ""
  const initialCategory = searchParams.get("category") || "All"
  const [query, setQuery] = useState(initialQuery)
  const [category, setCategory] = useState(initialCategory === "All" ? "Everything" : initialCategory)
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [errorKind, setErrorKind] = useState<UnifiedSearchResponse["status"]>()
  const [live, setLive] = useState(false)
  const [aiMatched, setAiMatched] = useState(false)
  const [searched, setSearched] = useState(false)
  const [searchMode, setSearchMode] = useState<"sample" | "live">("sample")
  const addItem = useBasketStore((state) => state.addItem)
  const updateQuantity = useBasketStore((state) => state.updateQuantity)
  const basketItems = useBasketStore((state) => state.items)

  const getBasketQuantity = (productId: string | number) => {
    const item = basketItems.find((item) => item.id === productId)
    return item?.quantity || 0
  }

  const handleAdd = (product: Product) => {
    addItem(product)
  }

  const handleQuantityChange = (productId: string | number, delta: number) => {
    const currentQty = getBasketQuantity(productId)
    const newQty = currentQty + delta
    if (newQty <= 0) {
      updateQuantity(productId, 0)
    } else {
      updateQuantity(productId, newQty)
    }
  }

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
      const results = await unifiedProductSearch(trimmed, searchMode, 20)
      if (results.status === "empty") {
        // For sample mode, also try local demo products as fallback
        if (searchMode === "sample") {
          const localMatches = DEMO_PRODUCTS.filter((product) => {
            const searchable = `${product.name} ${product.brand || ""} ${product.category || ""} ${product.tags?.join(" ") || ""}`.toLowerCase()
            return trimmed.toLowerCase().split(/\s+/).some((token) => searchable.includes(token))
          })
          setProducts(localMatches.slice(0, 20))
          setLive(false)
          setAiMatched(false)
          setErrorKind("empty")
          setError(localMatches.length ? null : "No demo products matched this search.")
          return
        }
        setProducts([])
        setLive(results.mode === "live")
        setAiMatched(false)
        setErrorKind("empty")
        setError("No products found. Try a different search term.")
        return
      }
      if (results.status === "unavailable") {
        setProducts([])
        setLive(false)
        setAiMatched(false)
        setErrorKind("unavailable")
        setError(results.message)
        return
      }
      if (results.status === "authentication_error") {
        setProducts([])
        setLive(false)
        setAiMatched(false)
        setErrorKind("authentication_error")
        setError("Live search requires valid API credentials. Please check configuration.")
        return
      }
      if (results.status === "timeout") {
        setProducts([])
        setLive(false)
        setAiMatched(false)
        setErrorKind("timeout")
        setError("Search timed out. Please retry.")
        return
      }
      if (results.status === "error") {
        setProducts([])
        setLive(false)
        setAiMatched(false)
        setErrorKind("error")
        setError(results.message || "Unable to complete the search.")
        return
      }
      // Success
      setProducts(results.products)
      setLive(results.mode === "live")
      setAiMatched(searchMode === "sample" && results.products.length > 0)
      setErrorKind(undefined)
      setError(null)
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

      <div className="search-mode-selector" role="group" aria-label="Search mode">
        <button
          type="button"
          className={searchMode === "sample" ? "active" : ""}
          onClick={() => setSearchMode("sample")}
          aria-pressed={searchMode === "sample"}
        >
          <Database size={16} /> SAMPLE DATA
        </button>
        <button
          type="button"
          className={searchMode === "live" ? "active" : ""}
          onClick={() => setSearchMode("live")}
          aria-pressed={searchMode === "live"}
        >
          <Globe size={16} /> LIVE DATA
        </button>
      </div>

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
          <h2>
            {errorKind === "authentication_error" ? "Authentication required" :
             errorKind === "timeout" ? "Search timed out" :
             errorKind === "unavailable" ? "Live search unavailable" :
             "Unable to load products"}
          </h2>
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
                {isValidImageUrl(product.imageUrl || "") ? (
                  <img
                    src={product.imageUrl}
                    alt={`${product.name} - ${product.brand || "grocery product"}`}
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
                  {(() => {
                    const qty = getBasketQuantity(product.id)
                    if (qty === 0) {
                      return (
                        <button
                          type="button"
                          onClick={() => handleAdd(product as Product)}
                          disabled={product.availability === "out_of_stock"}
                          aria-label={`Add ${product.name} to basket`}
                          className="add-button"
                        >
                          <Plus size={17} /> Add
                        </button>
                      )
                    }
                    return (
                      <div className="quantity-selector" aria-label={`Quantity for ${product.name}`}>
                        <button
                          type="button"
                          onClick={() => handleQuantityChange(product.id, -1)}
                          aria-label={`Decrease ${product.name}`}
                          disabled={product.availability === "out_of_stock"}
                        >
                          <Minus size={15} />
                        </button>
                        <span className="quantity-value">{qty}</span>
                        <button
                          type="button"
                          onClick={() => handleQuantityChange(product.id, 1)}
                          aria-label={`Increase ${product.name}`}
                          disabled={product.availability === "out_of_stock"}
                        >
                          <Plus size={15} />
                        </button>
                      </div>
                    )
                  })()}
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}
