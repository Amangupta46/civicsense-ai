import { cn } from '@/lib/utils'
import type { Priority } from '@/lib/demo-data'

const config: Record<Priority, { label: string; className: string }> = {
  High: {
    label: 'High',
    className: 'bg-red-500/15 text-red-400 border-red-500/30',
  },
  Medium: {
    label: 'Medium',
    className: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  },
  Low: {
    label: 'Low',
    className: 'bg-green-500/15 text-green-400 border-green-500/30',
  },
}

interface PriorityBadgeProps {
  priority: Priority
  className?: string
}

export function PriorityBadge({ priority, className }: PriorityBadgeProps) {
  const { label, className: badgeClass } = config[priority]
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
