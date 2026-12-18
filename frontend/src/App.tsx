import "./App.css";
import "./components/ui.css";
import { useState } from "react";
import { Link, NavLink, Route, Routes, useNavigate } from "react-router-dom";
import { Menu, Search, ShoppingBasket, X } from "lucide-react";
import Home from "./pages/Home";
import ProductGridPreview from "./components/ProductGridPreview";
import Basket from "./components/Basket";
import ShoppingList from "./pages/ShoppingList";
import AskQuickCart from "./pages/AskQuickCart";
import BasketPlan from "./pages/BasketPlan";
import Recipes from "./pages/Recipes";
import TripPlanner from "./pages/TripPlanner";
import EventPlanner from "./pages/EventPlanner";
import Pantry from "./pages/Pantry";
import BudgetOptimizer from "./pages/BudgetOptimizer";
import ListRecognition from "./pages/ListRecognition";
import About from "./pages/About";
import { useBasketStore } from "./store/basketStore";
import logo from "./assets/logo.png";
import { SignIn, SignUp, Profile } from "./pages/DemoAuth";
import Addresses from "./pages/Addresses";
import Checkout from "./pages/Checkout";
import { useAuthStore } from "./store/authStore";

export const calculateTotal = (basket: { price: number; quantity?: number }[]) =>
  basket.reduce((sum, item) => sum + (item.price || 0) * (item.quantity || 1), 0);

export default function App() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [query, setQuery] = useState("");
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user)
  const signOut = useAuthStore((state) => state.signOut)
  const basketCount = useBasketStore((state) =>
    state.items.reduce((sum, item) => sum + (item.quantity || 1), 0),
  );

  return (
    <>
      <header className="site-header">
        <nav className="nav-shell" aria-label="Main navigation">
          <Link className="brand" to="/" aria-label="QuickCart AI home">
            <img
              className="logo-img"
              src={logo}
              alt="QuickCart AI"
            />
          </Link>

          <button className="nav-icon menu-toggle" type="button" onClick={() => setMenuOpen(!menuOpen)} aria-expanded={menuOpen} aria-label="Toggle navigation">
            {menuOpen ? <X size={22} /> : <Menu size={22} />}
          </button>

          <div className={`nav-links ${menuOpen ? "open" : ""}`}>
            <NavLink to="/" end onClick={() => setMenuOpen(false)}>Home</NavLink>
            <NavLink to="/ask-quickcart" onClick={() => setMenuOpen(false)}>AI Assistant</NavLink>
            <NavLink to="/recipes" onClick={() => setMenuOpen(false)}>Recipes</NavLink>
            <NavLink to="/trip-planner" onClick={() => setMenuOpen(false)}>Trip Planner</NavLink>
            <NavLink to="/event-planner" onClick={() => setMenuOpen(false)}>Event Planner</NavLink>
            <NavLink to="/shopping-list" onClick={() => setMenuOpen(false)}>Shopping List</NavLink>
            <NavLink to="/pantry" onClick={() => setMenuOpen(false)}>Pantry</NavLink>
            <NavLink className="basket-link" to="/basket" aria-label={`Basket with ${basketCount} items`} onClick={() => setMenuOpen(false)}>
              <ShoppingBasket size={20} />
              <span>My Basket</span>
              <b>{basketCount}</b>
            </NavLink>
            <NavLink to="/about" onClick={() => setMenuOpen(false)}>About</NavLink>
          </div>

          <div className="nav-actions">
            <button className="nav-icon" type="button" onClick={() => setSearchOpen(!searchOpen)} aria-label="Search products">
              <Search size={20} />
            </button>
            {user ? (
              <button className="nav-icon" type="button" onClick={signOut} aria-label="Sign out" title="Sign out">
                <span>×</span>
              </button>
            ) : (
              <Link className="signin-link" to="/signin">Sign in</Link>
            )}
          </div>
        </nav>
        {searchOpen && (
          <form className="global-search" onSubmit={(event) => {
            event.preventDefault();
            if (query.trim()) {
              setSearchOpen(false);
              navigate(`/products?query=${encodeURIComponent(query.trim())}`);
            }
          }}>
            <Search size={18} />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search groceries"
              aria-label="Search groceries"
              autoFocus
            />
            <button type="submit">Search</button>
          </form>
        )}
      </header>

      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/products" element={<ProductGridPreview />} />
          <Route path="/recipes" element={<Recipes />} />
          <Route path="/trip-planner" element={<TripPlanner />} />
          <Route path="/event-planner" element={<EventPlanner />} />
          <Route path="/shopping-list" element={<ShoppingList />} />
          <Route path="/pantry" element={<Pantry />} />
          <Route path="/budget" element={<BudgetOptimizer />} />
          <Route path="/list-recognition" element={<ListRecognition />} />
          <Route path="/ask-quickcart" element={<AskQuickCart />} />
          <Route path="/basket-plan" element={<BasketPlan />} />
          <Route path="/about" element={<About />} />
          <Route path="/basket" element={<Basket />} />
          <Route path="/signin" element={<SignIn />} />
          <Route path="/signup" element={<SignUp />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/addresses" element={<Addresses />} />
          <Route path="/checkout" element={<Checkout />} />
        </Routes>
      </main>
    </>
  );
}