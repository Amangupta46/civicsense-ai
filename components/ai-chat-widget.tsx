'use client'

import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { MessageCircle, X, Send, Bot, Sparkles, ChevronDown, Loader2 } from 'lucide-react'
import { cn } from '@/lib/utils'

type Message = {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

const QUICK_QUESTIONS = [
  'How do I track my report?',
  'What is the average resolution time?',
  'Which issues have highest priority?',
  'How does AI detection work?',
]

const AI_RESPONSES: Record<string, string> = {
  default: "I'm CivicSense AI Assistant! I can help you with civic issue reporting, tracking your complaints, understanding AI detection results, and more. What would you like to know?",
  track: "To track your report, go to the **Dashboard** page and use your tracking ID (e.g., ISS-001). You'll see real-time status updates: Pending → Sent to Authority → Resolved.",
  resolution: "The average resolution time is **48 hours** for high-priority issues and **5-7 days** for medium/low priority. High-priority issues like severe waterlogging or road hazards are escalated immediately.",
  priority: "Issues are prioritized by AI based on:\n• **High**: Immediate safety risk (waterlogging, large potholes)\n• **Medium**: Quality of life impact (garbage, damaged roads)\n• **Low**: Minor inconvenience (broken streetlights in low-traffic areas)",
  ai: "CivicSense AI uses a computer vision model trained on thousands of civic issue photographs. When you upload a photo, it:\n1. Preprocesses the image\n2. Runs object detection\n3. Classifies the issue type\n4. Assigns severity with confidence score\n\nAccuracy: **94%+** on our validation set.",
}

function getBotResponse(userMessage: string): string {
  const msg = userMessage.toLowerCase()
  if (msg.includes('track') || msg.includes('status') || msg.includes('complaint')) return AI_RESPONSES.track
  if (msg.includes('resolution') || msg.includes('time') || msg.includes('long')) return AI_RESPONSES.resolution
  if (msg.includes('priority') || msg.includes('high') || msg.includes('urgent')) return AI_RESPONSES.priority
  if (msg.includes('ai') || msg.includes('detect') || msg.includes('work') || msg.includes('how')) return AI_RESPONSES.ai
  return AI_RESPONSES.default
}

function TypingIndicator() {
  return (
    <div className="flex gap-1 items-center px-3 py-2">
      {[0, 1, 2].map(i => (
        <motion.div
          key={i}
          animate={{ y: [0, -4, 0] }}
          transition={{ duration: 0.6, repeat: Infinity, delay: i * 0.15 }}
          className="h-2 w-2 rounded-full bg-primary/60"
        />
      ))}
    </div>
  )
}

function renderMarkdown(text: string) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br/>')
}

export function AIChatWidget() {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '0',
      role: 'assistant',
      content: AI_RESPONSES.default,
      timestamp: new Date(),
    },
  ])
  const [input, setInput] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (open) bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, open, isTyping])

  const sendMessage = async (text: string) => {
    if (!text.trim()) return
    const userMsg: Message = { id: Date.now().toString(), role: 'user', content: text, timestamp: new Date() }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setIsTyping(true)

    // Simulate AI thinking
    await new Promise(r => setTimeout(r, 1000 + Math.random() * 800))
    setIsTyping(false)

    const reply = getBotResponse(text)
    const botMsg: Message = { id: (Date.now() + 1).toString(), role: 'assistant', content: reply, timestamp: new Date() }
    setMessages(prev => [...prev, botMsg])
  }

  return (
    <>
      {/* Toggle button */}
      <motion.button
        onClick={() => setOpen(!open)}
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        className="fixed bottom-6 right-6 z-50 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-600 to-purple-600 shadow-2xl shadow-indigo-500/30 border border-indigo-400/30 transition-all"
        aria-label="Open AI Chat"
      >
        <AnimatePresence mode="wait">
          {open ? (
            <motion.div key="close" initial={{ rotate: -90, opacity: 0 }} animate={{ rotate: 0, opacity: 1 }} exit={{ rotate: 90, opacity: 0 }}>
              <X className="h-6 w-6 text-white" />
            </motion.div>
          ) : (
            <motion.div key="open" initial={{ rotate: 90, opacity: 0 }} animate={{ rotate: 0, opacity: 1 }} exit={{ rotate: -90, opacity: 0 }}>
              <MessageCircle className="h-6 w-6 text-white" />
            </motion.div>
          )}
        </AnimatePresence>

        {/* Ping indicator */}
        {!open && (
          <span className="absolute top-1 right-1 flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-cyan-400"></span>
          </span>
        )}
      </motion.button>

      {/* Chat window */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.95 }}
            transition={{ type: 'spring', bounce: 0.2, duration: 0.4 }}
            className="fixed bottom-24 right-6 z-50 w-[350px] rounded-2xl border border-border bg-card shadow-2xl shadow-black/40 overflow-hidden flex flex-col"
            style={{ maxHeight: '520px' }}
          >
            {/* Header */}
            <div className="flex items-center gap-3 px-4 py-3 border-b border-border bg-gradient-to-r from-indigo-500/10 to-purple-500/10">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600">
                <Bot className="h-4 w-4 text-white" />
              </div>
              <div>
                <p className="text-sm font-bold text-foreground">CivicSense AI</p>
                <p className="text-[10px] text-emerald-400 flex items-center gap-1">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
                  Online • Instant replies
                </p>
              </div>
              <div className="ml-auto flex items-center gap-1">
                <Sparkles className="h-4 w-4 text-primary" />
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3" style={{ minHeight: 0 }}>
              {messages.map((msg) => (
                <motion.div
                  key={msg.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={cn('flex gap-2', msg.role === 'user' ? 'justify-end' : 'justify-start')}
                >
                  {msg.role === 'assistant' && (
                    <div className="h-6 w-6 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shrink-0 mt-1">
                      <Bot className="h-3.5 w-3.5 text-white" />
                    </div>
                  )}
                  <div className={cn(
                    'rounded-2xl px-3 py-2 max-w-[80%] text-xs leading-relaxed',
                    msg.role === 'user'
                      ? 'bg-primary text-white rounded-tr-sm'
                      : 'bg-secondary text-foreground rounded-tl-sm'
                  )}>
                    <span dangerouslySetInnerHTML={{ __html: renderMarkdown(msg.content) }} />
                  </div>
                </motion.div>
              ))}

              {isTyping && (
                <div className="flex gap-2 items-center">
                  <div className="h-6 w-6 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shrink-0">
                    <Bot className="h-3.5 w-3.5 text-white" />
                  </div>
                  <div className="rounded-2xl rounded-tl-sm bg-secondary px-1">
                    <TypingIndicator />
                  </div>
                </div>
              )}
              <div ref={bottomRef} />
            </div>

            {/* Quick questions */}
            {messages.length <= 2 && (
              <div className="px-4 pb-2 flex flex-wrap gap-1.5">
                {QUICK_QUESTIONS.map(q => (
                  <button
                    key={q}
                    onClick={() => sendMessage(q)}
                    className="text-[10px] rounded-full border border-border bg-secondary text-muted-foreground hover:border-primary/40 hover:text-primary px-2 py-1 transition-all"
                  >
                    {q}
                  </button>
                ))}
              </div>
            )}

            {/* Input */}
            <div className="px-3 py-3 border-t border-border">
              <div className="flex items-center gap-2">
                <input
                  value={input}
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && sendMessage(input)}
                  placeholder="Ask about civic services..."
                  className="flex-1 rounded-xl bg-secondary/60 border border-border px-3 py-2 text-xs text-foreground placeholder-muted-foreground focus:outline-none focus:border-primary transition-colors"
                />
                <button
                  onClick={() => sendMessage(input)}
                  disabled={!input.trim() || isTyping}
                  className="flex h-8 w-8 items-center justify-center rounded-xl bg-primary text-white disabled:opacity-40 hover:bg-primary/90 transition-all"
                >
                  <Send className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  )
}
