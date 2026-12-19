// Pure UI helpers for the Event Planner page. No DOM, no network.

export const EVENT_PLAN_FALLBACK_ERROR =
  "Unable to generate event plan. Please check your connection and try again."

/**
 * Split a free-text list of supplies on commas, semicolons and newlines.
 * Trims entries, drops blanks and removes duplicates while keeping order.
 */
export function parseExistingSupplies(text: string): string[] {
  if (!text) return []
  const seen = new Set<string>()
  const result: string[] = []
  for (const raw of text.split(/[,;\n\r]+/)) {
    const item = raw.trim()
    if (!item || seen.has(item)) continue
    seen.add(item)
    result.push(item)
  }
  return result
}

function formatValidationDetail(detail: unknown): string | null {
  if (typeof detail === "string") return detail.trim() || null
  if (Array.isArray(detail)) {
    const parts: string[] = []
    for (const entry of detail) {
      if (typeof entry === "string") {
        if (entry.trim()) parts.push(entry.trim())
        continue
      }
      if (!entry || typeof entry !== "object") continue
      const record = entry as { loc?: unknown; msg?: unknown }
      const loc = Array.isArray(record.loc)
        ? record.loc
            .map((segment) => String(segment))
            .filter((segment) => segment && segment !== "body")
            .join(".")
        : ""
      const msg = typeof record.msg === "string" ? record.msg.trim() : ""
      if (loc && msg) parts.push(`${loc}: ${msg}`)
      else if (msg) parts.push(msg)
      else if (loc) parts.push(loc)
    }
    return parts.length > 0 ? parts.join("; ") : null
  }
  if (detail && typeof detail === "object") {
    try {
      return JSON.stringify(detail)
    } catch {
      return null
    }
  }
  return null
}

/**
 * Turn any thrown value from planEvent() into a user-facing message that
 * preserves backend validation details where available.
 */
export function describeEventPlanError(error: unknown): string {
  if (error === null || error === undefined) return EVENT_PLAN_FALLBACK_ERROR
  const raw =
    error instanceof Error
      ? error.message
      : typeof error === "string"
        ? error
        : String(error)
  const message = raw.trim()
  if (!message) return EVENT_PLAN_FALLBACK_ERROR

  const match = /^API request failed \((\d+)\):\s*([\s\S]*)$/i.exec(message)
  if (!match) {
    return `Unable to generate event plan: ${message}`
  }

  const status = Number(match[1])
  const body = match[2].trim()

  if (status === 404) {
    return (
      "Unable to generate event plan (HTTP 404): the event-plan API route " +
      "(/api/v1/event-plan) was not found. Make sure the backend is running the latest version."
    )
  }

  let detailText: string | null = null
  if (body) {
    try {
      const parsed = JSON.parse(body) as { detail?: unknown; message?: unknown }
      detailText =
        formatValidationDetail(parsed?.detail) ??
        formatValidationDetail(parsed?.message) ??
        body
    } catch {
      detailText = body
    }
  }

  if (!detailText) {
    return `Unable to generate event plan (HTTP ${status}). Please try again.`
  }
  return `Unable to generate event plan (HTTP ${status}): ${detailText}`
}
