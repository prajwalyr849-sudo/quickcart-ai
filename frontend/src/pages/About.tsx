import { BrainCircuit, Code2, Database, Leaf, ListChecks, SearchCheck, ShoppingBasket, Sparkles } from "lucide-react"
import "./About.css"

const team = [
  {
    name: "Prajwal Y R",
    role: "Project Lead & Semantic Product Intelligence",
    description: "Leading project development, semantic product matching and frontend experience.",
    initials: "PY",
  },
  {
    name: "Shalim Raj HR",
    role: "Grocery Understanding",
    description: "Working on ingredient understanding, quantity normalization and grocery processing.",
    initials: "SR",
  },
  {
    name: "Suhas SN",
    role: "Input Intelligence",
    description: "Developing natural-language input processing and intelligent user request understanding.",
    initials: "SS",
  },
  {
    name: "Yashas",
    role: "Basket Optimization",
    description: "Working on intelligent basket optimization and shopping basket integration.",
    initials: "YA",
  },
]

const technologies = [
  { name: "Python", detail: "Backend", icon: Code2, implemented: true },
  { name: "FastAPI", detail: "REST API", icon: Database, implemented: true },
  { name: "React", detail: "Frontend", icon: Leaf, implemented: true },
  { name: "TypeScript", detail: "Frontend types", icon: Code2, implemented: true },
  { name: "Vite", detail: "Development and build", icon: Sparkles, implemented: true },
  { name: "Zustand", detail: "Basket state", icon: ShoppingBasket, implemented: true },
  { name: "NLP", detail: "Recipe/input parsing", icon: ListChecks, implemented: true },
  { name: "Semantic Search", detail: "Provider integration in progress", icon: SearchCheck, implemented: false },
  { name: "FAISS", detail: "Not yet integrated in the active app", icon: Database, implemented: false },
  { name: "Machine Learning", detail: "Planned capability", icon: BrainCircuit, implemented: false },
]

export default function About() {
  return (
    <div className="about-page">
      <section className="about-hero">
        <span className="section-kicker">About QuickCart AI</span>
        <h1>About QuickCart AI</h1>
        <h2>Making everyday grocery shopping intelligent.</h2>
        <p>
          QuickCart AI is an intelligent grocery shopping assistant designed to make everyday shopping smarter,
          simpler and more efficient. It combines natural-language understanding, semantic product intelligence,
          recipe understanding and basket optimization into an organized shopping experience.
        </p>
      </section>

      <section className="mission-section">
        <div>
          <span className="section-kicker">Our Mission</span>
          <h2>Simplify grocery shopping through practical AI.</h2>
        </div>
        <p>
          Our mission is to simplify grocery shopping through practical artificial intelligence. We aim to connect
          everyday cooking needs with intelligent ingredient understanding, relevant grocery products and optimized
          shopping baskets.
        </p>
      </section>

      <section className="team-section">
        <div className="section-heading centered">
          <div>
            <span className="section-kicker">Our Team</span>
            <h2>Meet the Team Behind QuickCart AI</h2>
            <p>Four developers working together to make grocery shopping smarter.</p>
          </div>
        </div>
        <div className="team-grid">
          {team.map((member) => (
            <article className="team-card" key={member.name}>
              <div className="team-avatar" aria-hidden="true">{member.initials}</div>
              <h3>{member.name}</h3>
              <strong>{member.role}</strong>
              <p>{member.description}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="faculty-section">
        <span className="section-kicker">Faculty Guide</span>
        <div className="faculty-card">
          <div className="team-avatar" aria-hidden="true">SN</div>
          <div>
            <h2>Asst. Prof. Soumya L N</h2>
            <p>QuickCart AI is developed under the guidance of Asst. Prof. Soumya L N.</p>
          </div>
        </div>
      </section>

      <section className="technology-section">
        <div className="section-heading">
          <div>
            <span className="section-kicker">Technology</span>
            <h2>Built with a practical product stack</h2>
          </div>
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

      <section className="vision-section">
        <span className="section-kicker light">Project Vision</span>
        <h2>Making Everyday Grocery Shopping Intelligent</h2>
        <p>
          We envision a grocery shopping experience where users can simply describe what they need, discover relevant
          products and build smarter shopping baskets with the help of AI.
        </p>
      </section>
    </div>
  )
}
