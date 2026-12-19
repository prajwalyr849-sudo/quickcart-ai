// QuickCart AI — List Recognition
// Parse a pasted grocery list and match items against the catalogue.
import { useState } from "react"
import { ArrowRight, ClipboardList, Search, ShoppingBasket, Sparkles, LoaderCircle, Plus } from "lucide-react"
import "./ShoppingList.css"
import { Section, SectionHeader, Button, Card, CardBody, CardImage, Badge, EmptyState } from "../components/ui"
import listRecognition from "../assets/list-recognition.png"
import { unifiedProductSearch } from "../lib/api"
import type { Product } from "../lib/types"
import { useBasketStore } from "../store/basketStore"

export default function ListRecognition() {
  const [text, setText] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [matches, setMatches] = useState<Record<string, Product[]>>({})
  const [parsed, setParsed] = useState<string[]>([])
  const addItem = useBasketStore((state) => state.addItem)

  const generate = async (event: React.FormEvent) => {
    event.preventDefault()
    const parsedItems = [...new Set(text.split(/[,\n]/).map((item) => item.trim()).filter(Boolean))]
    if (parsedItems.length === 0) {
      setError("Enter at least one grocery item.")
      return
    }
    setParsed(parsedItems)
    setLoading(true)
    setError(null)
    setMatches({})
    try {
      const nextMatches: Record<string, Product[]> = {}
      for (const item of parsedItems) {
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

  return (
    <div className="shopping-list-page">
      <aside className="demo-banner" role="status">
        <div className="demo-banner__icon" aria-hidden="true"><Search size={18} /></div>
        <div className="demo-banner__content">
          <div className="demo-banner__header">
            <span className="demo-banner__label">DEMO MODE</span>
            <span className="demo-banner__subtitle">List recognition</span>
          </div>
          <p className="demo-banner__message">
            Paste a grocery list (comma or newline separated) and QuickCart AI will match each item against the catalogue. Prices are illustrative.
          </p>
        </div>
      </aside>

      <header className="page-heading">
        <div>
          <span className="eyebrow">List Recognition</span>
          <h1>Smart grocery list</h1>
        </div>
      </header>

      <form className="list-form" onSubmit={generate}>
        <label htmlFor="grocery-list">Paste your grocery list</label>
        <textarea
          id="grocery-list"
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Milk\nRice\nTomatoes\nCooking oil\nBread\nEggs"
          rows={4}
        />
        <p>Separate items with commas or put each item on a new line.</p>
        {error && <div className="list-error" role="alert">{error}</div>}
        <button className="primary-button" type="submit" disabled={loading}>
          {loading ? <LoaderCircle className="spin" size={18} /> : <ClipboardList size={18} />}
          {loading ? "Matching items..." : "Recognize list"}
        </button>
      </form>

      {parsed.length > 0 && (
        <section className="list-results">
          <h2>Recognized items</h2>
          <div className="recipe-grid">
            {parsed.map((item) => {
              const products = matches[item] || []
              return (
                <Card key={item} raised className="feature-card">
                  <CardImage src={listRecognition} alt={item} height={160} className="feature-image" />
                  <CardBody>
                    <span className="feature-kicker">Recognized item</span>
                    <h3>{item}</h3>
                    {products.length ? (
                      <div className="match-list">
                        {products.slice(0, 3).map((product) => (
                          <div key={product.id} className="match-item">
                            <div>
                              <strong>{product.name}</strong>
                              <span>{product.brand || ""} {product.packSize ? `• ${product.packSize}` : ""}</span>
                            </div>
                            <b>₹{product.price.toFixed(2)}</b>
                            <button
                              type="button"
                              onClick={() => addItem(product)}
                              aria-label={`Add ${product.name} to basket`}
                              className="add-button"
                            >
                              <Plus size={16} /> Add
                            </button>
                          </div>
                        ))}
                        {products.length > 3 && <span>+ {products.length - 3} more</span>}
                      </div>
                    ) : (
                      <p className="no-match">No matching product returned.</p>
                    )}
                  </CardBody>
                </Card>
              )
            })}
          </div>
          {!loading && <a className="view-basket" href="/basket">View Basket <ArrowRight size={17} /></a>}
        </section>
      )}
    </div>
  )
}
