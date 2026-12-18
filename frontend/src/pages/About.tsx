import { BrainCircuit, Code2, Database, Leaf, ListChecks, SearchCheck, ShoppingBasket, Sparkles, CheckCircle2, Zap, Target, Layers } from "lucide-react"
import "./About.css"

const features = [
  { name: "Natural-language grocery list understanding", icon: ListChecks, implemented: true },
  { name: "Recipe ingredient extraction", icon: ListChecks, implemented: true },
  { name: "Grocery category understanding", icon: Layers, implemented: true },
  { name: "Semantic product search and matching", icon: SearchCheck, implemented: false },
  { name: "Intelligent product ranking", icon: Target, implemented: false },
  { name: "Basket optimization", icon: ShoppingBasket, implemented: false },
  { name: "Budget-aware grocery planning", icon: Zap, implemented: false },
  { name: "Shopping list and basket management", icon: CheckCircle2, implemented: true },
  { name: "Demo address and checkout workflows", icon: Sparkles, implemented: true },
]

const technologies = [
  { name: "Python", detail: "Backend language", icon: Code2, implemented: true },
  { name: "FastAPI", detail: "REST API framework", icon: Database, implemented: true },
  { name: "React", detail: "Frontend framework", icon: Leaf, implemented: true },
  { name: "TypeScript", detail: "Type-safe frontend", icon: Code2, implemented: true },
  { name: "Vite", detail: "Build tooling", icon: Sparkles, implemented: true },
  { name: "Zustand", detail: "Basket state management", icon: ShoppingBasket, implemented: true },
  { name: "NLP", detail: "Recipe/input parsing", icon: ListChecks, implemented: true },
  { name: "Semantic Search", detail: "Provider integration in progress", icon: SearchCheck, implemented: false },
  { name: "FAISS", detail: "Vector search (planned)", icon: Database, implemented: false },
  { name: "Machine Learning", detail: "Product matching (planned)", icon: BrainCircuit, implemented: false },
  { name: "sentence-transformers", detail: "Embeddings for semantic search", icon: BrainCircuit, implemented: true },
  { name: "MCP", detail: "Instamart integration (in progress)", icon: Layers, implemented: false },
]

const steps = [
  { number: 1, title: "Enter your grocery list or recipe", description: "Type naturally — \"I need ingredients for pasta carbonara\" or \"milk, eggs, bread, apples\"." },
  { number: 2, title: "QuickCart AI understands the request", description: "Natural-language processing identifies items, quantities and categories from your input." },
  { number: 3, title: "Ingredients and products are identified", description: "Recipe ingredients are extracted and normalized; grocery items are categorized." },
  { number: 4, title: "Relevant products are matched", description: "Products from the catalog are matched semantically to your requested items." },
  { number: 5, title: "An organized shopping basket is generated", description: "Matched products are grouped by category and presented as an optimized basket." },
  { number: 6, title: "Review and checkout", description: "Adjust quantities, review the basket, choose an address and proceed through demo checkout." },
]

export default function About() {
  return (
    <div className="about-page">
      <section className="about-hero">
        <span className="section-kicker">About QuickCart AI</span>
        <h1>About QuickCart AI</h1>
        <h2>Making everyday grocery shopping intelligent.</h2>
        <p>
          QuickCart AI is an AI-powered grocery shopping assistant designed to simplify everyday grocery shopping. 
          It helps users convert natural-language requests, shopping lists and recipes into organized grocery baskets.
        </p>
      </section>

      <section className="vision-section">
        <span className="section-kicker">Our Vision</span>
        <h2>To make grocery shopping smarter, faster and more convenient through artificial intelligence and intelligent automation.</h2>
        <p>
          We envision a grocery shopping experience where users can simply describe what they need in natural language, 
          discover relevant products instantly, and build optimized shopping baskets with the help of AI — 
          eliminating the friction of manual search, category browsing, and list management.
        </p>
      </section>

      <section className="mission-section">
        <span className="section-kicker">Our Mission</span>
        <h2>To simplify grocery planning by understanding user needs, identifying relevant products and helping users create optimized shopping baskets.</h2>
        <p>
          Our mission is to bridge the gap between how people naturally think about groceries — recipes, meal plans, 
          household needs — and the structured product catalogs of grocery retailers. By applying natural-language 
          understanding, semantic product matching, and intelligent basket organization, we make grocery planning 
          effortless and accurate.
        </p>
      </section>

      <section className="features-section">
        <div className="section-heading centered">
          <span className="section-kicker">Key Features</span>
          <h2>What QuickCart AI Does</h2>
          <p>Features currently implemented are marked. Planned features are under active development.</p>
        </div>
        <div className="features-grid">
          {features.map((feature) => {
            const Icon = feature.icon
            return (
              <article key={feature.name} className={`feature-card ${feature.implemented ? "implemented" : "planned"}`}>
                <Icon size={22} />
                <div>
                  <strong>{feature.name}</strong>
                </div>
                <span className={feature.implemented ? "status implemented" : "status planned"}>
                  {feature.implemented ? "Implemented" : "Planned"}
                </span>
              </article>
            )
          })}
        </div>
      </section>

      <section className="technology-section">
        <div className="section-heading centered">
          <span className="section-kicker">Technology Stack</span>
          <h2>Built with a practical product stack</h2>
          <p>Technologies verified in the repository. Items marked as planned are not yet integrated in the active application.</p>
        </div>
        <div className="technology-grid">
          {technologies.map((technology) => {
            const Icon = technology.icon
            return (
              <article key={technology.name}>
                <Icon size={22} />
                <div>
                  <strong>{technology.name}</strong>
                  <span>{technology.detail}</span>
                </div>
                <small className={technology.implemented ? "implemented" : "planned"}>
                  {technology.implemented ? "Implemented" : "Planned"}
                </small>
              </article>
            )
          })}
        </div>
      </section>

      <section className="how-it-works-section">
        <div className="section-heading centered">
          <span className="section-kicker">How It Works</span>
          <h2>From Request to Basket in Six Steps</h2>
        </div>
        <div className="steps-grid">
          {steps.map((step) => (
            <article key={step.number} className="step-card">
              <div className="step-number">{step.number}</div>
              <h3>{step.title}</h3>
              <p>{step.description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="status-section">
        <div className="status-banner">
          <span className="status-badge">DEMO MODE — INSTAMART MCP INTEGRATION IN PROGRESS</span>
          <p>
            QuickCart AI currently uses demo catalog data and simulated checkout workflows where live integration is unavailable. 
            No real orders or payments are placed. The Instamart MCP (Model Context Protocol) integration for live product data 
            and order fulfillment is under active development.
          </p>
        </div>
      </section>
    </div>
  )
}