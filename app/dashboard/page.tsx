'use client'

import { useState, useMemo } from 'react'
import Link from 'next/link'
import { Plus, ListFilter } from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { IssueCard } from '@/components/issue-card'
import { PriorityBadge } from '@/components/priority-badge'
import { StatusBadge } from '@/components/status-badge'
import { DEMO_ISSUES } from '@/lib/demo-data'
import type { Priority, Status, Category } from '@/lib/demo-data'
import { cn } from '@/lib/utils'

const CATEGORIES: (Category | 'All')[] = [
  'All',
  'Pothole',
  'Garbage',
  'Broken Streetlight',
  'Waterlogging',
  'Damaged Road',
]
const PRIORITIES: (Priority | 'All')[] = ['All', 'High', 'Medium', 'Low']

const stats = [
  {
    label: 'Total Reports',
    value: DEMO_ISSUES.length,
    color: 'text-foreground',
  },
  {
    label: 'Pending',
    value: DEMO_ISSUES.filter((i) => i.status === 'Pending').length,
    color: 'text-amber-400',
  },
  {
    label: 'Sent to Authority',
    value: DEMO_ISSUES.filter((i) => i.status === 'Sent to Authority').length,
    color: 'text-indigo-400',
  },
  {
    label: 'Resolved',
    value: DEMO_ISSUES.filter((i) => i.status === 'Resolved').length,
    color: 'text-green-400',
  },
]

export default function DashboardPage() {
  const [category, setCategory] = useState<Category | 'All'>('All')
  const [priority, setPriority] = useState<Priority | 'All'>('All')

  const filtered = useMemo(() => {
    return DEMO_ISSUES.filter((issue) => {
      const matchCat = category === 'All' || issue.category === category
      const matchPri = priority === 'All' || issue.priority === priority
      return matchCat && matchPri
    })
  }, [category, priority])

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-12 md:py-16">

          {/* Header */}
          <div className="flex items-start justify-between gap-4 mb-8 flex-wrap">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-primary mb-1">
                My Reports
              </p>
              <h1 className="text-3xl font-bold text-foreground">Dashboard</h1>
              <p className="text-muted-foreground mt-1">
                Track all your reported civic issues.
              </p>
            </div>
            <Link
              href="/report"
              className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90"
            >
              <Plus className="h-4 w-4" />
              New Report
            </Link>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            {stats.map((s) => (
              <div
                key={s.label}
                className="rounded-xl border border-border bg-card p-5 text-center"
              >
                <p className={cn('text-2xl font-bold', s.color)}>{s.value}</p>
                <p className="text-xs text-muted-foreground mt-1">{s.label}</p>
              </div>
            ))}
          </div>

          {/* Filters */}
          <div className="flex flex-col sm:flex-row gap-4 mb-6">
            <div className="flex items-center gap-2">
              <ListFilter className="h-4 w-4 text-muted-foreground shrink-0" />
              <span className="text-sm text-muted-foreground">Filter by:</span>
            </div>

            {/* Category filter */}
            <div className="flex flex-wrap gap-2">
              {CATEGORIES.map((cat) => (
                <button
                  key={cat}
                  onClick={() => setCategory(cat)}
                  className={cn(
                    'rounded-full border px-3 py-1 text-xs font-medium transition-colors',
                    category === cat
                      ? 'border-primary bg-primary/10 text-primary'
                      : 'border-border text-muted-foreground hover:border-primary/40 hover:text-foreground'
                  )}
                >
                  {cat}
                </button>
              ))}
            </div>

            {/* Priority filter */}
            <div className="flex flex-wrap gap-2 sm:ml-auto">
              {PRIORITIES.map((pri) => (
                <button
                  key={pri}
                  onClick={() => setPriority(pri)}
                  className={cn(
                    'rounded-full border px-3 py-1 text-xs font-medium transition-colors',
                    priority === pri
                      ? 'border-primary bg-primary/10 text-primary'
                      : 'border-border text-muted-foreground hover:border-primary/40 hover:text-foreground'
                  )}
                >
                  {pri === 'All' ? (
                    'All Priority'
                  ) : (
                    <PriorityBadge priority={pri as Priority} />
                  )}
                </button>
              ))}
            </div>
          </div>

          {/* Results count */}
          <p className="text-xs text-muted-foreground mb-4">
            Showing {filtered.length} of {DEMO_ISSUES.length} issues
          </p>

          {/* Cards grid */}
          {filtered.length > 0 ? (
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {filtered.map((issue) => (
                <IssueCard key={issue.id} issue={issue} />
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center rounded-xl border border-border bg-card py-20 text-center">
              <p className="text-muted-foreground text-sm">
                No issues match the selected filters.
              </p>
              <button
                onClick={() => { setCategory('All'); setPriority('All') }}
                className="mt-3 text-sm text-primary hover:underline"
              >
                Clear filters
              </button>
            </div>
          )}
        </div>
      </main>
      <Footer />
    </div>
  )
}
