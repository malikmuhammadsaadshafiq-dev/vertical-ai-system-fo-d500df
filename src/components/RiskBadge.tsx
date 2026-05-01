import { AlertTriangle, CheckCircle, AlertCircle, Info } from 'lucide-react'
import { cn } from '@/lib/utils'

interface RiskBadgeProps {
  level: "high' | "medium' | 'low' | 'none'
  label?: string
  className?: string
}

const config = {
  high: {
    styles: "bg-red-50 text-red-700 border-red-200',
    icon: AlertTriangle,
    defaultLabel: "High Risk',
  },
  medium: {
    styles: "bg-amber-50 text-amber-700 border-amber-200',
    icon: AlertCircle,
    defaultLabel: "Medium Risk',
  },
  low: {
    styles: "bg-emerald-50 text-emerald-700 border-emerald-200',
    icon: Info,
    defaultLabel: "Low Risk',
  },
  none: {
    styles: "bg-slate-50 text-slate-500 border-slate-200',
    icon: CheckCircle,
    defaultLabel: "Clear',
  },
}

export default function RiskBadge({ level, label, className }: RiskBadgeProps) {
  const { styles, icon: Icon, defaultLabel } = config[level]
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border',
        styles,
        className
      )}
    >
      <Icon size={11} strokeWidth={2} />
      {label ?? defaultLabel}
    </span>
  )
}
