'use client'

import { useRef, useState, useCallback } from 'react'
import Image from 'next/image'
import { Upload, Camera, X, ImageIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

interface UploadBoxProps {
  onFileSelect: (file: File) => void
  previewUrl?: string | null
  onClear?: () => void
}

export function UploadBox({ onFileSelect, previewUrl, onClear }: UploadBoxProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const cameraRef = useRef<HTMLInputElement>(null)
  const [dragOver, setDragOver] = useState(false)

  const handleFile = useCallback(
    (file: File) => {
      if (file && file.type.startsWith('image/')) {
        onFileSelect(file)
      }
    },
    [onFileSelect]
  )

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setDragOver(false)
      const file = e.dataTransfer.files[0]
      if (file) handleFile(file)
    },
    [handleFile]
  )

  const onDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(true)
  }

  const onDragLeave = () => setDragOver(false)

  if (previewUrl) {
    return (
      <div className="relative rounded-xl border border-border overflow-hidden bg-secondary">
        <div className="relative h-64 w-full">
          <Image
            src={previewUrl}
            alt="Uploaded issue"
            fill
            className="object-cover"
          />
        </div>
        <button
          onClick={onClear}
          className="absolute top-2 right-2 flex h-7 w-7 items-center justify-center rounded-full bg-black/60 text-white hover:bg-black/80 transition-colors"
          aria-label="Remove image"
        >
          <X className="h-4 w-4" />
        </button>
        <div className="absolute bottom-0 inset-x-0 bg-gradient-to-t from-black/60 p-3">
          <p className="text-xs text-white/80">Image ready for analysis</p>
        </div>
      </div>
    )
  }

  return (
    <div
      onDrop={onDrop}
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      className={cn(
        'flex flex-col items-center justify-center gap-4 rounded-xl border-2 border-dashed p-10 text-center transition-colors cursor-pointer',
        dragOver
          ? 'border-primary bg-primary/5'
          : 'border-border hover:border-primary/40 hover:bg-secondary/40'
      )}
      onClick={() => inputRef.current?.click()}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
      aria-label="Upload image area"
    >
      <div className="flex h-14 w-14 items-center justify-center rounded-full bg-secondary">
        <ImageIcon className="h-6 w-6 text-muted-foreground" />
      </div>
      <div>
        <p className="text-sm font-medium text-foreground">
          Drag & drop an image here
        </p>
        <p className="text-xs text-muted-foreground mt-1">
          PNG, JPG, WEBP up to 10MB
        </p>
      </div>
      <div className="flex gap-3">
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation()
            inputRef.current?.click()
          }}
          className="flex items-center gap-2 rounded-lg border border-border bg-secondary px-4 py-2 text-sm text-foreground hover:border-primary/50 transition-colors"
        >
          <Upload className="h-4 w-4" />
          Browse Files
        </button>
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation()
            cameraRef.current?.click()
          }}
          className="flex items-center gap-2 rounded-lg border border-border bg-secondary px-4 py-2 text-sm text-foreground hover:border-primary/50 transition-colors"
        >
          <Camera className="h-4 w-4" />
          Use Camera
        </button>
      </div>

      {/* Hidden file inputs */}
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0]
          if (file) handleFile(file)
        }}
      />
      <input
        ref={cameraRef}
        type="file"
        accept="image/*"
        capture="environment"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0]
          if (file) handleFile(file)
        }}
      />
    </div>
  )
}
