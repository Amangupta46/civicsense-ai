'use client'

import { useState, useMemo } from 'react'
import Link from 'next/link'
import {
  BarChart3,
  AlertTriangle,
  CheckCircle2,
  Clock,
  MapPin,
  ShieldCheck,
  ArrowUpDown,
  Search,
} from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { DashboardTable } from '@/components/dashboard-table'
import { DEMO_ISSUES } from '@/lib/demo-data'
import type { Status } from '@/lib/demo-data'
import { cn } from '@/lib/utils'

const MAP_PINS = [
  { x: 38, y: 55, label: 'ISS-001', priority: 'High' },
  { x: 62, y: 30, label: 'ISS-002', priority: 'Medium' },
  { x: 72, y: 62, label: 'ISS-003', priority: 'Low' },
  { x: 28, y: 40, label: 'ISS-004', priority: 'High' },
  { x: 52, y: 48, label: 'ISS-005', priority: 'Medium' },
] as const

const pinColor: Record<string, string> = {
  High: '#EF4444',
  Medium: '#F59E0B',
  Low: '#22C55E',
}

export default function AdminPage() {
  const [issues, setIssues] = useState(DEMO_ISSUES)
  const [search, setSearch] = useState('')

  const handleStatusChange = (id: string, status: Status) => {
    setIssues((prev) =>
      prev.map((issue) => (issue.id === id ? { ...issue, status } : issue))
    )
  }

  const filtered = useMemo(() => {
    if (!search.trim()) return issues
    const q = search.toLowerCase()
    return issues.filter(
      (i) =>
        i.id.toLowerCase().includes(q) ||
        i.category.toLowerCase().includes(q) ||
        i.location.toLowerCase().includes(q)
    )
  }, [issues, search])

  const stats = [
    {
      icon: BarChart3,
      label: 'Total Issues',
      value: issues.length,
      color: 'text-primary',
      bg: 'bg-primary/10',
    },
    {
      icon: AlertTriangle,
      label: 'High Priority',
      value: issues.filter((i) => i.priority === 'High').length,
      color: 'text-red-400',
      bg: 'bg-red-500/10',
    },
    {
      icon: Clock,
      label: 'Pending',
      value: issues.filter((i) => i.status === 'Pending').length,
      color: 'text-amber-400',
      bg: 'bg-amber-500/10',
    },
    {
      icon: CheckCircle2,
      label: 'Resolved',
      value: issues.filter((i) => i.status === 'Resolved').length,
      color: 'text-green-400',
      bg: 'bg-green-500/10',
    },
  ]

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-12 md:py-16">

          {/* Header */}
          <div className="flex items-start justify-between gap-4 mb-8 flex-wrap">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <ShieldCheck className="h-4 w-4 text-primary" />
                <p className="text-xs font-semibold uppercase tracking-wider text-primary">
                  Authority View
                </p>
              </div>
              <h1 className="text-3xl font-bold text-foreground">
                Admin Dashboard
              </h1>
              <p className="text-muted-foreground mt-1">
                Manage and update all reported civic issues.
              </p>
            </div>
            <div className="flex items-center gap-2 rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1.5 text-xs font-medium text-amber-400">
              <span className="h-1.5 w-1.5 rounded-full bg-amber-400 animate-pulse" />
              Live Admin Access
            </div>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            {stats.map((s) => (
              <div
                key={s.label}
                className="rounded-xl border border-border bg-card p-5 flex items-center gap-4"
              >
                <span className={cn('flex h-10 w-10 shrink-0 items-center justify-center rounded-lg', s.bg)}>
                  <s.icon className={cn('h-5 w-5', s.color)} />
                </span>
                <div>
                  <p className={cn('text-2xl font-bold', s.color)}>{s.value}</p>
                  <p className="text-xs text-muted-foreground">{s.label}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Map placeholder */}
          <div className="rounded-xl border border-border bg-card mb-8 overflow-hidden">
            <div className="flex items-center justify-between px-5 py-3.5 border-b border-border">
              <div className="flex items-center gap-2">
                <MapPin className="h-4 w-4 text-primary" />
                <p className="text-sm font-semibold text-foreground">Issue Location Map</p>
              </div>
              <p className="text-xs text-muted-foreground">Demo visualization</p>
            </div>
            <div className="relative h-56 bg-[#0f1117] overflow-hidden">
              {/* Grid lines */}
              <svg className="absolute inset-0 w-full h-full opacity-10" xmlns="http://www.w3.org/2000/svg">
                <defs>
                  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
                    <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#6366F1" strokeWidth="0.5" />
                  </pattern>
                </defs>
                <rect width="100%" height="100%" fill="url(#grid)" />
              </svg>
              {/* City outline placeholder */}
              <svg className="absolute inset-0 w-full h-full opacity-20" viewBox="0 0 100 70" preserveAspectRatio="none">
                <ellipse cx="50" cy="35" rx="35" ry="22" fill="none" stroke="#6366F1" strokeWidth="0.5" />
                <ellipse cx="50" cy="35" rx="22" ry="14" fill="none" stroke="#6366F1" strokeWidth="0.3" />
              </svg>
              {/* Pins */}
              {MAP_PINS.map((pin) => (
                <div
                  key={pin.label}
                  className="absolute flex flex-col items-center gap-0.5 -translate-x-1/2 -translate-y-full cursor-pointer group"
                  style={{ left: `${pin.x}%`, top: `${pin.y}%` }}
                >
                  <div
                    className="text-xs font-medium px-1.5 py-0.5 rounded shadow opacity-0 group-hover:opacity-100 transition-opacity bg-card border border-border text-foreground whitespace-nowrap"
                  >
                    {pin.label}
                  </div>
                  <MapPin
                    className="h-5 w-5 drop-shadow-lg"
                    style={{ color: pinColor[pin.priority] }}
                  />
                </div>
              ))}
              {/* Legend */}
              <div className="absolute bottom-3 right-3 flex items-center gap-3 rounded-lg border border-border bg-card/80 backdrop-blur-sm px-3 py-2">
                {(['High', 'Medium', 'Low'] as const).map((p) => (
                  <span key={p} className="flex items-center gap-1 text-xs text-muted-foreground">
                    <span className="h-2 w-2 rounded-full" style={{ backgroundColor: pinColor[p] }} />
                    {p}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Table section */}
          <div className="flex flex-col gap-4">
            <div className="flex items-center justify-between gap-4 flex-wrap">
              <h2 className="text-lg font-semibold text-foreground">
                All Reported Issues
              </h2>
              {/* Search */}
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Search by ID, category, location..."
                  className="rounded-lg border border-border bg-secondary pl-9 pr-4 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/50 w-72"
                />
              </div>
            </div>
            <DashboardTable
              issues={filtered}
              showStatusUpdate
              onStatusChange={handleStatusChange}
            />
            {filtered.length === 0 && (
              <p className="text-center text-sm text-muted-foreground py-6">
                No issues match your search.
              </p>
            )}
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
