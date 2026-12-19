import { useState } from "react"
import { Link } from "react-router-dom"
import { ArrowRight, ClipboardList, LoaderCircle, Plus, PackageSearch } from "lucide-react"
import "./ShoppingList.css"
import { useBasketStore } from "../store/basketStore"
import { unifiedProductSearch } from "../lib/api"
import type { Product } from "../lib/types"
import { Section, SectionHeader, Button, Card, Badge, EmptyState, DemoBanner } from "../components/ui"
import { categoryImageFor, heroGrocery } from "../lib/categoryImages"

function productImageSrc(product: Product): string {
  const url = (product.imageUrl || "").trim()
  if (
    url &&
    !url.includes("quickcommerce.example.com") &&
    (url.startsWith("http://") || url.startsWith("https://") || url.startsWith("data:"))
  ) {
    return url
  }
  return categoryImageFor(product.category) || heroGrocery
}

export default function ShoppingList() {
  const [text, setText] = useState("")
  const [items, setItems] = useState<string[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [matches, setMatches] = useState<Record<string, Product[]>>({})
  const addItem = useBasketStore((state) => state.addItem)

  const generate = async (event: React.FormEvent) => {
    event.preventDefault()
    const parsed = [...new Set(text.split(/[,\n]/).map((item) => item.trim()).filter(Boolean))]
    if (parsed.length === 0) {
      setError("Enter at least one grocery item.")
      return
    }
    setItems(parsed)
    setLoading(true)
    setError(null)
    setMatches({})
    try {
      const nextMatches: Record<string, Product[]> = {}
      for (const item of parsed) {
        const result = await unifiedProductSearch(item, "sample")
        nextMatches[item] = result.products
      }
      setMatches(nextMatches)
    } catch {
      setError("The product service could not complete the search.")
    } finally {
      setLoading(false)
    }
  }

  const productImage = (product: Product) => {
    const src = productImageSrc(product)
    return (
      <img
        src={src}
        alt={product.name}
        loading="lazy"
        className="sl-match-image"
        onError={(event) => {
          const image = event.currentTarget
          if (image.dataset.fb === "1") return
          image.dataset.fb = "1"
          image.src = heroGrocery
        }}
      />
    )
  }

  return (
    <div className="sl-page">
      <DemoBanner
        label="DEMO MODE"
        subtitle="Smart shopping list"
        message="Paste or type grocery items and QuickCart AI matches them to sample catalogue products. Matches are illustrative — no real order is placed."
        icon={<PackageSearch size={18} />}
      />

      <Section>
        <SectionHeader
          kicker="Smart list"
          title="Create your shopping list"
          description="Type or paste grocery items (comma or line separated). QuickCart AI matches each one to catalogue products you can add to your basket."
        />
      </Section>

      <Section sm className="sl-form-section">
        <Card raised className="sl-form-card">
          <form className="list-form" onSubmit={generate}>
            <label htmlFor="grocery-list" className="sl-form-label">
              Add groceries or paste a recipe ingredient list
            </label>
            <textarea
              id="grocery-list"
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Milk
Rice
Tomatoes
Cooking oil"
              className="sl-form-textarea"
              aria-label="Grocery list items"
            />
            <p className="sl-form-hint">Separate items with commas or put each item on a new line.</p>
            {error && (
              <div className="sl-error" role="alert">
                <span className="sl-error-icon">!</span> {error}
              </div>
            )}
            <div className="sl-form-actions">
              <Button variant="primary" size="md" block loading={loading} type="submit">
                {loading ? <LoaderCircle className="spin" size={18} /> : <ClipboardList size={18} />}
                {loading ? "Matching products..." : "Generate Shopping List"}
              </Button>
            </div>
          </form>
        </Card>
      </Section>

      {items.length > 0 && (
        <Section sm>
          <SectionHeader kicker="Parsed items" title="Product matches" description="Choose a match for each item and add it to your basket." />
          <div className="sl-results">
            {items.map((item) => {
              const productMatches = matches[item] ?? []
              return (
                <Card key={item} raised className="sl-item-card">
                  <div className="sl-item-header">
                    <span className="sl-item-icon"><ClipboardList size={16} /></span>
                    <span className="sl-item-name">{item}</span>
                  </div>
                  <div className="sl-match-grid">
                    {productMatches.length ? (
                      productMatches.map((product) => (
                        <div key={product.id} className="sl-match-card">
                          <div className="sl-match-image-wrap">
                            {productImage(product)}
                            <Badge variant="sample" className="sl-match-source">
                              Sample
                            </Badge>
                          </div>
                          <div className="sl-match-body">
                            <span className="sl-match-category">{product.category}</span>
                            <h3 className="sl-match-name">{product.name}</h3>
                            <span className="sl-match-pack">
                              {product.brand || "Demo Catalogue"} · {product.packSize || "Standard pack"}
                            </span>
                            <span className="sl-match-price">₹{product.price.toFixed(2)}</span>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => addItem(product)}
                              aria-label={`Add ${product.name} to basket`}
                            >
                              <Plus size={13} /> Add
                            </Button>
                          </div>
                        </div>
                      ))
                    ) : (
                      <div className="sl-no-match">
                        <EmptyState
                          title="No matching product"
                          description={`No catalogue match found for "${item}".`}
                          icon={<span className="sl-empty-icon">&#128220;</span>}
                          className="sl-empty-state"
                        />
                      </div>
                    )}
                  </div>
                </Card>
              )
            })}
          </div>
          {!loading && (
            <div className="sl-actions">
              <Link
                to="/basket"
                className="qc-btn qc-btn--secondary qc-btn--block sl-view-basket"
              >
                View Basket <ArrowRight size={15} />
              </Link>
            </div>
          )}
        </Section>
      )}
    </div>
  )
}
