import { Link } from "react-router-dom"
import { ExternalLink, Minus, Plus, ShoppingBasket, Trash2, PackageSearch, Truck, ArrowRight } from "lucide-react"
import type { Product } from "../lib/types"
import "./Basket.css"
import { useBasketStore } from "../store/basketStore"
import { Badge } from "../components/ui"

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

export default function Basket() {
  const items = useBasketStore((state) => state.items)
  const updateQuantity = useBasketStore((state) => state.updateQuantity)
  const removeItem = useBasketStore((state) => state.removeItem)
  const total = items.reduce((sum, item) => sum + item.price * (item.quantity || 1), 0)

  type PlatformKey = "blinkit" | "zepto" | "instamart"
  const platformConfig: Record<PlatformKey, { name: string; url: string }> = {
    blinkit: { name: "Blinkit", url: "https://blinkit.com/" },
    zepto: { name: "Zepto", url: "https://www.zeptonow.com/" },
    instamart: { name: "Swiggy Instamart", url: "https://www.swiggy.com/instamart" },
  }

  const normalizePlatform = (product: Product): PlatformKey | null => {
    const platform = String(product.platform || "").toLowerCase()
    if (platform.includes("blink")) return "blinkit"
    if (platform.includes("zepto")) return "zepto"
    if (platform.includes("swiggy") || platform.includes("instamart")) return "instamart"
    return null
  }

  const isValidExternalLink = (value?: string) => {
    if (!value) return false
    try {
      const url = new URL(value)
      return url.protocol === "http:" || url.protocol === "https:"
    } catch {
      return false
    }
  }

  const groupedItems = items.reduce<Record<PlatformKey, Product[]>>(
    (groups, item) => {
      const platform = normalizePlatform(item)
      if (platform) groups[platform].push(item)
      return groups
    },
    { blinkit: [], zepto: [], instamart: [] },
  )

  if (items.length === 0) {
    return (
      <div className="basket-page">
        <div className="basket-empty">
          <div className="basket-empty__icon"><ShoppingBasket size={40} /></div>
          <h1>Your basket is empty</h1>
          <p>Add groceries to start building your shopping basket.</p>
          <Link className="qc-btn qc-btn--primary qc-btn--block basket-empty__cta" to="/products">
            Continue Shopping <ArrowRight size={16} />
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="basket-page">
      <header className="basket-header">
        <div className="basket-header__text">
          <span className="basket-eyebrow">Your order</span>
          <h1>Shopping basket</h1>
        </div>
        <Link to="/products" className="qc-btn qc-btn--ghost basket-header__continue">
          <ArrowRight size={15} /> Continue shopping
        </Link>
      </header>

      <div className="basket-demo-notice">
        <PackageSearch size={14} />
        <span>
          <strong>DEMO MODE — Instamart MCP Integration in Progress</strong> · Prices and totals are
          illustrative. No real order or payment is placed.
        </span>
      </div>

      <div className="basket-layout">
        <section className="basket-items" aria-label="Basket items">
          {items.map((item) => (
            <article className="basket-item" key={item.id}>
              <div className="basket-product-image">
                {isValidImageUrl(item.imageUrl || "") ? (
                  <img
                    src={item.imageUrl}
                    alt={`${item.name} - ${item.brand || "grocery product"}`}
                    loading="lazy"
                    onError={(event) => {
                      event.currentTarget.onerror = null
                      event.currentTarget.src = IMAGE_FALLBACK
                    }}
                  />
                ) : (
                  <div className="basket-image-placeholder"><ShoppingBasket size={26} /></div>
                )}
                <Badge variant={item.source === "live" ? "live" : "sample"} className="basket-item-source">
                  {item.source === "live" ? "Live" : "Sample"}
                </Badge>
              </div>
              <div className="basket-product-info">
                <p>{item.brand || "QuickCart provider"}</p>
                <h2>{item.name}</h2>
                <span>{item.category}</span>
                <span>{item.packSize || "Pack size unavailable"}</span>
                <strong>₹{item.price.toFixed(2)} each</strong>
              </div>
              <div className="basket-actions">
                <div className="quantity-control" aria-label={`Quantity for ${item.name}`}>
                  <button
                    type="button"
                    onClick={() => updateQuantity(item.id, (item.quantity || 1) - 1)}
                    aria-label={`Decrease ${item.name}`}
                  >
                    <Minus size={15} />
                  </button>
                  <span>{item.quantity || 1}</span>
                  <button
                    type="button"
                    onClick={() => updateQuantity(item.id, (item.quantity || 1) + 1)}
                    aria-label={`Increase ${item.name}`}
                  >
                    <Plus size={15} />
                  </button>
                </div>
                <button className="remove-button" type="button" onClick={() => removeItem(item.id)}>
                  <Trash2 size={16} /> Remove
                </button>
              </div>
              <strong className="item-subtotal">₹{(item.price * (item.quantity || 1)).toFixed(2)}</strong>
            </article>
          ))}
        </section>
        <aside className="basket-summary">
          <h2>Basket summary</h2>
          <div><span>Items</span><strong>{items.reduce((sum, item) => sum + (item.quantity || 1), 0)}</strong></div>
          <div className="summary-total"><span>Estimated total</span><strong>₹{total.toFixed(2)}</strong></div>
          <Link className="qc-btn qc-btn--primary qc-btn--block" to="/products">
            <ShoppingBasket size={15} /> Add More Items
          </Link>
          <Link className="qc-btn qc-btn--secondary qc-btn--block" to="/checkout">
            <Truck size={15} /> Continue to Demo Checkout
          </Link>
        </aside>
      </div>

      <section className="platform-handoff" aria-labelledby="platform-handoff-title">
        <div className="platform-handoff__head">
          <div className="platform-handoff__text">
            <span className="basket-eyebrow">External shopping handoff</span>
            <h2 id="platform-handoff-title">Continue to shopping platform</h2>
          </div>
        </div>
        <p className="handoff-notice">
          Review each product on the external website. QuickCart AI does not transfer this basket or
          complete payment. Checkout and payment must be completed separately on the selected platform.
        </p>
        {(["blinkit", "zepto", "instamart"] as PlatformKey[]).map((platform) => {
          const platformItems = groupedItems[platform]
          if (platformItems.length === 0) return null
          const config = platformConfig[platform]
          return (
            <article className="platform-group" key={platform}>
              <div className="platform-group-header">
                <div>
                  <h3>{config.name}</h3>
                  <span>{platformItems.length} basket {platformItems.length === 1 ? "product" : "products"} from this platform</span>
                </div>
                <a
                  className="platform-link"
                  href={config.url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Open platform <ExternalLink size={15} />
                </a>
              </div>
              <div className="platform-product-list">
                {platformItems.map((item) => (
                  <div className="platform-product" key={item.id}>
                    <div>
                      <strong>{item.name}</strong>
                      <span>{item.brand || "Provider product"} · {item.packSize || "Pack size unavailable"} · Qty {item.quantity || 1}</span>
                    </div>
                    {isValidExternalLink(item.deeplink) ? (
                      <a
                        className="open-product"
                        href={item.deeplink}
                        target="_blank"
                        rel="noopener noreferrer"
                        aria-label={`Open ${item.name} on ${config.name}`}
                      >
                        Open product <ExternalLink size={14} />
                      </a>
                    ) : (
                      <span className="unavailable-link">Product link unavailable</span>
                    )}
                  </div>
                ))}
              </div>
            </article>
          )
        })}
        {items.some((item) => normalizePlatform(item) === null) && (
          <p className="unknown-platform">
            Some basket products do not have a known source platform. Their external shopping links can be opened only when a valid product link is available.
          </p>
        )}
      </section>
    </div>
  )
}
