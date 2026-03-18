'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  ShieldCheck, AlertTriangle, CheckCircle2, Clock, TrendingUp,
  Filter, MoreHorizontal, Eye, Edit, Zap, Download, RefreshCw, BarChart2
} from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { DEMO_ISSUES } from '@/lib/demo-data'
import type { Status } from '@/lib/demo-data'
import { cn } from '@/lib/utils'
import { toast } from 'sonner'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Cell, PieChart, Pie, Legend
} from 'recharts'

const STATUS_OPTIONS: Status[] = ['Pending', 'Sent to Authority', 'Resolved']

const aiPriority = (priority: string) =>
  priority === 'High' ? { label: 'Immediate Action', color: 'text-red-400 bg-red-500/10 border-red-500/20' } :
  priority === 'Medium' ? { label: 'Within 48 hrs', color: 'text-amber-400 bg-amber-500/10 border-amber-500/20' } :
  { label: 'Low Urgency', color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' }

const categoryData = [
  { name: 'Pothole', issues: 34, color: '#6366F1' },
  { name: 'Garbage', issues: 22, color: '#22D3EE' },
  { name: 'Streetlight', issues: 18, color: '#F59E0B' },
  { name: 'Waterlogging', issues: 15, color: '#EF4444' },
  { name: 'Road Damage', issues: 11, color: '#22C55E' },
]

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null
  return (
    <div className="rounded-xl border border-border bg-card p-3 shadow-xl text-xs">
      <p className="font-semibold text-foreground mb-1">{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color }}>{p.name}: {p.value}</p>
      ))}
    </div>
  )
}

const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.06 } },
}
const itemVariants = {
  hidden: { opacity: 0, y: 15 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.4 } },
}

export default function AdminPage() {
  const [issues, setIssues] = useState(DEMO_ISSUES)
  const [activeTab, setActiveTab] = useState<'complaints' | 'analytics'>('complaints')
  const [filterStatus, setFilterStatus] = useState<Status | 'All'>('All')
  const [filterPriority, setFilterPriority] = useState<'All' | 'High' | 'Medium' | 'Low'>('All')

  const handleStatusChange = (id: string, newStatus: Status) => {
    setIssues(prev => prev.map(i => i.id === id ? { ...i, status: newStatus } : i))
    toast.success(`Status updated to "${newStatus}"`)
  }

  const filtered = issues.filter(i => {
    const matchStatus = filterStatus === 'All' || i.status === filterStatus
    const matchPriority = filterPriority === 'All' || i.priority === filterPriority
    return matchStatus && matchPriority
  })

  const stats = [
    { label: 'Total Complaints', value: issues.length, icon: BarChart2, color: 'bg-indigo-500/10 text-indigo-400' },
    { label: 'High Priority', value: issues.filter(i => i.priority === 'High').length, icon: AlertTriangle, color: 'bg-red-500/10 text-red-400' },
    { label: 'Pending Review', value: issues.filter(i => i.status === 'Pending').length, icon: Clock, color: 'bg-amber-500/10 text-amber-400' },
    { label: 'Resolved', value: issues.filter(i => i.status === 'Resolved').length, icon: CheckCircle2, color: 'bg-emerald-500/10 text-emerald-400' },
  ]

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-10">

          {/* Header */}
          <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex items-start justify-between mb-8 flex-wrap gap-4">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <ShieldCheck className="h-4 w-4 text-primary" />
                <span className="text-xs font-bold uppercase tracking-[0.15em] text-primary">Authority Portal</span>
              </div>
              <h1 className="text-3xl font-bold text-foreground">Admin Dashboard</h1>
              <p className="text-muted-foreground mt-1">Manage civic complaints, update statuses, and review AI insights</p>
            </div>
            <div className="flex gap-2">
              <button onClick={() => toast.info('Refreshing data...')}
                className="flex items-center gap-1.5 rounded-xl border border-border bg-secondary px-3 py-2 text-xs font-semibold text-muted-foreground hover:text-foreground transition-all"
              >
                <RefreshCw className="h-3.5 w-3.5" /> Refresh
              </button>
              <button onClick={() => toast.success('Report exported!')}
                className="flex items-center gap-1.5 rounded-xl border border-border bg-secondary px-3 py-2 text-xs font-semibold text-muted-foreground hover:text-foreground transition-all"
              >
                <Download className="h-3.5 w-3.5" /> Export
              </button>
            </div>
          </motion.div>

          {/* Stats */}
          <motion.div initial="hidden" animate="visible" variants={containerVariants}
            className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8"
          >
            {stats.map(s => (
              <motion.div key={s.label} variants={itemVariants} whileHover={{ y: -4 }}
                className="rounded-2xl border border-border bg-card p-5"
              >
                <div className={`inline-flex h-9 w-9 items-center justify-center rounded-xl mb-3 ${s.color}`}>
                  <s.icon className="h-4.5 w-4.5" />
                </div>
                <p className="text-2xl font-bold text-foreground">{s.value}</p>
                <p className="text-xs text-muted-foreground mt-0.5">{s.label}</p>
              </motion.div>
            ))}
          </motion.div>

          {/* Tabs */}
          <div className="flex items-center gap-1 border-b border-border mb-6">
            {(['complaints', 'analytics'] as const).map(tab => (
              <button key={tab} onClick={() => setActiveTab(tab)}
                className={cn('px-4 py-2.5 text-sm font-semibold capitalize border-b-2 -mb-px transition-all',
                  activeTab === tab ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-foreground'
                )}
              >
                {tab === 'complaints' ? '📋 All Complaints' : '📊 Data Analytics'}
              </button>
            ))}
          </div>

          {activeTab === 'analytics' && (
            <motion.div initial="hidden" animate="visible" variants={containerVariants}
              className="grid md:grid-cols-2 gap-5"
            >
              <motion.div variants={itemVariants} className="rounded-2xl border border-border bg-card p-5">
                <h3 className="font-semibold text-foreground mb-4">Issues by Category</h3>
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={categoryData} barSize={32}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E1E2E" vertical={false} />
                    <XAxis dataKey="name" tick={{ fill: '#6B6B80', fontSize: 10 }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fill: '#6B6B80', fontSize: 10 }} axisLine={false} tickLine={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="issues" name="Issues" radius={[6, 6, 0, 0]}>
                      {categoryData.map((entry, i) => <Cell key={i} fill={entry.color} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </motion.div>

              <motion.div variants={itemVariants} className="rounded-2xl border border-border bg-card p-5">
                <h3 className="font-semibold text-foreground mb-4">Status Distribution</h3>
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie
                      data={[
                        { name: 'Pending', value: issues.filter(i => i.status === 'Pending').length, fill: '#F59E0B' },
                        { name: 'In Progress', value: issues.filter(i => i.status === 'Sent to Authority').length, fill: '#6366F1' },
                        { name: 'Resolved', value: issues.filter(i => i.status === 'Resolved').length, fill: '#22C55E' },
                      ]}
                      cx="50%" cy="50%" innerRadius={60} outerRadius={90} paddingAngle={3} dataKey="value"
                    >
                      {categoryData.map((_, i) => <Cell key={i} />)}
                    </Pie>
                    <Tooltip content={<CustomTooltip />} />
                    <Legend wrapperStyle={{ fontSize: '11px', color: '#6B6B80' }} />
                  </PieChart>
                </ResponsiveContainer>
              </motion.div>

              {/* AI Insight panel */}
              <motion.div variants={itemVariants} className="rounded-2xl border border-primary/20 bg-primary/5 p-5 md:col-span-2">
                <div className="flex items-center gap-2 mb-4">
                  <Zap className="h-4 w-4 text-primary" />
                  <h3 className="font-bold text-foreground">AI-Generated Insights</h3>
                  <span className="ml-auto text-xs text-muted-foreground">Updated 5 min ago</span>
                </div>
                <div className="grid md:grid-cols-3 gap-4">
                  {[
                    { title: 'Peak Issue Time', value: 'Mon–Wed, 8–10 AM', insight: 'Most reports submitted on weekday mornings. Consider prioritizing morning review cycles.' },
                    { title: 'High-Risk Zone', value: 'Andheri West, Mumbai', insight: 'Waterlogging issues in this area have a 3× higher repeat rate. Proactive drain inspection recommended.' },
                    { title: 'Resolution Trend', value: '+18% faster', insight: 'AI-prioritization has improved resolution speed by 18% this month compared to manual triage.' },
                  ].map(insight => (
                    <div key={insight.title} className="rounded-xl border border-border bg-card p-4">
                      <p className="text-xs text-muted-foreground mb-1">{insight.title}</p>
                      <p className="font-bold text-primary mb-2">{insight.value}</p>
                      <p className="text-xs text-muted-foreground leading-relaxed">{insight.insight}</p>
                    </div>
                  ))}
                </div>
              </motion.div>
            </motion.div>
          )}

          {activeTab === 'complaints' && (
            <>
              {/* Filters */}
              <div className="flex flex-wrap gap-3 mb-5 items-center">
                <Filter className="h-4 w-4 text-muted-foreground" />
                {(['All', 'Pending', 'Sent to Authority', 'Resolved'] as const).map(s => (
                  <button key={s} onClick={() => setFilterStatus(s as any)}
                    className={cn('rounded-full border px-3 py-1 text-xs font-medium transition-all',
                      filterStatus === s ? 'border-primary bg-primary/10 text-primary' : 'border-border text-muted-foreground hover:border-primary/30'
                    )}
                  >{s}</button>
                ))}
                <div className="flex flex-wrap gap-2 ml-auto">
                  {(['All', 'High', 'Medium', 'Low'] as const).map(p => (
                    <button key={p} onClick={() => setFilterPriority(p)}
                      className={cn('rounded-full border px-3 py-1 text-xs font-medium transition-all',
                        filterPriority === p ? 'border-primary bg-primary/10 text-primary' : 'border-border text-muted-foreground hover:border-primary/30'
                      )}
                    >{p} Priority</button>
                  ))}
                </div>
              </div>

              {/* Table */}
              <div className="rounded-2xl border border-border bg-card overflow-hidden">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-border bg-secondary/30">
                        {['ID', 'Category', 'Location', 'Priority', 'AI Suggestion', 'Status', 'Actions'].map(h => (
                          <th key={h} className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-muted-foreground">{h}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.map((issue, i) => {
                        const ai = aiPriority(issue.priority)
                        return (
                          <motion.tr
                            key={issue.id}
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: i * 0.05 }}
                            className="border-b border-border/50 last:border-0 hover:bg-secondary/20 transition-colors"
                          >
                            <td className="px-4 py-3 text-xs font-mono text-primary font-semibold">{issue.id}</td>
                            <td className="px-4 py-3 text-xs font-semibold text-foreground">{issue.category}</td>
                            <td className="px-4 py-3 text-xs text-muted-foreground max-w-[140px] truncate">{issue.location}</td>
                            <td className="px-4 py-3">
                              <span className={cn('text-xs font-bold px-2 py-0.5 rounded-full border', {
                                'text-red-400 bg-red-500/10 border-red-500/20': issue.priority === 'High',
                                'text-amber-400 bg-amber-500/10 border-amber-500/20': issue.priority === 'Medium',
                                'text-emerald-400 bg-emerald-500/10 border-emerald-500/20': issue.priority === 'Low',
                              })}>{issue.priority}</span>
                            </td>
                            <td className="px-4 py-3">
                              <span className={cn('flex items-center gap-1 text-[10px] font-semibold border rounded-full px-2 py-0.5', ai.color)}>
                                <Zap className="h-2.5 w-2.5" />{ai.label}
                              </span>
                            </td>
                            <td className="px-4 py-3">
                              <select
                                value={issue.status}
                                onChange={e => handleStatusChange(issue.id, e.target.value as Status)}
                                className="rounded-lg bg-secondary border border-border text-xs text-foreground px-2 py-1 focus:outline-none focus:border-primary cursor-pointer"
                              >
                                {STATUS_OPTIONS.map(s => <option key={s} value={s}>{s}</option>)}
                              </select>
                            </td>
                            <td className="px-4 py-3">
                              <div className="flex items-center gap-1">
                                <button onClick={() => toast.info(`Viewing ${issue.id}`)} className="p-1.5 rounded-lg hover:bg-secondary text-muted-foreground hover:text-foreground transition-all">
                                  <Eye className="h-3.5 w-3.5" />
                                </button>
                                <button onClick={() => toast.info(`Editing ${issue.id}`)} className="p-1.5 rounded-lg hover:bg-secondary text-muted-foreground hover:text-foreground transition-all">
                                  <Edit className="h-3.5 w-3.5" />
                                </button>
                              </div>
                            </td>
                          </motion.tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      </main>
      <Footer />
    </div>
  )
}
