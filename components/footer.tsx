import Link from 'next/link'
import { MapPin } from 'lucide-react'

export function Footer() {
  return (
    <footer className="border-t border-border bg-background mt-auto">
      <div className="mx-auto max-w-7xl px-4 md:px-6 py-10">
        <div className="grid gap-8 md:grid-cols-3">
          {/* Brand */}
          <div className="flex flex-col gap-3">
            <Link href="/" className="flex items-center gap-2">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-primary">
                <MapPin className="h-4 w-4 text-primary-foreground" />
              </span>
              <span className="font-semibold text-foreground">
                CivicSense <span className="text-primary">AI</span>
              </span>
            </Link>
            <p className="text-sm text-muted-foreground leading-relaxed">
              AI-powered civic issue reporting platform. Making cities smarter,
              one report at a time.
            </p>
          </div>

          {/* Links */}
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-3">
              Platform
            </p>
            <ul className="flex flex-col gap-2">
              {[
                { href: '/report', label: 'Report Issue' },
                { href: '/dashboard', label: 'My Dashboard' },
                { href: '/admin', label: 'Admin Dashboard' },
              ].map((l) => (
                <li key={l.href}>
                  <Link
                    href={l.href}
                    className="text-sm text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Info */}
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-3">
              About
            </p>
            <p className="text-sm text-muted-foreground leading-relaxed">
              Built for the Smart City Hackathon 2025. Leveraging computer
              vision to connect citizens with municipal authorities.
            </p>
          </div>
        </div>

        <div className="mt-8 pt-6 border-t border-border flex flex-col md:flex-row items-center justify-between gap-2">
          <p className="text-xs text-muted-foreground">
            &copy; 2025 CivicSense AI. All rights reserved.
          </p>
          <p className="text-xs text-muted-foreground">
            Hackathon Demo Build
          </p>
        </div>
      </div>
    </footer>
  )
}
