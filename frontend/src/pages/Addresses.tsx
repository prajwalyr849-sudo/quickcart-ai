import { useState } from "react"
import { MapPin, Pencil, Trash2 } from "lucide-react"
import "./DemoPages.css"
import { DeliveryAddress, useAddressStore } from "../store/addressStore"

const emptyAddress: Omit<DeliveryAddress, "id"> = {
  recipientName: "",
  mobile: "",
  house: "",
  building: "",
  street: "",
  landmark: "",
  city: "",
  state: "",
  pinCode: "",
  addressType: "Home",
}

export default function Addresses() {
  const { addresses, selectedId, addAddress, updateAddress, removeAddress, selectAddress } = useAddressStore()
  const [form, setForm] = useState(emptyAddress)
  const [editingId, setEditingId] = useState<string | null>(null)
  const [error, setError] = useState("")

  const submit = (event: React.FormEvent) => {
    event.preventDefault()
    if (!/^[6-9]\d{9}$/.test(form.mobile)) {
      setError("Enter a valid 10-digit Indian mobile number.")
      return
    }
    if (!/^\d{6}$/.test(form.pinCode)) {
      setError("Enter a valid 6-digit Indian PIN code.")
      return
    }
    if (!form.recipientName.trim() || !form.house.trim() || !form.street.trim() || !form.city.trim() || !form.state.trim()) {
      setError("Complete all required address fields.")
      return
    }
    setError("")
    if (editingId) {
      updateAddress({ ...form, id: editingId })
    } else {
      addAddress({ ...form, id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) })
    }
    setForm(emptyAddress)
    setEditingId(null)
  }

  const edit = (address: DeliveryAddress) => {
    setEditingId(address.id)
    setForm({ recipientName: address.recipientName, mobile: address.mobile, house: address.house, building: address.building, street: address.street, landmark: address.landmark, city: address.city, state: address.state, pinCode: address.pinCode, addressType: address.addressType })
  }

  return (
    <div className="demo-page">
      <header className="page-heading"><div><span className="section-kicker">Delivery</span><h1>Delivery addresses</h1></div></header>
      <div className="address-layout">
        <form className="address-form" onSubmit={submit}>
          <h2>{editingId ? "Edit address" : "Add address"}</h2>
          <div className="form-grid">
            <label>Recipient name *<input value={form.recipientName} onChange={(event) => setForm({ ...form, recipientName: event.target.value })} /></label>
            <label>Mobile number *<input inputMode="numeric" value={form.mobile} onChange={(event) => setForm({ ...form, mobile: event.target.value })} /></label>
            <label>House / flat number *<input value={form.house} onChange={(event) => setForm({ ...form, house: event.target.value })} /></label>
            <label>Building / apartment<input value={form.building} onChange={(event) => setForm({ ...form, building: event.target.value })} /></label>
            <label>Street / area *<input value={form.street} onChange={(event) => setForm({ ...form, street: event.target.value })} /></label>
            <label>Landmark<input value={form.landmark} onChange={(event) => setForm({ ...form, landmark: event.target.value })} /></label>
            <label>City *<input value={form.city} onChange={(event) => setForm({ ...form, city: event.target.value })} /></label>
            <label>State *<input value={form.state} onChange={(event) => setForm({ ...form, state: event.target.value })} /></label>
            <label>PIN code *<input inputMode="numeric" value={form.pinCode} onChange={(event) => setForm({ ...form, pinCode: event.target.value })} /></label>
            <label>Address type<select value={form.addressType} onChange={(event) => setForm({ ...form, addressType: event.target.value as DeliveryAddress["addressType"] })}><option>Home</option><option>Work</option><option>Other</option></select></label>
          </div>
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="primary-button" type="submit">{editingId ? "Save Address" : "Add Address"}</button>
        </form>
        <section className="saved-addresses">
          <h2>Saved addresses</h2>
          {addresses.length === 0 ? <p>No delivery addresses saved yet.</p> : addresses.map((address) => (
            <article className={`address-card ${selectedId === address.id ? "selected" : ""}`} key={address.id}>
              <button type="button" className="address-select" onClick={() => selectAddress(address.id)}>
                <MapPin size={18} /><div><strong>{address.recipientName} · {address.addressType}</strong><span>{address.house}{address.building ? `, ${address.building}` : ""}, {address.street}, {address.city}, {address.state} - {address.pinCode}</span></div>
              </button>
              <div className="address-actions"><button type="button" onClick={() => edit(address)} aria-label="Edit address"><Pencil size={16} /></button><button type="button" onClick={() => removeAddress(address.id)} aria-label="Delete address"><Trash2 size={16} /></button></div>
            </article>
          ))}
        </section>
      </div>
    </div>
  )
}
