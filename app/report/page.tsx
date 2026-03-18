'use client'

import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useDropzone } from 'react-dropzone'
import {
  UploadCloud, X, MapPin, Loader2, CheckCircle2,
  Cpu, AlertTriangle, Zap, Camera, FileImage, Navigation
} from 'lucide-react'
import { Navbar } from '@/components/navbar'
import { Footer } from '@/components/footer'
import { toast } from 'sonner'

const issueTypes = ['Pothole', 'Garbage', 'Broken Streetlight', 'Waterlogging', 'Damaged Road', 'Other']
const severityLevels = ['High', 'Medium', 'Low']

type AIResult = {
  category: string
  confidence: number
  priority: 'High' | 'Medium' | 'Low'
  description: string
  estimatedTime: string
}

const mockAIResults: Record<string, AIResult> = {
  default: {
    category: 'Pothole',
    confidence: 94,
    priority: 'High',
    description: 'Large pothole detected in road surface. Estimated 2m diameter. Poses significant risk to vehicles.',
    estimatedTime: '24-48 hours',
  },
}

export default function ReportPage() {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [aiResult, setAiResult] = useState<AIResult | null>(null)
  const [description, setDescription] = useState('')
  const [location, setLocation] = useState('')
  const [isLocating, setIsLocating] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitted, setSubmitted] = useState(false)
  const [manualType, setManualType] = useState('')

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const f = acceptedFiles[0]
    if (!f) return
    setFile(f)
    setPreview(URL.createObjectURL(f))
    setAiResult(null)
    // Simulate AI analysis
    setIsAnalyzing(true)
    setTimeout(() => {
      setAiResult(mockAIResults.default)
      setIsAnalyzing(false)
      toast.success('AI analysis complete!', { description: 'Issue detected with 94% confidence' })
    }, 2500)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': [], 'video/*': [] },
    maxFiles: 1,
    maxSize: 20 * 1024 * 1024,
  })

  const handleGetLocation = () => {
    setIsLocating(true)
    navigator.geolocation?.getCurrentPosition(
      (pos) => {
        setLocation(`${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`)
        setIsLocating(false)
        toast.success('Location detected!')
      },
      () => {
        setLocation('MG Road, Bengaluru, Karnataka')
        setIsLocating(false)
        toast.info('Using approximate location')
      }
    )
  }

  const handleSubmit = async () => {
    if (!file) { toast.error('Please upload an image first'); return }
    if (!location) { toast.error('Please add your location'); return }
    setIsSubmitting(true)
    await new Promise(r => setTimeout(r, 2000))
    setIsSubmitting(false)
    setSubmitted(true)
    toast.success('Issue reported successfully!', { description: 'Authorities have been notified.' })
  }

  if (submitted) {
    return (
      <div className="flex min-h-screen flex-col bg-background">
        <Navbar />
        <main className="flex-1 flex items-center justify-center p-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            className="text-center max-w-md"
          >
            <motion.div
              animate={{ scale: [1, 1.1, 1] }}
              transition={{ duration: 0.5 }}
              className="inline-flex h-20 w-20 items-center justify-center rounded-full bg-emerald-500/10 border border-emerald-500/30 mb-6 mx-auto"
            >
              <CheckCircle2 className="h-10 w-10 text-emerald-400" />
            </motion.div>
            <h2 className="text-2xl font-bold text-foreground mb-2">Issue Reported!</h2>
            <p className="text-muted-foreground mb-2">Your report has been submitted and authorities notified.</p>
            <div className="my-6 rounded-xl border border-border bg-card p-4 text-left">
              <div className="flex justify-between text-sm mb-2">
                <span className="text-muted-foreground">Tracking ID</span>
                <span className="font-mono font-bold text-primary">ISS-{Math.floor(Math.random() * 900 + 100)}</span>
              </div>
              <div className="flex justify-between text-sm mb-2">
                <span className="text-muted-foreground">Category</span>
                <span className="font-semibold text-foreground">{aiResult?.category || manualType}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Est. Resolution</span>
                <span className="font-semibold text-foreground">{aiResult?.estimatedTime || '48-72 hours'}</span>
              </div>
            </div>
            <div className="flex gap-3">
              <button
                onClick={() => { setSubmitted(false); setFile(null); setPreview(null); setAiResult(null); setDescription(''); setLocation(''); }}
                className="flex-1 rounded-xl border border-border py-2.5 text-sm font-semibold text-foreground hover:bg-secondary transition-all"
              >
                Report Another
              </button>
              <a href="/dashboard" className="flex-1 rounded-xl bg-primary py-2.5 text-sm font-bold text-white text-center hover:bg-primary/90 transition-all">
                View Dashboard
              </a>
            </div>
          </motion.div>
        </main>
        <Footer />
      </div>
    )
  }

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Navbar />
      <main className="flex-1">
        <div className="mx-auto max-w-6xl px-4 py-10">

          {/* Header */}
          <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
            <p className="text-xs font-bold uppercase tracking-[0.15em] text-primary mb-1">AI-Powered</p>
            <h1 className="text-3xl font-bold text-foreground">Report a Civic Issue</h1>
            <p className="text-muted-foreground mt-1">Upload a photo — our AI will detect and classify the issue automatically</p>
          </motion.div>

          <div className="grid lg:grid-cols-2 gap-8">
            {/* LEFT: Upload + AI Result */}
            <div className="space-y-5">

              {/* Dropzone */}
              <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
                <div
                  {...getRootProps()}
                  className={`relative rounded-2xl border-2 border-dashed transition-all cursor-pointer overflow-hidden
                    ${isDragActive ? 'border-primary bg-primary/5 scale-[1.01]' : 'border-border hover:border-primary/50 hover:bg-secondary/30'}
                    ${preview ? 'border-solid border-primary/30' : ''}
                  `}
                >
                  <input {...getInputProps()} />

                  {preview ? (
                    <div className="relative">
                      <img src={preview} alt="Preview" className="w-full h-64 object-cover" />
                      <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
                      <button
                        onClick={(e) => { e.stopPropagation(); setFile(null); setPreview(null); setAiResult(null) }}
                        className="absolute top-3 right-3 flex h-7 w-7 items-center justify-center rounded-full bg-black/60 text-white hover:bg-black/80 transition-all"
                      >
                        <X className="h-4 w-4" />
                      </button>
                      <div className="absolute bottom-3 left-3 text-white">
                        <p className="text-xs font-semibold">{file?.name}</p>
                        <p className="text-[10px] opacity-70">{(file?.size! / 1024 / 1024).toFixed(2)} MB</p>
                      </div>
                    </div>
                  ) : (
                    <div className="flex flex-col items-center justify-center p-12 text-center">
                      <div className={`flex h-16 w-16 items-center justify-center rounded-2xl mb-4 transition-all ${isDragActive ? 'bg-primary/20 scale-110' : 'bg-secondary'}`}>
                        {isDragActive ? (
                          <UploadCloud className="h-8 w-8 text-primary animate-bounce" />
                        ) : (
                          <FileImage className="h-8 w-8 text-muted-foreground" />
                        )}
                      </div>
                      <p className="text-base font-semibold text-foreground mb-1">
                        {isDragActive ? 'Drop it here!' : 'Drag & drop your photo'}
                      </p>
                      <p className="text-sm text-muted-foreground mb-3">or click to browse files</p>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground/70">
                        <Camera className="h-3.5 w-3.5" />
                        JPG, PNG, WEBP, MP4 • Max 20MB
                      </div>
                    </div>
                  )}
                </div>
              </motion.div>

              {/* AI Analysis Result */}
              <AnimatePresence>
                {isAnalyzing && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="rounded-2xl border border-primary/30 bg-primary/5 p-5"
                  >
                    <div className="flex items-center gap-3">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10">
                        <Cpu className="h-5 w-5 text-primary animate-pulse" />
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-foreground">AI is analyzing your image...</p>
                        <p className="text-xs text-muted-foreground">Running computer vision model</p>
                      </div>
                      <Loader2 className="h-5 w-5 animate-spin text-primary ml-auto" />
                    </div>
                    <div className="mt-4 space-y-2">
                      {['Preprocessing image...', 'Running detection model...', 'Classifying issue type...'].map((step, i) => (
                        <div key={step} className="flex items-center gap-2">
                          <motion.div
                            animate={{ opacity: [0.3, 1, 0.3] }}
                            transition={{ duration: 1.5, repeat: Infinity, delay: i * 0.5 }}
                            className="h-1.5 w-1.5 rounded-full bg-primary"
                          />
                          <p className="text-xs text-muted-foreground">{step}</p>
                        </div>
                      ))}
                    </div>
                  </motion.div>
                )}

                {aiResult && !isAnalyzing && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-5"
                  >
                    <div className="flex items-center gap-2 mb-4">
                      <CheckCircle2 className="h-5 w-5 text-emerald-400" />
                      <span className="text-sm font-bold text-emerald-400">AI Analysis Complete</span>
                    </div>
                    <div className="grid grid-cols-2 gap-3 mb-4">
                      <div className="rounded-xl bg-card border border-border p-3">
                        <p className="text-xs text-muted-foreground mb-1">Detected Issue</p>
                        <p className="font-bold text-foreground">{aiResult.category}</p>
                      </div>
                      <div className="rounded-xl bg-card border border-border p-3">
                        <p className="text-xs text-muted-foreground mb-1">Priority Level</p>
                        <span className={`inline-flex items-center gap-1 text-sm font-bold ${
                          aiResult.priority === 'High' ? 'text-red-400' :
                          aiResult.priority === 'Medium' ? 'text-amber-400' : 'text-emerald-400'
                        }`}>
                          <AlertTriangle className="h-3.5 w-3.5" />
                          {aiResult.priority}
                        </span>
                      </div>
                    </div>
                    <div className="mb-3">
                      <div className="flex justify-between text-xs mb-1">
                        <span className="text-muted-foreground">AI Confidence</span>
                        <span className="font-bold text-foreground">{aiResult.confidence}%</span>
                      </div>
                      <div className="h-2 bg-secondary rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: `${aiResult.confidence}%` }}
                          transition={{ duration: 1, ease: 'easeOut' }}
                          className="h-full bg-gradient-to-r from-emerald-500 to-cyan-500 rounded-full"
                        />
                      </div>
                    </div>
                    <p className="text-xs text-muted-foreground leading-relaxed">{aiResult.description}</p>
                    <div className="mt-3 flex items-center gap-1.5 text-xs text-amber-400 font-medium">
                      <Zap className="h-3.5 w-3.5" />
                      Est. resolution: {aiResult.estimatedTime}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            {/* RIGHT: Form */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
              className="space-y-5"
            >
              {/* Issue Type (manual) */}
              <div className="rounded-2xl border border-border bg-card p-5">
                <label className="block text-sm font-semibold text-foreground mb-3">
                  Issue Type {!aiResult && <span className="text-red-400">*</span>}
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {issueTypes.map(type => (
                    <button
                      key={type}
                      type="button"
                      onClick={() => setManualType(type)}
                      className={`rounded-xl border px-3 py-2 text-xs font-medium transition-all text-left
                        ${(aiResult?.category === type || manualType === type)
                          ? 'border-primary bg-primary/10 text-primary'
                          : 'border-border text-muted-foreground hover:border-primary/40 hover:text-foreground'
                        }`}
                    >
                      {type}
                    </button>
                  ))}
                </div>
                {aiResult && (
                  <p className="mt-2 text-xs text-emerald-400 flex items-center gap-1">
                    <Cpu className="h-3 w-3" /> AI pre-selected: {aiResult.category}
                  </p>
                )}
              </div>

              {/* Description */}
              <div className="rounded-2xl border border-border bg-card p-5">
                <label className="block text-sm font-semibold text-foreground mb-2">Description</label>
                <textarea
                  value={description}
                  onChange={e => setDescription(e.target.value)}
                  placeholder="Describe the issue in detail — size, impact on citizens, duration..."
                  rows={4}
                  className="w-full rounded-xl bg-secondary/50 border border-border px-3 py-2.5 text-sm text-foreground placeholder-muted-foreground focus:outline-none focus:border-primary transition-colors resize-none"
                />
                <p className="text-xs text-muted-foreground mt-1">{description.length}/500 characters</p>
              </div>

              {/* Location */}
              <div className="rounded-2xl border border-border bg-card p-5">
                <label className="block text-sm font-semibold text-foreground mb-2">Location <span className="text-red-400">*</span></label>
                <div className="flex gap-2">
                  <div className="flex-1 relative">
                    <MapPin className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
                    <input
                      value={location}
                      onChange={e => setLocation(e.target.value)}
                      placeholder="Enter address or PIN code"
                      className="w-full rounded-xl bg-secondary/50 border border-border pl-9 pr-3 py-2.5 text-sm text-foreground placeholder-muted-foreground focus:outline-none focus:border-primary transition-colors"
                    />
                  </div>
                  <button
                    onClick={handleGetLocation}
                    disabled={isLocating}
                    className="flex items-center gap-1.5 rounded-xl border border-border bg-secondary px-3 py-2.5 text-xs font-semibold text-foreground transition-all hover:border-primary/40 disabled:opacity-50"
                  >
                    {isLocating ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Navigation className="h-3.5 w-3.5" />}
                    GPS
                  </button>
                </div>
                <p className="text-xs text-muted-foreground mt-2">Your precise location helps route the report correctly</p>
              </div>

              {/* Submit */}
              <motion.button
                whileHover={{ scale: 1.01, y: -2 }}
                whileTap={{ scale: 0.99 }}
                onClick={handleSubmit}
                disabled={isSubmitting || !file}
                className="w-full rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 py-3.5 text-sm font-bold text-white disabled:opacity-50 transition-all hover:shadow-xl hover:shadow-indigo-500/30"
              >
                {isSubmitting ? (
                  <span className="flex items-center justify-center gap-2">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Submitting Report...
                  </span>
                ) : (
                  <span className="flex items-center justify-center gap-2">
                    <CheckCircle2 className="h-4 w-4" />
                    Submit Report to Authorities
                  </span>
                )}
              </motion.button>

              <p className="text-xs text-center text-muted-foreground">
                By submitting, your report will be reviewed and assigned to the relevant municipal authority within 24 hours.
              </p>
            </motion.div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
