import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { ThemeProviderWrapper } from '@/components/theme-provider-wrapper'
import { Toaster } from '@/components/ui/sonner'
import { AIChatWidget } from '@/components/ai-chat-widget'
import { SpeedInsights } from '@vercel/speed-insights/next'

const inter = Inter({ subsets: ['latin'], variable: '--font-sans' })

export const metadata: Metadata = {
  title: 'CivicSense AI – Smart City Issue Detection Platform',
  description:
    'Empowering Citizens with AI for Better Civic Governance. Upload a photo of any city problem and let AI categorize, prioritize, and route it to the relevant authorities.',
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en" className={inter.variable} suppressHydrationWarning>
      <body className="font-sans antialiased bg-background text-foreground">
        <ThemeProviderWrapper>
          {children}
          <AIChatWidget />
          <Toaster />
        </ThemeProviderWrapper>
        <SpeedInsights />
      </body>
    </html>
  )
}
