import Link from 'next/link'
import {
  ArrowRight,
  UploadCloud,
  Cpu,
  ShieldCheck,
  BarChart3,
  Zap,
  MapPin,
  CheckCircle2,
} from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'

const steps = [
  {
    icon: UploadCloud,
    step: '01',
    title: 'Upload Image',
    description:
      'Snap a photo of any city issue — pothole, garbage, broken streetlight — and upload it instantly.',
  },
  {
    icon: Cpu,
    step: '02',
    title: 'AI Detects Issue',
    description:
      'Our computer vision model analyzes the image and identifies the type and severity of the problem.',
  },
  {
    icon: BarChart3,
    step: '03',
    title: 'Priority Assignment',
    description:
      'The system assigns a High, Medium, or Low priority based on the detected issue and its impact.',
  },
  {
    icon: ShieldCheck,
    step: '04',
    title: 'Sent to Authorities',
    description:
      'The report is automatically routed to the relevant government department for resolution.',
  },
]

const features = [
  {
    icon: Cpu,
    title: 'AI Image Detection',
    description:
      'State-of-the-art computer vision accurately identifies civic issues from photos with high confidence.',
  },
  {
    icon: Zap,
    title: 'Smart Priority System',
    description:
      'Intelligent triage assigns High, Medium, or Low priority to ensure critical issues get attention first.',
  },
  {
    icon: MapPin,
    title: 'Government Routing',
    description:
      'Reports are automatically dispatched to the correct municipal authority based on category and location.',
  },
  {
    icon: CheckCircle2,
    title: 'Issue Tracking',
    description:
      'Citizens can track the real-time status of their reports from Pending through to Resolved.',
  },
]

const stats = [
  { value: '12,400+', label: 'Issues Reported' },
  { value: '94%', label: 'AI Accuracy' },
  { value: '48 hrs', label: 'Avg. Resolution Time' },
  { value: '60+', label: 'Cities Covered' },
]

export default function LandingPage() {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />

      <main className="flex-1">
        {/* Hero */}
        <section className="relative overflow-hidden border-b border-border">
          {/* subtle grid bg */}
          <div
            className="pointer-events-none absolute inset-0 opacity-[0.03]"
            style={{
              backgroundImage:
                'linear-gradient(#6366F1 1px, transparent 1px), linear-gradient(to right, #6366F1 1px, transparent 1px)',
              backgroundSize: '40px 40px',
            }}
          />
          <div className="relative mx-auto max-w-5xl px-4 py-24 md:py-36 text-center">
            <div className="inline-flex items-center gap-2 rounded-full border border-primary/30 bg-primary/10 px-3 py-1 text-xs font-medium text-primary mb-6">
              <span className="h-1.5 w-1.5 rounded-full bg-primary animate-pulse" />
              AI-Powered Civic Issue Detection
            </div>
            <h1 className="text-4xl md:text-6xl font-bold text-foreground tracking-tight text-balance leading-tight mb-6">
              CivicSense AI
              <br />
              <span className="text-primary">Smart City Issue</span>
              <br />
              Detection Platform
            </h1>
            <p className="mx-auto max-w-2xl text-lg text-muted-foreground leading-relaxed text-pretty mb-10">
              Upload a photo of any city problem and let AI categorize,
              prioritize, and route it to the relevant authorities. Making
              cities smarter, one report at a time.
            </p>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
              <Link
                href="/report"
                className="inline-flex items-center gap-2 rounded-lg bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90"
              >
                Report an Issue
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                href="/dashboard"
                className="inline-flex items-center gap-2 rounded-lg border border-border bg-secondary px-6 py-3 text-sm font-semibold text-foreground transition-colors hover:border-primary/40 hover:bg-secondary/70"
              >
                View Dashboard
              </Link>
            </div>
          </div>
        </section>

        {/* Stats */}
        <section className="border-b border-border bg-card">
          <div className="mx-auto max-w-5xl px-4 py-10 grid grid-cols-2 md:grid-cols-4 gap-6 text-center">
            {stats.map((s) => (
              <div key={s.label}>
                <p className="text-2xl md:text-3xl font-bold text-foreground">{s.value}</p>
                <p className="text-sm text-muted-foreground mt-1">{s.label}</p>
              </div>
            ))}
          </div>
        </section>

        {/* How it works */}
        <section className="border-b border-border py-20">
          <div className="mx-auto max-w-5xl px-4">
            <div className="text-center mb-12">
              <p className="text-xs font-semibold uppercase tracking-wider text-primary mb-2">
                Workflow
              </p>
              <h2 className="text-3xl font-bold text-foreground text-balance">
                How It Works
              </h2>
              <p className="mt-3 text-muted-foreground max-w-xl mx-auto text-pretty">
                Four simple steps from photo to resolution — powered by AI.
              </p>
            </div>

            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
              {steps.map((step) => (
                <div
                  key={step.step}
                  className="group rounded-xl border border-border bg-card p-6 flex flex-col gap-4 transition-all hover:border-primary/40 hover:shadow-lg hover:shadow-primary/5"
                >
                  <div className="flex items-start justify-between">
                    <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                      <step.icon className="h-5 w-5 text-primary" />
                    </span>
                    <span className="text-2xl font-bold text-muted-foreground/30 font-mono">
                      {step.step}
                    </span>
                  </div>
                  <div>
                    <h3 className="font-semibold text-foreground">{step.title}</h3>
                    <p className="text-sm text-muted-foreground mt-1 leading-relaxed">
                      {step.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Features */}
        <section className="border-b border-border bg-card py-20">
          <div className="mx-auto max-w-5xl px-4">
            <div className="text-center mb-12">
              <p className="text-xs font-semibold uppercase tracking-wider text-primary mb-2">
                Capabilities
              </p>
              <h2 className="text-3xl font-bold text-foreground text-balance">
                Built for Smarter Cities
              </h2>
              <p className="mt-3 text-muted-foreground max-w-xl mx-auto text-pretty">
                Every feature designed to speed up civic issue resolution and
                improve transparency.
              </p>
            </div>

            <div className="grid gap-6 md:grid-cols-2">
              {features.map((feature) => (
                <div
                  key={feature.title}
                  className="flex gap-4 rounded-xl border border-border bg-background p-6 transition-all hover:border-primary/40 hover:shadow-lg hover:shadow-primary/5"
                >
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/10">
                    <feature.icon className="h-5 w-5 text-primary" />
                  </span>
                  <div>
                    <h3 className="font-semibold text-foreground">{feature.title}</h3>
                    <p className="text-sm text-muted-foreground mt-1 leading-relaxed">
                      {feature.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Banner */}
        <section className="py-20">
          <div className="mx-auto max-w-3xl px-4 text-center">
            <div className="rounded-2xl border border-primary/20 bg-primary/5 px-8 py-14">
              <h2 className="text-3xl font-bold text-foreground text-balance mb-4">
                Ready to make your city better?
              </h2>
              <p className="text-muted-foreground text-pretty mb-8">
                Join thousands of citizens using CivicSense AI to report and
                resolve city issues faster than ever.
              </p>
              <Link
                href="/report"
                className="inline-flex items-center gap-2 rounded-lg bg-primary px-8 py-3 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90"
              >
                Report an Issue Now
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}
