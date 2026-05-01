import { cn } from '@/lib/utils'

interface EntityChipProps {
  label: string
  type: "person' | "org' | 'date' | 'law' | 'amount'
  className?: string
}

const typeStyles: Record<EntityChipProps['type'], string> = {
  person: "bg-blue-50 text-blue-700 border-blue-200',
  org: "bg-violet-50 text-violet-700 border-violet-200',
  date: "bg-amber-50 text-amber-700 border-amber-200',
  law: "bg-slate-100 text-slate-600 border-slate-200',
  amount: "bg-emerald-50 text-emerald-700 border-emerald-200',
}

const typeLabels: Record<EntityChipProps["type'], string> = {
  person: "Person',
  org: "Org',
  date: "Date',
  law: "Law',
  amount: "Amount',
}

export default function EntityChip({ label, type, className }: EntityChipProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border',
        typeStyles[type],
        className
      )}
    >
      <span className="text-[9px] uppercase tracking-[0.08em] opacity-50 font-bold">
        {typeLabels[type]}
      </span>
      {label}
    </span>
  )
}
