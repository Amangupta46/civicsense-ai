'use client'

import { useState, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { MapPin, FileText, Cpu, ArrowRight } from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { UploadBox } from '@/components/upload-box'

export default function ReportPage() {
  const router = useRouter()
  const [file, setFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [description, setDescription] = useState('')
  const [location, setLocation] = useState('')
  const [loading, setLoading] = useState(false)

  const handleFileSelect = useCallback((f: File) => {
    setFile(f)
    const url = URL.createObjectURL(f)
    setPreviewUrl(url)
  }, [])

  const handleClear = () => {
    setFile(null)
    if (previewUrl) URL.revokeObjectURL(previewUrl)
    setPreviewUrl(null)
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!file) return
    setLoading(true)
    // Simulate AI analysis delay then redirect to result page
    setTimeout(() => {
      router.push('/result')
    }, 2000)
  }

  const canSubmit = !!file && !!location

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-3xl px-4 py-12 md:py-16">
          {/* Header */}
          <div className="mb-8">
            <p className="text-xs font-semibold uppercase tracking-wider text-primary mb-2">
              New Report
            </p>
            <h1 className="text-3xl font-bold text-foreground text-balance">
              Report a Civic Issue
            </h1>
            <p className="mt-2 text-muted-foreground text-pretty">
              Upload a photo and provide details. Our AI will analyze the issue
              and route it to the appropriate authority.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="flex flex-col gap-6">
            {/* Upload */}
            <div className="rounded-xl border border-border bg-card p-6 flex flex-col gap-4">
              <div className="flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-md bg-primary/10">
                  <Cpu className="h-4 w-4 text-primary" />
                </span>
                <h2 className="font-semibold text-foreground">Issue Photo</h2>
                <span className="ml-auto text-xs text-muted-foreground">Required</span>
              </div>
              <UploadBox
                onFileSelect={handleFileSelect}
                previewUrl={previewUrl}
                onClear={handleClear}
              />
            </div>

            {/* Details */}
            <div className="rounded-xl border border-border bg-card p-6 flex flex-col gap-5">
              <div className="flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-md bg-primary/10">
                  <FileText className="h-4 w-4 text-primary" />
                </span>
                <h2 className="font-semibold text-foreground">Issue Details</h2>
              </div>

              {/* Location */}
              <div className="flex flex-col gap-1.5">
                <label
                  htmlFor="location"
                  className="text-sm font-medium text-foreground flex items-center gap-1.5"
                >
                  <MapPin className="h-3.5 w-3.5 text-muted-foreground" />
                  Location
                  <span className="text-muted-foreground font-normal ml-auto text-xs">
                    Required
                  </span>
                </label>
                <input
                  id="location"
                  type="text"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="e.g. MG Road, Bengaluru"
                  required
                  className="rounded-lg border border-border bg-secondary px-3 py-2.5 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary/50 transition-colors"
                />
              </div>

              {/* Description */}
              <div className="flex flex-col gap-1.5">
                <label
                  htmlFor="description"
                  className="text-sm font-medium text-foreground flex items-center gap-1.5"
                >
                  <FileText className="h-3.5 w-3.5 text-muted-foreground" />
                  Description
                  <span className="text-muted-foreground font-normal ml-auto text-xs">
                    Optional
                  </span>
                </label>
                <textarea
                  id="description"
                  rows={4}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Describe the issue in detail — size, impact on traffic, since when, etc."
                  className="rounded-lg border border-border bg-secondary px-3 py-2.5 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary/50 transition-colors resize-none"
                />
              </div>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={!canSubmit || loading}
              className="flex items-center justify-center gap-2 rounded-lg bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90 disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <span className="h-4 w-4 rounded-full border-2 border-primary-foreground/30 border-t-primary-foreground animate-spin" />
                  Analyzing with AI...
                </>
              ) : (
                <>
                  <Cpu className="h-4 w-4" />
                  Analyze Issue
                  <ArrowRight className="h-4 w-4" />
                </>
              )}
            </button>
          </form>
        </div>
      </main>
      <Footer />
    </div>
  )
}
