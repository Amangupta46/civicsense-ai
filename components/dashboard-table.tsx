'use client'

import { useState } from 'react'
import Image from 'next/image'
import { ArrowUpDown, MapPin } from 'lucide-react'
import { PriorityBadge } from './priority-badge'
import { StatusBadge } from './status-badge'
import type { Issue, Priority, Status } from '@/lib/demo-data'
import { cn } from '@/lib/utils'

const PRIORITY_ORDER: Record<Priority, number> = { High: 0, Medium: 1, Low: 2 }

interface DashboardTableProps {
  issues: Issue[]
  showStatusUpdate?: boolean
  onStatusChange?: (id: string, status: Status) => void
}

export function DashboardTable({
  issues,
  showStatusUpdate,
  onStatusChange,
}: DashboardTableProps) {
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('asc')

  const sorted = [...issues].sort((a, b) => {
    const diff = PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority]
    return sortDir === 'asc' ? diff : -diff
  })

  return (
    <div className="overflow-x-auto rounded-xl border border-border">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border bg-secondary/40">
            <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Issue
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Category
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-muted-foreground">
              <button
                onClick={() => setSortDir(sortDir === 'asc' ? 'desc' : 'asc')}
                className="flex items-center gap-1 hover:text-foreground transition-colors"
              >
                Priority
                <ArrowUpDown className="h-3 w-3" />
              </button>
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Location
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Status
            </th>
            {showStatusUpdate && (
              <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-muted-foreground">
                Actions
              </th>
            )}
          </tr>
        </thead>
        <tbody>
          {sorted.map((issue, i) => (
            <tr
              key={issue.id}
              className={cn(
                'border-b border-border last:border-0 transition-colors hover:bg-secondary/30',
                i % 2 === 0 ? 'bg-background' : 'bg-card'
              )}
            >
              {/* Image + ID */}
              <td className="px-4 py-3">
                <div className="flex items-center gap-3">
                  <div className="relative h-10 w-14 shrink-0 overflow-hidden rounded-md bg-secondary">
                    <Image
                      src={issue.image}
                      alt={issue.category}
                      fill
                      className="object-cover"
                      sizes="56px"
                    />
                  </div>
                  <div>
                    <p className="font-medium text-foreground">{issue.id}</p>
                    <p className="text-xs text-muted-foreground">
                      {new Date(issue.reportedAt).toLocaleDateString('en-US', {
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric',
                      })}
                    </p>
                  </div>
                </div>
              </td>

              {/* Category */}
              <td className="px-4 py-3 text-foreground">{issue.category}</td>

              {/* Priority */}
              <td className="px-4 py-3">
                <PriorityBadge priority={issue.priority} />
              </td>

              {/* Location */}
              <td className="px-4 py-3">
                <span className="flex items-center gap-1 text-muted-foreground">
                  <MapPin className="h-3 w-3 shrink-0" />
                  {issue.location}
                </span>
              </td>

              {/* Status */}
              <td className="px-4 py-3">
                <StatusBadge status={issue.status} />
              </td>

              {/* Actions */}
              {showStatusUpdate && (
                <td className="px-4 py-3">
                  <select
                    value={issue.status}
                    onChange={(e) =>
                      onStatusChange?.(issue.id, e.target.value as Status)
                    }
                    className="rounded-md border border-border bg-secondary px-2 py-1 text-xs text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
                  >
                    <option value="Pending">Pending</option>
                    <option value="Sent to Authority">Sent to Authority</option>
                    <option value="Resolved">Resolved</option>
                  </select>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
