import {
  AlertTriangle,
  Trash2,
  Lightbulb,
  Droplets,
  Construction,
  type LucideIcon,
} from 'lucide-react'
import type { Category } from '@/lib/demo-data'

export const CATEGORY_ICONS: Record<Category, LucideIcon> = {
  Pothole: AlertTriangle,
  Garbage: Trash2,
  'Broken Streetlight': Lightbulb,
  Waterlogging: Droplets,
  'Damaged Road': Construction,
}
