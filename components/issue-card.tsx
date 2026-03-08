import Image from 'next/image'
import { MapPin, Calendar } from 'lucide-react'
import { PriorityBadge } from './priority-badge'
import { StatusBadge } from './status-badge'
import { CATEGORY_ICONS } from './category-icon'
import type { Issue } from '@/lib/demo-data'
import { cn } from '@/lib/utils'

interface IssueCardProps {
  issue: Issue
  className?: string
}

export function IssueCard({ issue, className }: IssueCardProps) {
  const Icon = CATEGORY_ICONS[issue.category]

  return (
    <div
      className={cn(
        'group rounded-xl border border-border bg-card overflow-hidden transition-all hover:border-primary/40 hover:shadow-lg hover:shadow-primary/5',
        className
      )}
    >
      {/* Image */}
      <div className="relative h-40 w-full overflow-hidden bg-secondary">
        <Image
          src={issue.image}
          alt={issue.category}
          fill
          className="object-cover transition-transform duration-300 group-hover:scale-105"
          sizes="(max-width: 768px) 100vw, 400px"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
        <div className="absolute bottom-2 left-2">
          <PriorityBadge priority={issue.priority} />
        </div>
      </div>

      {/* Content */}
      <div className="p-4 flex flex-col gap-2">
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-primary/10">
              <Icon className="h-4 w-4 text-primary" />
            </span>
            <div>
              <p className="text-sm font-medium text-foreground leading-tight">
                {issue.category}
              </p>
              <p className="text-xs text-muted-foreground">{issue.id}</p>
            </div>
          </div>
          <StatusBadge status={issue.status} />
        </div>

        <p className="text-xs text-muted-foreground line-clamp-2 leading-relaxed">
          {issue.description}
        </p>

        <div className="flex items-center gap-3 pt-1">
          <span className="flex items-center gap-1 text-xs text-muted-foreground">
            <MapPin className="h-3 w-3" />
            {issue.location}
          </span>
          <span className="flex items-center gap-1 text-xs text-muted-foreground ml-auto">
            <Calendar className="h-3 w-3" />
            {new Date(issue.reportedAt).toLocaleDateString()}
          </span>
        </div>
      </div>
    </div>
  )
}
