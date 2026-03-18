import Link from 'next/link'
import { MapPin, Twitter, Github, Linkedin, Heart } from 'lucide-react'

export function Footer() {
  return (
    <footer className="border-t border-border bg-card">
      <div className="mx-auto max-w-7xl px-4 py-12">
        <div className="grid md:grid-cols-4 gap-8 mb-10">
          {/* Brand */}
          <div className="md:col-span-1">
            <Link href="/" className="flex items-center gap-2.5 mb-4 group">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600">
                <MapPin className="h-4 w-4 text-white" />
              </div>
              <span className="font-bold text-foreground tracking-tight">
                CivicSense <span className="text-primary">AI</span>
              </span>
            </Link>
            <p className="text-sm text-muted-foreground leading-relaxed mb-4">
              Empowering citizens with AI for better civic governance. Making cities smarter, one report at a time.
            </p>
            <div className="flex items-center gap-2">
              {[Twitter, Github, Linkedin].map((Icon, i) => (
                <button key={i} className="flex h-8 w-8 items-center justify-center rounded-lg border border-border text-muted-foreground hover:text-foreground hover:border-primary/40 transition-all">
                  <Icon className="h-3.5 w-3.5" />
                </button>
              ))}
            </div>
          </div>

          {/* Links */}
          {[
            { title: 'Platform', links: [{ href: '/', label: 'Home' }, { href: '/report', label: 'Report Issue' }, { href: '/dashboard', label: 'Dashboard' }, { href: '/map', label: 'Map View' }] },
            { title: 'Community', links: [{ href: '/community', label: 'Community Hub' }, { href: '/admin', label: 'Admin Portal' }, { href: '/', label: 'Leaderboard' }, { href: '/', label: 'Blog' }] },
            { title: 'Support', links: [{ href: '/', label: 'Help Center' }, { href: '/', label: 'Contact Us' }, { href: '/', label: 'Privacy Policy' }, { href: '/', label: 'Terms of Service' }] },
          ].map(section => (
            <div key={section.title}>
              <h4 className="text-sm font-bold text-foreground mb-4">{section.title}</h4>
              <ul className="space-y-2.5">
                {section.links.map(link => (
                  <li key={link.label}>
                    <Link href={link.href} className="text-sm text-muted-foreground hover:text-foreground transition-colors">
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Bottom bar */}
        <div className="flex flex-col md:flex-row items-center justify-between gap-3 pt-8 border-t border-border">
          <p className="text-xs text-muted-foreground">
            © 2025 CivicSense AI. All rights reserved.
          </p>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
              All systems operational
            </div>
            <p className="text-xs text-muted-foreground flex items-center gap-1">
              Made with <Heart className="h-3 w-3 text-red-400 fill-red-400" /> for smarter cities
            </p>
          </div>
        </div>
      </div>
    </footer>
  )
}
