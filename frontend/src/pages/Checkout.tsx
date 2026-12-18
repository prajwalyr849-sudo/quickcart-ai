import { useState } from "react"
import { Link } from "react-router-dom"
import { CheckCircle2, MapPin, ShoppingBasket } from "lucide-react"
import "./DemoPages.css"
import { useBasketStore } from "../store/basketStore"
import { useAddressStore } from "../store/addressStore"
import { useAuthStore } from "../store/authStore"

export default function Checkout() {
  const items = useBasketStore((state) => state.items)
  const clearBasket = useBasketStore((state) => state.clear)
  const { addresses, selectedId } = useAddressStore()
  const user = useAuthStore((state) => state.user)
  const [confirmed, setConfirmed] = useState(false)
  const selectedAddress = addresses.find((address) => address.id === selectedId) || null
  const total = items.reduce((sum, item) => sum + item.price * (item.quantity || 1), 0)

  const confirm = () => {
    clearBasket()
    setConfirmed(true)
  }

  if (confirmed) {
    return (
      <div className="demo-page confirmation-page">
        <CheckCircle2 size={48} />
        <span className="section-kicker">Demo confirmation</span>
        <h1>Demo basket confirmed</h1>
        <p>This was a demonstration checkout. No real order or payment was placed.</p>
        <Link className="primary-button" to="/products">Continue Browsing</Link>
      </div>
    )
  }

  if (items.length === 0) {
    return (
      <div className="demo-page">
        <div className="demo-empty"><ShoppingBasket size={34} /><h1>Your basket is empty</h1><Link className="primary-button" to="/products">Continue Shopping</Link></div>
      </div>
    )
  }

  return (
    <div className="demo-page">
      <header className="page-heading"><div><span className="section-kicker">Demo checkout</span><h1>Review your demo basket</h1></div></header>
      <div className="checkout-layout">
        <section className="checkout-card">
          <h2>Items</h2>
          {items.map((item) => (
            <div className="checkout-item" key={item.id}>
              <div><strong>{item.name}</strong><span>{item.packSize || "Pack size unavailable"} · Qty {item.quantity || 1}</span></div>
              <b>₹{(item.price * (item.quantity || 1)).toFixed(2)}</b>
            </div>
          ))}
        </section>
        <aside className="checkout-summary">
          <h2>Delivery address</h2>
          {selectedAddress ? (
            <div className="selected-address"><MapPin size={18} /><div><strong>{selectedAddress.recipientName}</strong><span>{selectedAddress.house}{selectedAddress.building ? `, ${selectedAddress.building}` : ""}, {selectedAddress.street}, {selectedAddress.city}, {selectedAddress.state} - {selectedAddress.pinCode}</span></div></div>
          ) : (
            <p>No delivery address selected.</p>
          )}
          <Link to="/addresses" className="secondary-button">Manage Addresses</Link>
          <div className="summary-total"><span>Estimated demo total</span><strong>₹{total.toFixed(2)}</strong></div>
          {user ? <p className="checkout-user">Signed in as <strong>{user.name}</strong></p> : <p className="checkout-user">Browsing as a demo guest.</p>}
          <button className="primary-button" type="button" disabled={!selectedAddress} onClick={confirm}>Confirm Demo Basket</button>
          {!selectedAddress && <p className="form-error">Select a delivery address before confirmation.</p>}
          <p className="demo-disclaimer">This is a DEMO basket. No real order or payment is being placed.</p>
        </aside>
      </div>
    </div>
  )
}
