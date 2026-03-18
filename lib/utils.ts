import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/**
 * Format a date string/Date into a locale-stable representation.
 *
 * We pin `locale = 'en-GB'` and explicit `options` so that the output is
 * IDENTICAL on the Node.js server and in the browser, regardless of the
 * user's system locale — preventing React hydration mismatches.
 *
 * Output examples:
 *   "07 Mar 2025"
 *   "16 Mar 2026"
 */
export function formatDate(value: string | Date): string {
  const date = typeof value === 'string' ? new Date(value) : value
  if (isNaN(date.getTime())) return '—'
  return date.toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

/**
 * Format a date as a relative label for display in cards.
 * Falls back to formatDate if the date is older than 7 days.
 * NOTE: Only call this inside a Client Component — the result is
 * time-of-render dependent and NOT safe for SSR hydration.
 */
export function formatRelativeDate(value: string | Date): string {
  const date = typeof value === 'string' ? new Date(value) : value
  if (isNaN(date.getTime())) return '—'

  const now = Date.now()
  const diff = now - date.getTime()
  const minute = 60_000
  const hour = 60 * minute
  const day = 24 * hour

  if (diff < minute) return 'just now'
  if (diff < hour) return `${Math.floor(diff / minute)}m ago`
  if (diff < day) return `${Math.floor(diff / hour)}h ago`
  if (diff < 7 * day) return `${Math.floor(diff / day)}d ago`
  return formatDate(date)
}
