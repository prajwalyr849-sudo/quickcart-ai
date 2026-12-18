import { useState } from "react"
import { ArrowRight, ClipboardList, LoaderCircle, Plus } from "lucide-react"
import "./ShoppingList.css"
import { useBasketStore } from "../store/basketStore"
import { searchProductsBackend } from "../lib/api"
import type { Product } from "../lib/types"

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
        const result = await searchProductsBackend(item)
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
      <header className="page-heading">
        <div><span className="eyebrow">Smart list</span><h1>Create your shopping list</h1></div>
      </header>
      <form className="list-form" onSubmit={generate}>
        <label htmlFor="grocery-list">Add groceries or paste a recipe ingredient list</label>
        <textarea id="grocery-list" value={text} onChange={(event) => setText(event.target.value)} placeholder={"Milk\nRice\nTomatoes\nCooking oil"} />
        <p>Separate items with commas or put each item on a new line.</p>
        <button className="primary-button" type="submit" disabled={loading}>
          {loading ? <LoaderCircle className="spin" size={18} /> : <ClipboardList size={18} />}
          {loading ? "Matching products..." : "Generate Shopping List"}
        </button>
      </form>

      {error && <div className="list-error" role="alert">{error}</div>}

      {items.length > 0 && (
        <section className="list-results">
          <h2>Parsed ingredients</h2>
          {items.map((item) => (
            <article className="list-result" key={item}>
              <div className="list-result-name"><span>{item}</span></div>
              {matches[item]?.length ? (
                <div className="match-list">
                  {matches[item].map((product) => (
                    <div className="match-item" key={product.id}>
                      <div>
                        <strong>{product.name}</strong>
                        <span>{product.brand || ""} {product.packSize ? `• ${product.packSize}` : ""}</span>
                      </div>
                      <b>₹{product.price.toFixed(2)}</b>
                      <button type="button" onClick={() => addItem(product)} aria-label={`Add ${product.name} to basket`}><Plus size={16} /> Add</button>
                    </div>
                  ))}
                </div>
              ) : !loading ? <p className="no-match">No matching product returned.</p> : null}
            </article>
          ))}
          {!loading && <a className="view-basket" href="/basket">View Basket <ArrowRight size={17} /></a>}
        </section>
      )}
    </div>
  )
}
