import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { Eye, EyeOff, LogOut, User } from "lucide-react"
import "./DemoPages.css"
import { useAuthStore } from "../store/authStore"

export function SignIn() {
  const navigate = useNavigate()
  const signIn = useAuthStore((state) => state.signIn)
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState("")

  const submit = (event: React.FormEvent) => {
    event.preventDefault()
    if (!email.includes("@") || password.length < 6) {
      setError("Enter a valid email and a password with at least 6 characters.")
      return
    }
    signIn({ name: email.split("@")[0], email })
    navigate("/profile")
  }

  return (
    <div className="demo-auth-page">
      <form className="demo-auth-card" onSubmit={submit}>
        <span className="section-kicker">Demo account</span>
        <h1>Sign in</h1>
        <p>This demonstration session is stored only on this device.</p>
        <label>Email<input type="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></label>
        <label>Password
          <div className="password-field">
            <input type={showPassword ? "text" : "password"} value={password} onChange={(event) => setPassword(event.target.value)} required />
            <button type="button" onClick={() => setShowPassword(!showPassword)} aria-label={showPassword ? "Hide password" : "Show password"}>{showPassword ? <EyeOff size={18} /> : <Eye size={18} />}</button>
          </div>
        </label>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="primary-button" type="submit">Sign In</button>
        <p className="auth-switch">New here? <Link to="/signup">Create a demo account</Link></p>
      </form>
    </div>
  )
}

export function SignUp() {
  const navigate = useNavigate()
  const signIn = useAuthStore((state) => state.signIn)
  const [name, setName] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [confirmPassword, setConfirmPassword] = useState("")
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState("")

  const createAccount = (event: React.FormEvent) => {
    event.preventDefault()
    if (name.trim().length < 2) {
      setError("Enter your name.")
      return
    }
    if (!email.includes("@")) {
      setError("Enter a valid email address.")
      return
    }
    if (password.length < 6) {
      setError("Password must contain at least 6 characters.")
      return
    }
    if (password !== confirmPassword) {
      setError("Passwords do not match.")
      return
    }
    signIn({ name: name.trim(), email })
    navigate("/profile")
  }

  return (
    <div className="demo-auth-page">
      <form className="demo-auth-card" onSubmit={createAccount}>
        <span className="section-kicker">Demo account</span>
        <h1>Sign up</h1>
        <label>Name<input value={name} onChange={(event) => setName(event.target.value)} required /></label>
        <label>Email<input type="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></label>
        <label>Password
          <div className="password-field">
            <input type={showPassword ? "text" : "password"} value={password} onChange={(event) => setPassword(event.target.value)} required />
            <button type="button" onClick={() => setShowPassword(!showPassword)} aria-label={showPassword ? "Hide password" : "Show password"}>{showPassword ? <EyeOff size={18} /> : <Eye size={18} />}</button>
          </div>
        </label>
        <label>Confirm password<input type={showPassword ? "text" : "password"} value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} required /></label>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="primary-button" type="submit">Create Demo Account</button>
        <p className="auth-switch">Already have a demo session? <Link to="/signin">Sign in</Link></p>
      </form>
    </div>
  )
}

export function Profile() {
  const user = useAuthStore((state) => state.user)
  const signOut = useAuthStore((state) => state.signOut)
  return (
    <div className="demo-page">
      <header className="page-heading"><div><span className="section-kicker">Account</span><h1>Demo profile</h1></div></header>
      {user ? (
        <div className="profile-card">
          <div className="profile-avatar"><User size={28} />{user.name.charAt(0).toUpperCase()}</div>
          <div><h2>{user.name}</h2><p>{user.email}</p><span>Local demo session only</span></div>
          <button className="secondary-button" type="button" onClick={signOut}><LogOut size={17} /> Sign out</button>
        </div>
      ) : (
        <div className="demo-empty"><h2>No demo account signed in</h2><Link className="primary-button" to="/signin">Sign In</Link></div>
      )}
    </div>
  )
}
