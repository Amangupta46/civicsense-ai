'use client'

import Link from 'next/link'
import { motion, useScroll, useTransform, type Variants } from 'framer-motion'
import {
  ArrowRight,
  UploadCloud,
  Cpu,
  ShieldCheck,
  BarChart3,
  Zap,
  MapPin,
  CheckCircle2,
  MessageCircle,
  Users,
  TrendingUp,
  Globe,
  Star,
  ChevronRight,
  Sparkles,
  Activity,
  AlertTriangle,
} from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { useRef } from 'react'

const steps = [
  {
    icon: UploadCloud,
    step: '01',
    title: 'Upload Image',
    description: 'Snap a photo of any city issue — pothole, garbage, broken streetlight — and upload it instantly.',
    color: 'from-indigo-500 to-purple-500',
    glow: 'shadow-indigo-500/30',
  },
  {
    icon: Cpu,
    step: '02',
    title: 'AI Detects Issue',
    description: 'Our computer vision model analyzes the image and identifies the type and severity of the problem.',
    color: 'from-cyan-500 to-blue-500',
    glow: 'shadow-cyan-500/30',
  },
  {
    icon: BarChart3,
    step: '03',
    title: 'Priority Assignment',
    description: 'The system assigns a High, Medium, or Low priority based on the detected issue and its impact.',
    color: 'from-amber-500 to-orange-500',
    glow: 'shadow-amber-500/30',
  },
  {
    icon: ShieldCheck,
    step: '04',
    title: 'Sent to Authorities',
    description: 'The report is automatically routed to the relevant government department for resolution.',
    color: 'from-emerald-500 to-teal-500',
    glow: 'shadow-emerald-500/30',
  },
]

const features = [
  {
    icon: Cpu,
    title: 'AI Image Detection',
    description: 'State-of-the-art computer vision accurately identifies civic issues from photos with 94%+ confidence.',
    color: 'text-indigo-400',
    bg: 'bg-indigo-500/10',
    border: 'border-indigo-500/20',
  },
  {
    icon: Zap,
    title: 'Smart Priority System',
    description: 'Intelligent triage assigns High, Medium, or Low priority to ensure critical issues get attention first.',
    color: 'text-amber-400',
    bg: 'bg-amber-500/10',
    border: 'border-amber-500/20',
  },
  {
    icon: MapPin,
    title: 'Government Routing',
    description: 'Reports are automatically dispatched to the correct municipal authority based on category and location.',
    color: 'text-cyan-400',
    bg: 'bg-cyan-500/10',
    border: 'border-cyan-500/20',
  },
  {
    icon: CheckCircle2,
    title: 'Real-time Tracking',
    description: 'Citizens can track the real-time status of their reports from Pending through to Resolved.',
    color: 'text-emerald-400',
    bg: 'bg-emerald-500/10',
    border: 'border-emerald-500/20',
  },
  {
    icon: MessageCircle,
    title: 'AI Assistant Chat',
    description: 'Get instant answers about civic services, complaint status, and suggested solutions through our AI chatbot.',
    color: 'text-purple-400',
    bg: 'bg-purple-500/10',
    border: 'border-purple-500/20',
  },
  {
    icon: Users,
    title: 'Community Engagement',
    description: 'Upvote issues, comment, and collaborate with fellow citizens to drive faster resolutions.',
    color: 'text-rose-400',
    bg: 'bg-rose-500/10',
    border: 'border-rose-500/20',
  },
]

const stats = [
  { value: '12,400+', label: 'Issues Reported', icon: Activity, color: 'text-indigo-400' },
  { value: '94%', label: 'AI Accuracy', icon: Cpu, color: 'text-cyan-400' },
  { value: '48 hrs', label: 'Avg. Resolution', icon: TrendingUp, color: 'text-emerald-400' },
  { value: '60+', label: 'Cities Covered', icon: Globe, color: 'text-amber-400' },
]

const testimonials = [
  {
    name: 'Priya Sharma',
    role: 'Citizens of Bengaluru',
    avatar: 'PS',
    text: 'CivicSense AI made it so easy to report the pothole on my street. The issue was resolved within 3 days!',
    rating: 5,
  },
  {
    name: 'Rahul Mehta',
    role: 'Ward Officer, Delhi',
    avatar: 'RM',
    text: 'The AI prioritization system helps us focus on the most critical issues first. Incredible tool for authorities.',
    rating: 5,
  },
  {
    name: 'Anita Nair',
    role: 'Resident, Mumbai',
    avatar: 'AN',
    text: 'Finally a platform that actually gets results! Reported waterlogging and it was addressed the next day.',
    rating: 5,
  },
]

const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.1 } },
}

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: 'easeOut' as const } },
}

export default function LandingPage() {
  const heroRef = useRef<HTMLDivElement>(null)
  const { scrollYProgress } = useScroll({ target: heroRef, offset: ['start start', 'end start'] })
  const heroY = useTransform(scrollYProgress, [0, 1], ['0%', '30%'])
  const heroOpacity = useTransform(scrollYProgress, [0, 0.8], [1, 0])

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />

      <main className="flex-1">
        {/* ===== HERO ===== */}
        <section ref={heroRef} className="relative overflow-hidden min-h-[90vh] flex items-center">
          {/* Animated background orbs */}
          <div className="pointer-events-none absolute inset-0">
            <div className="orb w-[600px] h-[600px] bg-indigo-600/20 top-[-200px] left-[-100px] animate-float" />
            <div className="orb w-[400px] h-[400px] bg-purple-600/15 top-[100px] right-[-100px]" style={{ animationDelay: '1s' }} />
            <div className="orb w-[300px] h-[300px] bg-cyan-500/10 bottom-[0px] left-[30%]" />
          </div>

          {/* Grid overlay */}
          <div
            className="pointer-events-none absolute inset-0 opacity-[0.025]"
            style={{
              backgroundImage:
                'linear-gradient(#6366F1 1px, transparent 1px), linear-gradient(to right, #6366F1 1px, transparent 1px)',
              backgroundSize: '50px 50px',
            }}
          />

          <motion.div
            style={{ y: heroY, opacity: heroOpacity }}
            className="relative mx-auto max-w-6xl px-4 py-24 md:py-36 text-center w-full"
          >
            {/* Badge */}
            <motion.div
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="inline-flex items-center gap-2 rounded-full border border-primary/30 bg-primary/10 px-4 py-1.5 text-xs font-semibold text-primary mb-8 backdrop-blur-sm"
            >
              <Sparkles className="h-3 w-3" />
              AI-Powered Civic Issue Detection Platform
              <span className="h-1.5 w-1.5 rounded-full bg-primary animate-pulse" />
            </motion.div>

            {/* Headline */}
            <motion.h1
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.1 }}
              className="text-5xl md:text-7xl font-bold text-foreground tracking-tight leading-[1.1] mb-6"
            >
              Empowering Citizens with{' '}
              <span className="gradient-text">AI</span>
              <br />
              for Better{' '}
              <span className="relative inline-block">
                <span className="gradient-text">Civic Governance</span>
                <motion.span
                  initial={{ scaleX: 0 }}
                  animate={{ scaleX: 1 }}
                  transition={{ duration: 0.8, delay: 0.9, ease: 'easeOut' }}
                  className="absolute -bottom-1 left-0 right-0 h-[3px] bg-gradient-to-r from-indigo-500 to-cyan-500 origin-left rounded-full"
                />
              </span>
            </motion.h1>

            {/* Subheading */}
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="mx-auto max-w-2xl text-lg text-muted-foreground leading-relaxed mb-10"
            >
              Upload a photo of any city problem and let our AI instantly categorize,
              prioritize, and route it to the right authorities. Making cities smarter — one report at a time.
            </motion.p>

            {/* CTA Buttons */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="flex flex-col sm:flex-row items-center justify-center gap-4"
            >
              <Link
                href="/report"
                className="group inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 px-8 py-3.5 text-sm font-semibold text-white transition-all hover:shadow-xl hover:shadow-indigo-500/30 hover:-translate-y-1"
              >
                <UploadCloud className="h-4 w-4" />
                Report an Issue
                <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
              </Link>
              <Link
                href="/dashboard"
                className="group inline-flex items-center gap-2 rounded-xl border border-border bg-secondary/50 px-8 py-3.5 text-sm font-semibold text-foreground backdrop-blur-sm transition-all hover:border-primary/40 hover:bg-secondary hover:-translate-y-1"
              >
                <BarChart3 className="h-4 w-4" />
                Explore Civic Dashboard
              </Link>
            </motion.div>

            {/* Trust indicators */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.6, delay: 0.7 }}
              className="mt-12 flex flex-col sm:flex-row items-center justify-center gap-6 text-xs text-muted-foreground"
            >
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                No signup required
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                AI detection in seconds
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                Trusted by 60+ cities
              </span>
            </motion.div>
          </motion.div>
        </section>

        {/* ===== STATS ===== */}
        <section className="border-y border-border/50">
          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={containerVariants}
            className="mx-auto max-w-5xl px-4 py-12 grid grid-cols-2 md:grid-cols-4 gap-8"
          >
            {stats.map((s) => (
              <motion.div key={s.label} variants={itemVariants} className="text-center group">
                <div className={`inline-flex items-center justify-center h-10 w-10 rounded-xl bg-secondary mb-3 mx-auto group-hover:scale-110 transition-transform`}>
                  <s.icon className={`h-5 w-5 ${s.color}`} />
                </div>
                <p className="text-2xl md:text-3xl font-bold text-foreground">{s.value}</p>
                <p className="text-sm text-muted-foreground mt-1">{s.label}</p>
              </motion.div>
            ))}
          </motion.div>
        </section>

        {/* ===== HOW IT WORKS ===== */}
        <section className="py-24">
          <div className="mx-auto max-w-6xl px-4">
            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="text-center mb-16"
            >
              <motion.p variants={itemVariants} className="text-xs font-bold uppercase tracking-[0.2em] text-primary mb-3">
                Workflow
              </motion.p>
              <motion.h2 variants={itemVariants} className="text-4xl font-bold text-foreground">
                How It Works
              </motion.h2>
              <motion.p variants={itemVariants} className="mt-4 text-muted-foreground max-w-xl mx-auto">
                Four simple steps from photo to resolution — powered by AI in seconds.
              </motion.p>
            </motion.div>

            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="grid gap-6 md:grid-cols-2 lg:grid-cols-4"
            >
              {steps.map((step, i) => (
                <motion.div
                  key={step.step}
                  variants={itemVariants}
                  whileHover={{ y: -8, transition: { duration: 0.2 } }}
                  className="group relative rounded-2xl border border-border bg-card p-6 flex flex-col gap-4 overflow-hidden"
                >
                  {/* Gradient accent */}
                  <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${step.color} opacity-0 group-hover:opacity-100 transition-opacity`} />

                  <div className="flex items-start justify-between">
                    <span className={`flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br ${step.color} shadow-lg ${step.glow}`}>
                      <step.icon className="h-6 w-6 text-white" />
                    </span>
                    <span className="text-3xl font-bold text-muted-foreground/20 font-mono">
                      {step.step}
                    </span>
                  </div>
                  <div>
                    <h3 className="font-bold text-foreground text-lg">{step.title}</h3>
                    <p className="text-sm text-muted-foreground mt-2 leading-relaxed">
                      {step.description}
                    </p>
                  </div>
                  {i < steps.length - 1 && (
                    <ChevronRight className="absolute -right-3 top-1/2 -translate-y-1/2 h-6 w-6 text-border hidden lg:block" />
                  )}
                </motion.div>
              ))}
            </motion.div>
          </div>
        </section>

        {/* ===== FEATURES ===== */}
        <section className="py-24 bg-secondary/20 border-y border-border/50">
          <div className="mx-auto max-w-6xl px-4">
            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="text-center mb-16"
            >
              <motion.p variants={itemVariants} className="text-xs font-bold uppercase tracking-[0.2em] text-primary mb-3">
                Capabilities
              </motion.p>
              <motion.h2 variants={itemVariants} className="text-4xl font-bold text-foreground">
                Built for Smarter Cities
              </motion.h2>
              <motion.p variants={itemVariants} className="mt-4 text-muted-foreground max-w-xl mx-auto">
                Every feature designed to speed up civic issue resolution and improve transparency for all citizens.
              </motion.p>
            </motion.div>

            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="grid gap-5 md:grid-cols-2 lg:grid-cols-3"
            >
              {features.map((feature) => (
                <motion.div
                  key={feature.title}
                  variants={itemVariants}
                  whileHover={{ y: -6, transition: { duration: 0.2 } }}
                  className={`group flex flex-col gap-4 rounded-2xl border ${feature.border} ${feature.bg} p-6 backdrop-blur-sm transition-all hover:shadow-xl`}
                >
                  <span className={`flex h-12 w-12 items-center justify-center rounded-xl ${feature.bg} border ${feature.border} shadow-sm`}>
                    <feature.icon className={`h-6 w-6 ${feature.color}`} />
                  </span>
                  <div>
                    <h3 className="font-bold text-foreground text-base mb-2">{feature.title}</h3>
                    <p className="text-sm text-muted-foreground leading-relaxed">
                      {feature.description}
                    </p>
                  </div>
                  <div className={`flex items-center gap-1 text-xs font-semibold ${feature.color} opacity-0 group-hover:opacity-100 transition-opacity`}>
                    Learn more <ArrowRight className="h-3 w-3" />
                  </div>
                </motion.div>
              ))}
            </motion.div>
          </div>
        </section>

        {/* ===== LIVE ACTIVITY PREVIEW ===== */}
        <section className="py-24">
          <div className="mx-auto max-w-6xl px-4">
            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="grid md:grid-cols-2 gap-12 items-center"
            >
              <motion.div variants={itemVariants}>
                <p className="text-xs font-bold uppercase tracking-[0.2em] text-primary mb-3">Live Platform</p>
                <h2 className="text-4xl font-bold text-foreground mb-4">
                  Real-time Issue Tracking & AI Insights
                </h2>
                <p className="text-muted-foreground leading-relaxed mb-6">
                  Watch as AI processes civic reports in real-time. Our platform provides live updates, 
                  analytics, and AI-powered prioritization to ensure no complaint gets lost.
                </p>
                <ul className="space-y-3 mb-8">
                  {['Instant AI analysis on upload', 'Live status updates via dashboard', 'Automated authority notifications', 'City-wide analytics & heatmaps'].map(item => (
                    <li key={item} className="flex items-center gap-3 text-sm text-muted-foreground">
                      <span className="flex h-5 w-5 items-center justify-center rounded-full bg-primary/10 shrink-0">
                        <CheckCircle2 className="h-3 w-3 text-primary" />
                      </span>
                      {item}
                    </li>
                  ))}
                </ul>
                <Link href="/dashboard" className="inline-flex items-center gap-2 text-sm font-semibold text-primary hover:underline">
                  View Live Dashboard <ArrowRight className="h-4 w-4" />
                </Link>
              </motion.div>

              {/* Mock UI card */}
              <motion.div variants={itemVariants} className="relative">
                <div className="rounded-2xl border border-border bg-card p-4 shadow-2xl shadow-black/40">
                  <div className="flex items-center gap-2 mb-4 pb-3 border-b border-border">
                    <div className="h-2.5 w-2.5 rounded-full bg-red-500" />
                    <div className="h-2.5 w-2.5 rounded-full bg-amber-500" />
                    <div className="h-2.5 w-2.5 rounded-full bg-emerald-500" />
                    <span className="ml-2 text-xs text-muted-foreground font-mono">civic-dashboard.app</span>
                  </div>
                  
                  <div className="space-y-3">
                    {[
                      { id: 'ISS-006', type: 'Pothole', loc: 'MG Road, Bengaluru', priority: 'High', status: 'Processing', conf: 96 },
                      { id: 'ISS-007', type: 'Garbage', loc: 'Sector 21, Noida', priority: 'Medium', status: 'Sent', conf: 89 },
                      { id: 'ISS-008', type: 'Streetlight', loc: 'Park St, Kolkata', priority: 'Low', status: 'Resolved', conf: 92 },
                    ].map((issue, i) => (
                      <motion.div
                        key={issue.id}
                        initial={{ opacity: 0, x: 20 }}
                        whileInView={{ opacity: 1, x: 0 }}
                        transition={{ delay: i * 0.15 }}
                        viewport={{ once: true }}
                        className="flex items-center gap-3 rounded-xl bg-secondary/40 p-3"
                      >
                        <div className={`h-8 w-8 rounded-lg flex items-center justify-center shrink-0 ${
                          issue.priority === 'High' ? 'bg-red-500/20' :
                          issue.priority === 'Medium' ? 'bg-amber-500/20' : 'bg-emerald-500/20'
                        }`}>
                          <AlertTriangle className={`h-4 w-4 ${
                            issue.priority === 'High' ? 'text-red-400' :
                            issue.priority === 'Medium' ? 'text-amber-400' : 'text-emerald-400'
                          }`} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-semibold text-foreground">{issue.type}</span>
                            <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded-full ${
                              issue.status === 'Processing' ? 'bg-primary/20 text-primary' :
                              issue.status === 'Sent' ? 'bg-amber-500/20 text-amber-400' :
                              'bg-emerald-500/20 text-emerald-400'
                            }`}>{issue.status}</span>
                          </div>
                          <p className="text-[10px] text-muted-foreground truncate">{issue.loc}</p>
                          <div className="mt-1 h-1 bg-secondary rounded-full overflow-hidden">
                            <div className="h-full bg-primary rounded-full" style={{ width: `${issue.conf}%` }} />
                          </div>
                        </div>
                      </motion.div>
                    ))}
                  </div>

                  <div className="mt-3 pt-3 border-t border-border flex items-center justify-between">
                    <span className="text-xs text-muted-foreground">3 issues processed live</span>
                    <span className="flex items-center gap-1 text-xs text-emerald-400 font-medium">
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
                      AI Online
                    </span>
                  </div>
                </div>

                {/* Floating badge */}
                <motion.div
                  animate={{ y: [0, -8, 0] }}
                  transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
                  className="absolute -top-4 -right-4 glass rounded-xl px-3 py-1.5 text-xs font-semibold text-cyan-400 border border-cyan-500/20"
                >
                  ⚡ 94% AI Accuracy
                </motion.div>
              </motion.div>
            </motion.div>
          </div>
        </section>

        {/* ===== TESTIMONIALS ===== */}
        <section className="py-24 bg-secondary/20 border-y border-border/50">
          <div className="mx-auto max-w-6xl px-4">
            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="text-center mb-16"
            >
              <motion.p variants={itemVariants} className="text-xs font-bold uppercase tracking-[0.2em] text-primary mb-3">
                Testimonials
              </motion.p>
              <motion.h2 variants={itemVariants} className="text-4xl font-bold text-foreground">
                Trusted by Citizens & Authorities
              </motion.h2>
            </motion.div>

            <motion.div
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              variants={containerVariants}
              className="grid gap-6 md:grid-cols-3"
            >
              {testimonials.map((t) => (
                <motion.div
                  key={t.name}
                  variants={itemVariants}
                  whileHover={{ y: -6 }}
                  className="rounded-2xl border border-border bg-card p-6"
                >
                  <div className="flex items-center gap-1 mb-4">
                    {Array.from({ length: t.rating }).map((_, i) => (
                      <Star key={i} className="h-4 w-4 fill-amber-400 text-amber-400" />
                    ))}
                  </div>
                  <p className="text-sm text-foreground leading-relaxed mb-6">"{t.text}"</p>
                  <div className="flex items-center gap-3">
                    <div className="h-9 w-9 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-xs font-bold text-white">
                      {t.avatar}
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-foreground">{t.name}</p>
                      <p className="text-xs text-muted-foreground">{t.role}</p>
                    </div>
                  </div>
                </motion.div>
              ))}
            </motion.div>
          </div>
        </section>

        {/* ===== CTA BANNER ===== */}
        <section className="py-24">
          <motion.div
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            variants={containerVariants}
            className="mx-auto max-w-4xl px-4 text-center"
          >
            <motion.div
              variants={itemVariants}
              className="relative overflow-hidden rounded-3xl border border-primary/20 bg-gradient-to-br from-indigo-500/10 via-purple-500/5 to-cyan-500/10 px-8 py-16"
            >
              {/* Background orbs */}
              <div className="orb w-[300px] h-[300px] bg-indigo-600/20 top-[-100px] left-[-50px]" />
              <div className="orb w-[200px] h-[200px] bg-cyan-500/15 bottom-[-50px] right-[-50px]" />

              <div className="relative z-10">
                <div className="inline-flex items-center gap-2 rounded-full border border-primary/30 bg-primary/10 px-4 py-1.5 text-xs font-semibold text-primary mb-6">
                  <Sparkles className="h-3 w-3" />
                  Join 12,400+ Citizens
                </div>
                <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
                  Ready to make your city better?
                </h2>
                <p className="text-muted-foreground text-lg mb-10 max-w-xl mx-auto">
                  Join thousands of citizens using CivicSense AI to report and resolve city issues faster than ever before.
                </p>
                <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                  <Link
                    href="/report"
                    className="group inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 px-8 py-3.5 text-sm font-bold text-white transition-all hover:shadow-2xl hover:shadow-indigo-500/40 hover:-translate-y-1"
                  >
                    Report an Issue Now
                    <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
                  </Link>
                  <Link
                    href="/map"
                    className="inline-flex items-center gap-2 rounded-xl border border-border px-8 py-3.5 text-sm font-semibold text-foreground transition-all hover:border-primary/40 hover:-translate-y-1"
                  >
                    <MapPin className="h-4 w-4" />
                    View Issue Map
                  </Link>
                </div>
              </div>
            </motion.div>
          </motion.div>
        </section>
      </main>

      <Footer />
    </div>
  )
}
