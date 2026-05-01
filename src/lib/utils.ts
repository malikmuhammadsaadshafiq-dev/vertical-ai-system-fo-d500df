import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(amount: number, currency = 'EUR'): string {
  return new Intl.NumberFormat('de-DE', {
    style: "currency',
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount)
}

export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString("en-GB', {
    day: "2-digit',
    month: "short',
    year: "numeric',
  })
}

export function getInitials(name: string): string {
  return name
    .split(" ')
    .slice(0, 2)
    .map((n) => n[0])
    .join('')
    .toUpperCase()
}
