'use client'

import { useState, useEffect } from 'react'
import Image from 'next/image'
import Link from 'next/link'
import {
  CheckCircle2,
  ArrowRight,
  MapPin,
  ShieldCheck,
  Cpu,
  BarChart3,
} from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { PriorityBadge } from '@/components/priority-badge'
import { CATEGORY_ICONS } from '@/components/category-icon'
import { cn } from '@/lib/utils'
import type { Category, Priority } from '@/lib/demo-data'

// Demo result — in a real app this would come from the AI API response
const DEMO_RESULT = {
  image: '/images/pothole.jpg',
  category: 'Pothole' as Category,
  priority: 'High' as Priority,
  confidence: 94,
  location: 'MG Road, Bengaluru',
  description:
    'A large pothole detected on the main arterial road. Significant road surface damage posing risk to vehicles and pedestrians.',
  authority: 'Bruhat Bengaluru Mahanagara Palike (BBMP) – Roads Division',
  issueId: 'ISS-' + Math.floor(1000 + Math.random() * 9000),
}

const confidenceColor = (score: number) => {
  if (score >= 90) return 'text-green-400'
  if (score >= 70) return 'text-amber-400'
  return 'text-red-400'
}

export default function ResultPage() {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const t = setTimeout(() => setVisible(true), 200)
    return () => clearTimeout(t)
  }, [])

  const result = DEMO_RESULT
  const CategoryIcon = CATEGORY_ICONS[result.category]

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div
          className={cn(
            'mx-auto max-w-4xl px-4 py-12 md:py-16 transition-all duration-500',
            visible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'
          )}
        >
          {/* Success header */}
          <div className="flex items-start gap-3 rounded-xl border border-green-500/20 bg-green-500/5 px-5 py-4 mb-8">
            <CheckCircle2 className="h-5 w-5 text-green-400 shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-semibold text-green-400">
                Issue Analyzed Successfully
              </p>
              <p className="text-xs text-muted-foreground mt-0.5">
                Report ID: <span className="font-mono text-foreground">{result.issueId}</span> — Routed to authority.
              </p>
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            {/* Left — image */}
            <div className="flex flex-col gap-4">
              <div className="rounded-xl border border-border overflow-hidden bg-secondary">
                <div className="relative h-64 w-full">
                  <Image
                    src={result.image}
                    alt={result.category}
                    fill
                    className="object-cover"
                    sizes="(max-width: 768px) 100vw, 50vw"
                    priority
                  />
                </div>
                <div className="p-3 flex items-center justify-between border-t border-border">
                  <p className="text-xs text-muted-foreground">Uploaded image</p>
                  <p className="text-xs text-muted-foreground flex items-center gap-1">
                    <MapPin className="h-3 w-3" />
                    {result.location}
                  </p>
                </div>
              </div>

              {/* Description */}
              <div className="rounded-xl border border-border bg-card p-5">
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
                  AI Description
                </p>
                <p className="text-sm text-foreground leading-relaxed">
                  {result.description}
                </p>
              </div>
            </div>

            {/* Right — analysis */}
            <div className="flex flex-col gap-4">

              {/* Category */}
              <div className="rounded-xl border border-border bg-card p-5 flex items-center gap-4">
                <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-primary/10">
                  <CategoryIcon className="h-6 w-6 text-primary" />
                </span>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                    Detected Category
                  </p>
                  <p className="text-xl font-bold text-foreground mt-0.5">
                    {result.category}
                  </p>
                </div>
                <span className="ml-auto flex items-center gap-1">
                  <Cpu className="h-3 w-3 text-primary" />
                  <span className="text-xs text-primary">AI</span>
                </span>
              </div>

              {/* Priority */}
              <div className="rounded-xl border border-border bg-card p-5 flex items-center gap-4">
                <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-primary/10">
                  <BarChart3 className="h-6 w-6 text-primary" />
                </span>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                    Priority Level
                  </p>
                  <div className="mt-1.5">
                    <PriorityBadge priority={result.priority} />
                  </div>
                </div>
              </div>

              {/* Confidence */}
              <div className="rounded-xl border border-border bg-card p-5">
                <div className="flex items-center justify-between mb-3">
                  <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                    Confidence Score
                  </p>
                  <span
                    className={cn(
                      'text-lg font-bold font-mono',
                      confidenceColor(result.confidence)
                    )}
                  >
                    {result.confidence}%
                  </span>
                </div>
                <div className="h-2 w-full rounded-full bg-secondary overflow-hidden">
                  <div
                    className="h-full rounded-full bg-primary transition-all duration-1000"
                    style={{ width: visible ? `${result.confidence}%` : '0%' }}
                  />
                </div>
                <p className="text-xs text-muted-foreground mt-2">
                  High confidence — reliable detection
                </p>
              </div>

              {/* Authority */}
              <div className="rounded-xl border border-border bg-card p-5 flex items-start gap-4">
                <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-green-500/10">
                  <ShieldCheck className="h-6 w-6 text-green-400" />
                </span>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                    Routed to Authority
                  </p>
                  <p className="text-sm font-medium text-foreground mt-1">
                    {result.authority}
                  </p>
                  <p className="text-xs text-muted-foreground mt-1">
                    Status: <span className="text-indigo-400 font-medium">Sent to Authority</span>
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="mt-8 flex flex-col sm:flex-row gap-3">
            <Link
              href="/dashboard"
              className="flex items-center justify-center gap-2 rounded-lg bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90"
            >
              View My Dashboard
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href="/report"
              className="flex items-center justify-center gap-2 rounded-lg border border-border bg-secondary px-6 py-3 text-sm font-semibold text-foreground transition-colors hover:border-primary/40"
            >
              Report Another Issue
            </Link>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
