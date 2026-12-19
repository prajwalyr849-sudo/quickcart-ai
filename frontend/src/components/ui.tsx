/* QuickCart AI — Shared UI primitives */
import type { SVGProps } from "react"

type ButtonVariant = "primary" | "secondary" | "ghost"

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant
  size?: "sm" | "md"
  block?: boolean
  loading?: boolean
  children?: React.ReactNode
}

export function Button({
  variant = "primary",
  size = "md",
  block = false,
  loading = false,
  className = "",
  disabled,
  onClick,
  children,
  ...props
}: ButtonProps) {
  const classes = [
    "qc-btn",
    `qc-btn--${variant}`,
    size === "sm" ? "qc-btn--sm" : "",
    block ? "qc-btn--block" : "",
    className,
  ].filter(Boolean).join(" ")

  return (
    <button className={classes} disabled={disabled || loading} onClick={onClick} aria-busy={loading} {...props}>
      {loading && <span className="qc-btn__spinner" aria-hidden="true" style={{ display: "inline-flex", alignItems: "center", justifyContent: "center", width: 16, height: 16, border: "2px solid rgba(255,255,255,0.35)", borderRadius: "50%", borderTopColor: "#fff", animation: "qcSpin 0.8s linear infinite" }} />}
      {!loading && children}
    </button>
  )
}

interface CardProps {
  children?: React.ReactNode
  raised?: boolean
  className?: string
}

export function Card({ children, raised = false, className = "" }: CardProps) {
  return (
    <article className={["qc-card", raised ? "qc-card--raised" : "", className].filter(Boolean).join(" ")}>
      {children}
    </article>
  )
}

interface CardBodyProps { children?: React.ReactNode; className?: string }
export function CardBody({ children, className = "" }: CardBodyProps) {
  return <div className={["qc-card__body", className].filter(Boolean).join(" ")}>{children}</div>
}

interface CardImageProps { src?: string; alt?: string; height?: number; className?: string }
export function CardImage({ src, alt = "", height = 200, className = "" }: CardImageProps) {
  return (
    <div className={["qc-card__image", className].filter(Boolean).join(" ")} style={{ height }}>
      {src ? (
        <img className="qc-img" src={src} alt={alt} loading="lazy" onError={(e) => { (e.target as HTMLImageElement).src = "" }} />
      ) : (
        <div className="qc-card__image--placeholder">Image unavailable</div>
      )}
    </div>
  )
}

interface BadgeProps { children?: React.ReactNode; variant?: "live" | "sample" | "demo"; className?: string }
export function Badge({ children, variant = "sample", className = "" }: BadgeProps) {
  return <span className={["qc-badge", `qc-badge--${variant}`, className].filter(Boolean).join(" ")}>{children}</span>
}

interface StatusProps { children?: React.ReactNode; kind?: "matched" | "low_confidence" | "unmatched" | "implemented" | "planned"; className?: string }
export function Status({ children, kind = "matched", className = "" }: StatusProps) {
  return <span className={["qc-status", `qc-status--${kind}`, className].filter(Boolean).join(" ")}>{children}</span>
}

interface SectionHeaderProps {
  kicker?: string
  title?: string
  description?: string
  centered?: boolean
  action?: React.ReactNode
}

export function SectionHeader({ kicker, title, description, centered = false, action }: SectionHeaderProps) {
  return (
    <div className={["qc-section-header", centered ? "qc-section-header--centered" : ""].join(" ")}>
      <div className="qc-section-header__text">
        {kicker && <span className="qc-kicker">{kicker}</span>}
        {title && <h2 className="qc-heading">{title}</h2>}
        {description && <p>{description}</p>}
      </div>
      {action && <div>{action}</div>}
    </div>
  )
}

interface EmptyStateProps { title?: string; description?: string; icon?: React.ReactNode; error?: boolean; className?: string }
export function EmptyState({ title, description, icon, error = false, className = "" }: EmptyStateProps) {
  return (
    <div className={["qc-empty", error ? "qc-empty--error" : "", className].filter(Boolean).join(" ")}>
      {icon ?? <span className="qc-empty__icon">&#128220;</span>}
      {title && <h2>{title}</h2>}
      {description && <p>{description}</p>}
    </div>
  )
}

interface SourceTagProps { source?: "live" | "sample"; className?: string }
export function SourceTag({ source = "sample", className = "" }: SourceTagProps) {
  return <span className={["qc-source-tag", `qc-source-tag--${source}`, className].filter(Boolean).join(" ")}>{source === "live" ? "Live" : "Sample"}</span>
}

interface DemoBannerProps { label?: string; subtitle?: string; message?: string; notice?: string; icon?: React.ReactNode }
export function DemoBanner({ label = "DEMO MODE", subtitle, message, notice, icon }: DemoBannerProps) {
  return (
    <section className="qc-demo-banner" role="status">
      <div className="qc-demo-banner__icon" aria-hidden="true">{icon}</div>
      <div className="qc-demo-banner__content">
        <div className="qc-demo-banner__header">
          <span className="qc-demo-banner__label">{label}</span>
          {subtitle && <span className="qc-demo-banner__subtitle">{subtitle}</span>}
        </div>
        {message && <p className="qc-demo-banner__message">{message}</p>}
        {notice && <p className="qc-demo-banner__notice">{notice}</p>}
      </div>
    </section>
  )
}

interface IconProps extends SVGProps<SVGSVGElement> { children?: React.ReactNode }
export function Icon({ children, ...props }: IconProps) {
  return <svg {...props}>{children}</svg>
}

/* Section wrapper */
interface SectionProps { children?: React.ReactNode; tight?: boolean; sm?: boolean; className?: string }
export function Section({ children, tight = false, sm = false, className = "" }: SectionProps) {
  return <section className={["qc-section", tight ? "qc-section--tight" : "", sm ? "qc-section--sm" : "", className].filter(Boolean).join(" ")}>{children}</section>
}

/* Grid helpers via inline classes are defined in ui.css; this just exports a generic grid */
interface GridProps { children?: React.ReactNode; cols?: string; gap?: string; className?: string }
export function Grid({ children, cols, gap, className = "" }: GridProps) {
  const style: React.CSSProperties = {}
  if (cols) style.gridTemplateColumns = cols
  if (gap) style.gap = gap
  return <div style={style} className={["qc-grid", className].filter(Boolean).join(" ")}>{children}</div>
}
