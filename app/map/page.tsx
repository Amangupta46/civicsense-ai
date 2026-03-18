'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { MapPin, Filter, AlertTriangle, Clock, CheckCircle2, ZoomIn, X, Navigation } from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { cn } from '@/lib/utils'

const MAP_ISSUES = [
  { id: 'ISS-001', type: 'Pothole', lat: 12.9716, lng: 77.5946, priority: 'High', status: 'Sent to Authority', location: 'MG Road, Bengaluru', description: 'Large pothole causing traffic disruption.' },
  { id: 'ISS-002', type: 'Garbage', lat: 28.5355, lng: 77.3910, priority: 'Medium', status: 'Pending', location: 'Sector 21, Noida', description: 'Overflowing garbage bin.' },
  { id: 'ISS-003', type: 'Broken Streetlight', lat: 22.5726, lng: 88.3639, priority: 'Low', status: 'Resolved', location: 'Park Street, Kolkata', description: 'Three streetlights not functioning.' },
  { id: 'ISS-004', type: 'Waterlogging', lat: 19.1136, lng: 72.8697, priority: 'High', status: 'Pending', location: 'Andheri West, Mumbai', description: 'Severe waterlogging.' },
  { id: 'ISS-005', type: 'Damaged Road', lat: 28.6139, lng: 77.2090, priority: 'Medium', status: 'Sent to Authority', location: 'Ring Road, Delhi', description: 'Road surface badly damaged.' },
  { id: 'ISS-006', type: 'Pothole', lat: 17.3850, lng: 78.4867, priority: 'High', status: 'Pending', location: 'Banjara Hills, Hyderabad', description: 'Multiple potholes on main road.' },
]

const FILTER_TYPES = ['All', 'Pothole', 'Garbage', 'Broken Streetlight', 'Waterlogging', 'Damaged Road']
const FILTER_STATUS = ['All', 'Pending', 'Sent to Authority', 'Resolved']

const priorityColor = (p: string) =>
  p === 'High' ? 'bg-red-500' : p === 'Medium' ? 'bg-amber-500' : 'bg-emerald-500'

const statusColor = (s: string) =>
  s === 'Resolved' ? 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' :
  s === 'Sent to Authority' ? 'text-blue-400 bg-blue-500/10 border-blue-500/20' :
  'text-amber-400 bg-amber-500/10 border-amber-500/20'

export default function MapPage() {
  const [filterType, setFilterType] = useState('All')
  const [filterStatus, setFilterStatus] = useState('All')
  const [selected, setSelected] = useState<typeof MAP_ISSUES[0] | null>(null)

  const filtered = MAP_ISSUES.filter(i => {
    const matchType = filterType === 'All' || i.type === filterType
    const matchStatus = filterStatus === 'All' || i.status === filterStatus
    return matchType && matchStatus
  })

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-10">

          {/* Header */}
          <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-6">
            <p className="text-xs font-bold uppercase tracking-[0.15em] text-primary mb-1">Interactive</p>
            <h1 className="text-3xl font-bold text-foreground">Issue Map View</h1>
            <p className="text-muted-foreground mt-1">Click any pin to view issue details. Filter by type or status.</p>
          </motion.div>

          {/* Filters */}
          <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="mb-5 flex flex-wrap gap-3 items-center">
            <div className="flex items-center gap-2">
              <Filter className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">Type:</span>
            </div>
            {FILTER_TYPES.map(t => (
              <button key={t} onClick={() => setFilterType(t)}
                className={cn('rounded-full border px-3 py-1 text-xs font-medium transition-all',
                  filterType === t ? 'border-primary bg-primary/10 text-primary' : 'border-border text-muted-foreground hover:border-primary/30'
                )}
              >{t}</button>
            ))}
            <div className="flex items-center gap-2 ml-4">
              <span className="text-sm text-muted-foreground">Status:</span>
            </div>
            {FILTER_STATUS.map(s => (
              <button key={s} onClick={() => setFilterStatus(s)}
                className={cn('rounded-full border px-3 py-1 text-xs font-medium transition-all',
                  filterStatus === s ? 'border-primary bg-primary/10 text-primary' : 'border-border text-muted-foreground hover:border-primary/30'
                )}
              >{s}</button>
            ))}
          </motion.div>

          <div className="grid lg:grid-cols-3 gap-6">
            {/* Map placeholder (styled) */}
            <motion.div
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.2 }}
              className="lg:col-span-2 rounded-2xl border border-border bg-card overflow-hidden relative"
              style={{ minHeight: '500px' }}
            >
              {/* Stylized grid map */}
              <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-indigo-950/30 to-slate-900">
                <div
                  className="absolute inset-0 opacity-10"
                  style={{
                    backgroundImage: 'linear-gradient(rgba(99,102,241,0.4) 1px, transparent 1px), linear-gradient(to right, rgba(99,102,241,0.4) 1px, transparent 1px)',
                    backgroundSize: '40px 40px',
                  }}
                />

                {/* Issue pins */}
                {filtered.map((issue, i) => {
                  // Scatter pins across the map
                  const x = 10 + (i * 15) % 75
                  const y = 15 + (i * 23) % 65
                  return (
                    <motion.button
                      key={issue.id}
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ delay: 0.3 + i * 0.1, type: 'spring', bounce: 0.5 }}
                      whileHover={{ scale: 1.3 }}
                      onClick={() => setSelected(issue)}
                      className="absolute group"
                      style={{ left: `${x}%`, top: `${y}%` }}
                    >
                      {/* Pulse ring */}
                      <span className={`absolute inset-0 rounded-full ${priorityColor(issue.priority)} opacity-30 animate-ping`} />
                      {/* Pin */}
                      <span className={`relative flex h-8 w-8 items-center justify-center rounded-full ${priorityColor(issue.priority)} shadow-lg border-2 border-white/20`}>
                        <MapPin className="h-4 w-4 text-white" />
                      </span>
                      {/* Tooltip on hover */}
                      <span className="absolute -top-8 left-1/2 -translate-x-1/2 bg-card border border-border text-foreground rounded-lg px-2 py-1 text-[10px] font-semibold whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none shadow-lg">
                        {issue.type}
                      </span>
                    </motion.button>
                  )
                })}

                {/* Map labels */}
                <div className="absolute bottom-4 left-4 flex items-center gap-4 text-xs text-white/50">
                  <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-red-500" /> High</span>
                  <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-amber-500" /> Medium</span>
                  <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Low</span>
                </div>

                {/* Controls */}
                <div className="absolute top-4 right-4 flex flex-col gap-2">
                  <button className="flex h-8 w-8 items-center justify-center rounded-lg bg-card/80 border border-border text-muted-foreground hover:text-foreground backdrop-blur-sm text-lg font-bold">+</button>
                  <button className="flex h-8 w-8 items-center justify-center rounded-lg bg-card/80 border border-border text-muted-foreground hover:text-foreground backdrop-blur-sm text-lg font-bold">−</button>
                  <button className="flex h-8 w-8 items-center justify-center rounded-lg bg-card/80 border border-border text-muted-foreground hover:text-foreground backdrop-blur-sm">
                    <Navigation className="h-4 w-4" />
                  </button>
                </div>

                {/* Map label */}
                <div className="absolute top-4 left-4 glass rounded-lg px-3 py-1.5 text-xs font-semibold text-white/80">
                  🗺️ India • {filtered.length} issues shown
                </div>
              </div>
            </motion.div>

            {/* Right panel: issue list + selected */}
            <div className="flex flex-col gap-4">
              <div className="rounded-2xl border border-border bg-card p-4">
                <p className="text-xs font-semibold text-muted-foreground mb-3">
                  {filtered.length} Issues Found
                </p>
                <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
                  {filtered.map(issue => (
                    <motion.button
                      key={issue.id}
                      whileHover={{ x: 4 }}
                      onClick={() => setSelected(issue)}
                      className={cn(
                        'w-full text-left rounded-xl border p-3 transition-all',
                        selected?.id === issue.id
                          ? 'border-primary bg-primary/5'
                          : 'border-border hover:border-primary/30 bg-secondary/30'
                      )}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 mb-1">
                            <span className={`h-2 w-2 rounded-full shrink-0 ${priorityColor(issue.priority)}`} />
                            <span className="text-xs font-bold text-foreground truncate">{issue.type}</span>
                          </div>
                          <p className="text-[10px] text-muted-foreground truncate">{issue.location}</p>
                        </div>
                        <span className="text-[10px] font-mono text-muted-foreground">{issue.id}</span>
                      </div>
                    </motion.button>
                  ))}
                </div>
              </div>

              {/* Selected issue detail */}
              {selected && (
                <motion.div
                  key={selected.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="rounded-2xl border border-primary/20 bg-primary/5 p-4"
                >
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <p className="font-bold text-foreground">{selected.type}</p>
                      <p className="text-xs font-mono text-muted-foreground">{selected.id}</p>
                    </div>
                    <button onClick={() => setSelected(null)} className="text-muted-foreground hover:text-foreground">
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                  <div className={`inline-flex items-center gap-1 text-xs font-semibold border rounded-full px-2 py-0.5 mb-3 ${statusColor(selected.status)}`}>
                    {selected.status === 'Resolved' ? <CheckCircle2 className="h-3 w-3" /> : <Clock className="h-3 w-3" />}
                    {selected.status}
                  </div>
                  <p className="text-xs text-muted-foreground mb-3">{selected.description}</p>
                  <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
                    <MapPin className="h-3 w-3 text-primary" />
                    {selected.location}
                  </div>
                  <div className="mt-3 flex items-center justify-between">
                    <span className={`text-xs font-bold ${selected.priority === 'High' ? 'text-red-400' : selected.priority === 'Medium' ? 'text-amber-400' : 'text-emerald-400'}`}>
                      <AlertTriangle className="inline h-3 w-3 mr-1" />
                      {selected.priority} Priority
                    </span>
                  </div>
                </motion.div>
              )}
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
