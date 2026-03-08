import { cn } from '@/lib/utils'
import type { Status } from '@/lib/demo-data'

const config: Record<Status, { label: string; className: string }> = {
  Pending: {
    label: 'Pending',
    className: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  },
  'Sent to Authority': {
    label: 'Sent to Authority',
    className: 'bg-indigo-500/15 text-indigo-400 border-indigo-500/30',
  },
  Resolved: {
    label: 'Resolved',
    className: 'bg-green-500/15 text-green-400 border-green-500/30',
  },
}

interface StatusBadgeProps {
  status: Status
  className?: string
}

export function StatusBadge({ status, className }: StatusBadgeProps) {
  const { label, className: badgeClass } = config[status]
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full border px-2 py-0.5 text-xs font-medium',
        badgeClass,
        className
      )}
    >
      {label}
    </span>
  )
}
