// QuickCart AI — About Us & Product Vision page.
// Premium, minimal redesign aligned with an AI-powered commerce platform.
// Deep emerald green brand, white/ivory backgrounds, restrained shadows,
// consistent container width, responsive grids.
import {
  Sparkles,
  ShoppingBasket,
  ListChecks,
  Layers,
  SearchCheck,
  ArrowRight,
  MapPin,
  Info,
  Target,
  TrendingUp,
  ShieldCheck,
  Clock,
  Menu,
} from "lucide-react"
import { Link } from "react-router-dom"
import logo from "../assets/logo.png"
import "./About.css"
import { Section, SectionHeader, Button, Badge } from "../components/ui"

// ---------------------------------------------------------------------------
// Hero
// ---------------------------------------------------------------------------

const heroFeatures = [
  {
    label: "Natural-language grocery understanding",
    text: "Describe what you need in plain words; QuickCart AI identifies items, quantities and categories.",
  },
  {
    label: "Recipe-to-shopping-list conversion",
    text: "Turn any recipe into an organized shopping list with scaled ingredient quantities.",
  },
  {
    label: "Intelligent basket planning",
    text: "Matched products are grouped into a review-ready shopping basket.",
  },
]

// ---------------------------------------------------------------------------
// Problem / Solution
// ---------------------------------------------------------------------------

const problems = [
  "Searching for individual products across catalogues takes time.",
  "Converting recipes into shopping lists is inconvenient.",
  "Finding relevant products across quick-commerce catalogues can be difficult.",
  "Managing quantities and shopping budgets requires effort.",
  "Planning groceries for trips and events can be complicated.",
]

// ---------------------------------------------------------------------------
// Capabilities (verified against current implementation)
// ---------------------------------------------------------------------------

const capabilities = [
  {
    name: "AI Shopping Assistant",
    desc: "Understands grocery requests through natural-language conversation.",
    implemented: true,
  },
  {
    name: "Recipe Assistant",
    desc: "Turns recipes and meal requirements into grocery needs.",
    implemented: true,
  },
  {
    name: "Smart Product Discovery",
    desc: "Finds relevant products using product understanding and matching.",
    implemented: true,
  },
  {
    name: "Basket Intelligence",
    desc: "Organizes shopping requirements into a useful basket.",
    implemented: true,
  },
  {
    name: "Trip Planner",
    desc: "Plans groceries and essentials for trips.",
    implemented: true,
  },
  {
    name: "Event Planner",
    desc: "Estimates shopping requirements for events.",
    implemented: true,
  },
]

// ---------------------------------------------------------------------------
// How it works
// ---------------------------------------------------------------------------

const steps = [
  { title: "User Request", desc: "Type a natural-language grocery request or recipe." },
  { title: "AI Understanding", desc: "NLP parses items, quantities and categories." },
  { title: "Product Discovery", desc: "Catalog products are matched semantically." },
  { title: "Smart Matching", desc: "Category-aware constraints filter incompatible matches." },
  { title: "Basket Optimization", desc: "Items are grouped into an optimized basket." },
  { title: "Shopping Results", desc: "Review, adjust quantities and checkout." },
]

// ---------------------------------------------------------------------------
// Technology (verified in repository)
// ---------------------------------------------------------------------------

const techGroups = [
  {
    group: "Frontend",
    items: [
      { name: "React", detail: "Frontend framework", implemented: true },
      { name: "TypeScript", detail: "Type-safe frontend", implemented: true },
      { name: "Vite", detail: "Build tooling", implemented: true },
    ],
  },
  {
    group: "Backend",
    items: [
      { name: "Python", detail: "Backend language", implemented: true },
      { name: "FastAPI", detail: "REST API framework", implemented: true },
    ],
  },
  {
    group: "State Management",
    items: [{ name: "Zustand", detail: "Basket state management", implemented: true }],
  },
  {
    group: "AI and NLP",
    items: [
      { name: "NLP processing", detail: "Recipe and input parsing", implemented: true },
      { name: "sentence-transformers", detail: "Embeddings for semantic search", implemented: true },
      { name: "Semantic search", detail: "Product matching and ranking", implemented: true },
    ],
  },
  {
    group: "Integrations",
    items: [
      { name: "MCP / Instamart", detail: "Live retailer integration in progress", implemented: false },
    ],
  },
]

// ---------------------------------------------------------------------------
// Future Roadmap
// ---------------------------------------------------------------------------

const roadmap = [
  {
    stage: "Near-Term Improvements",
    label: "Coming soon",
    items: [
      "Improve AI conversation quality.",
      "Improve product matching and search relevance.",
      "Improve recipe-to-grocery conversion.",
      "Improve basket quantity and budget calculations.",
      "Improve application reliability and user experience.",
    ],
  },
  {
    stage: "Next-Stage Features",
    label: "In exploration",
    items: [
      "More accurate live product availability and pricing through supported retailer integrations.",
      "Better product comparisons and alternatives.",
      "Personalized recommendations based on user preferences.",
      "Improved budget-aware basket optimization.",
      "Better location-aware product discovery, where supported.",
    ],
  },
  {
    stage: "Long-Term Vision",
    label: "Future ambition",
    items: [
      "Voice-based shopping assistance.",
      "Advanced image-based grocery recognition.",
      "Smarter meal and weekly grocery planning.",
      "Personalized shopping intelligence.",
      "More retailer coverage and a unified shopping experience.",
      "Order and checkout assistance, subject to retailer API capabilities and permissions.",
    ],
  },
]

// ---------------------------------------------------------------------------
// Commitment
// ---------------------------------------------------------------------------

const commitments = [
  { label: "Useful AI, not unnecessary complexity" },
  { label: "Accurate and transparent product information" },
  { label: "Practical, context-aware recommendations" },
  { label: "Better user experience, continuously" },
  { label: "Responsible development and honest claims" },
]

const CAPABILITY_ICONS: Record<string, React.ReactNode> = {
  "AI Shopping Assistant": <Sparkles size={16} />,
  "Recipe Assistant": <ListChecks size={16} />,
  "Smart Product Discovery": <SearchCheck size={16} />,
  "Basket Intelligence": <ShoppingBasket size={16} />,
  "Trip Planner": <MapPin size={16} />,
  "Event Planner": <Target size={16} />,
}

const TECH_ICONS: Record<string, React.ReactNode> = {
  "Frontend": <Layers size={16} />,
  "Backend": <SearchCheck size={16} />,
  "State Management": <ShoppingBasket size={16} />,
  "AI and NLP": <Sparkles size={16} />,
  "Integrations": <TrendingUp size={16} />,
}

export default function About() {
  return (
    <div className="about-page">
      {/* ===== Section 1 — Hero ===== */}
      <Section className="about-hero">
        <div className="qc-container about-hero__container">
          <div className="about-hero__content">
            <div className="about-hero__brand">
              <img src={logo} alt="QuickCart AI" className="about-hero__logo" />
              <span className="about-hero__kicker">About QuickCart AI</span>
            </div>
            <h1 className="about-hero__title">
              More Than Shopping. A Smarter Way to Get What You Need.
            </h1>
            <p className="about-hero__description">
              QuickCart AI is an AI-powered shopping assistant designed to simplify
              grocery discovery, understand everyday shopping needs and help people
              build smarter shopping baskets.
            </p>
            <div className="about-hero__actions">
              <Link to="/ask-quickcart" className="qc-btn qc-btn--primary qc-btn--md">
                Explore QuickCart AI <ArrowRight size={15} />
              </Link>
              <Link to="/about" className="qc-btn qc-btn--secondary qc-btn--md">
                Explore Our Vision <ArrowRight size={15} />
              </Link>
            </div>
            <div className="about-hero__highlights">
              {heroFeatures.map((item) => (
                <article key={item.label} className="about-hero__highlight">
                  <div className="about-hero__highlight__icon"><Sparkles size={14} /></div>
                  <div className="about-hero__highlight__body">
                    <strong>{item.label}</strong>
                    <p>{item.text}</p>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </div>
      </Section>

      {/* ===== Section 2 — The Problem We Solve ===== */}
      <Section sm className="about-problem">
        <div className="qc-container about-section-container">
          <SectionHeader
            kicker="The problem we solve"
            title="Everyday grocery shopping is harder than it should be"
            description={
              "Finding the right products, converting recipes into lists, managing " +
              "quantities and planning for trips all take more effort than they need to."
            }
          />
          <div className="about-problem-grid">
            {problems.map((problem, index) => (
              <article key={index} className="about-problem-card">
                <span className="about-problem-card__number">{index + 1}</span>
                <p className="about-problem-card__text">{problem}</p>
              </article>
            ))}
          </div>
        </div>
      </Section>

      {/* ===== Section 3 — Our Solution ===== */}
      <Section className="about-solution">
        <div className="qc-container about-section-container">
          <SectionHeader
            kicker="Our solution"
            title="What QuickCart AI can do"
            description={
              "Capabilities marked Implemented are verified in the current repository. " +
              "Items marked In progress are under active development and are not yet live."
            }
          />
          <div className="about-solution-grid">
            {capabilities.map((cap) => {
              const Icon = CAPABILITY_ICONS[cap.name] || <Layers size={16} />
              return (
                <article key={cap.name} className={`about-solution-card ${cap.implemented ? "implemented" : "in-progress"}`}>
                  <div className="about-solution-card__icon">{Icon}</div>
                  <div className="about-solution-card__body">
                    <strong className="about-solution-card__title">{cap.name}</strong>
                    <p className="about-solution-card__desc">{cap.desc}</p>
                  </div>
                  <Badge variant={cap.implemented ? "live" : "demo"} className="about-solution-card__badge">
                    {cap.implemented ? "Implemented" : "In progress"}
                  </Badge>
                </article>
              )
            })}
          </div>
        </div>
      </Section>

      {/* ===== Section 4 — How QuickCart AI Works ===== */}
      <Section sm className="about-process">
        <div className="qc-container about-section-container">
          <SectionHeader kicker="How it works" title="From request to basket" />
          <div className="about-process">
            {steps.map((step, index) => (
              <article key={step.title} className="about-process-step">
                <div className="about-process-step__icon">
                  {index === 0 ? <MapPin size={16} /> : index === steps.length - 1 ? <ShoppingBasket size={16} /> : <ArrowRight size={16} />}
                </div>
                <div className="about-process-step__body">
                  <span className="about-process-step__number">{index + 1}</span>
                  <h4 className="about-process-step__title">{step.title}</h4>
                  <p className="about-process-step__desc">{step.desc}</p>
                </div>
                {index < steps.length - 1 && (
                  <span className="about-process-step__connector">→</span>
                )}
              </article>
            ))}
          </div>
        </div>
      </Section>

      {/* ===== Section 5 — Our Technology ===== */}
      <Section className="about-tech">
        <div className="qc-container about-section-container">
          <SectionHeader
            kicker="Our technology"
            title="Built with"
            description="Technologies verified in the repository. Integrations marked in progress are not yet live."
          />
          <div className="about-tech-grid">
            {techGroups.map((group) => {
              const Icon = TECH_ICONS[group.group] || <Layers size={16} />
              return (
                <article key={group.group} className="about-tech-group">
                  <div className="about-tech-group__head">
                    <div className="about-tech-group__icon">{Icon}</div>
                    <h5 className="about-tech-group__title">{group.group}</h5>
                  </div>
                  <ul className="about-tech-list">
                    {group.items.map((item) => (
                      <li key={item.name} className="about-tech-list__item">
                        <div className="about-tech-list__name">
                          <strong>{item.name}</strong>
                          <span className={`about-tech-status ${item.implemented ? "implemented" : "in-progress"}`}>
                            {item.implemented ? "Implemented" : "In progress"}
                          </span>
                        </div>
                        <p className="about-tech-list__desc">{item.detail}</p>
                      </li>
                    ))}
                  </ul>
                </article>
              )
            })}
          </div>
        </div>
      </Section>

      {/* ===== Section 6 — Our Vision ===== */}
      <Section sm className="about-vision">
        <div className="qc-container about-section-container about-vision-container">
          <div className="about-vision__content">
            <SectionHeader
              kicker="Our vision"
              title="Building the Future of Intelligent Grocery Shopping"
            />
            <p className="about-vision__description">
              Our vision is to evolve QuickCart AI into a reliable, intelligent
              shopping companion that understands what people need, discovers suitable
              products and helps them make better shopping decisions.
            </p>
            <ul className="about-vision__list">
              {commitments.map((item, index) => (
                <li key={index} className="about-vision__list-item">
                  <ShieldCheck size={14} className="about-vision__list-icon" />
                  <span>{item.label}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </Section>

      {/* ===== Section 7 — Future Roadmap ===== */}
      <Section className="about-roadmap">
        <div className="qc-container about-section-container">
          <SectionHeader
            kicker="Future roadmap"
            title="What's Coming Next?"
            description={
              "These are planned or aspirational features, not completed work. " +
              "No planned integration, checkout or feature is implied to be available."
            }
          />
          <div className="about-roadmap-grid">
            {roadmap.map((stage) => (
              <article key={stage.stage} className={`about-roadmap-stage ${stage.stage.includes("Near-Term") ? "near-term" : stage.stage.includes("Next-Stage") ? "next-stage" : "long-term"}`}>
                <div className="about-roadmap-stage__head">
                  <span className="about-roadmap-stage__label">{stage.label}</span>
                  <h5 className="about-roadmap-stage__title">{stage.stage}</h5>
                </div>
                <ul className="about-roadmap-list">
                  {stage.items.map((item, index) => (
                    <li key={index} className="about-roadmap-list__item">
                      <span className="about-roadmap-list__number">{index + 1}</span>
                      <span className="about-roadmap-list__text">{item}</span>
                    </li>
                  ))}
                </ul>
              </article>
            ))}
          </div>
          <p className="about-roadmap__note">
            Roadmap items are subject to change based on retailer API capabilities,
            permissions and technical feasibility. Nothing here is a commitment to ship.
          </p>
        </div>
      </Section>

      {/* ===== Section 8 — Our Commitment ===== */}
      <Section sm className="about-commitment">
        <div className="qc-container about-section-container">
          <SectionHeader kicker="Our commitment" title="Making Everyday Shopping Simpler" />
          <div className="about-commitment-grid">
            {commitments.map((item, index) => (
              <article key={index} className="about-commitment-card">
                <span className="about-commitment-card__number">{index + 1}</span>
                <p className="about-commitment-card__text">{item.label}</p>
              </article>
            ))}
          </div>
        </div>
      </Section>

      {/* ===== Section 9 — Final CTA ===== */}
      <Section className="about-cta">
        <div className="qc-container about-cta__container">
          <div className="about-cta__content">
            <h2 className="about-cta__title">Ready to Shop Smarter?</h2>
            <p className="about-cta__description">
              Discover a simpler way to turn everyday needs into organized shopping
              baskets.
            </p>
            <div className="about-cta__actions">
              <Link to="/ask-quickcart" className="qc-btn qc-btn--primary qc-btn--md">
                Try QuickCart AI <ArrowRight size={15} />
              </Link>
            </div>
          </div>
        </div>
      </Section>
    </div>
  )
}
