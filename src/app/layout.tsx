import type { Metadata } from 'next'
import { Space_Grotesk } from 'next/font/google'
import './globals.css'

const spaceGrotesk = Space_Grotesk({
  subsets: ['latin'],
  variable: "--font-space-grotesk',
  weight: ["300', '400', '500', '600', '700'],
})

export const metadata: Metadata = {
  title: "Lex AI — Contract Automation for Law Firms',
  description:
    "AI-powered contract analysis. Extract parties, dates, risk clauses, and generate redlines in under 30 seconds.',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={spaceGrotesk.variable}>
      <body className="font-sans bg-[#f7f6f3] text-[#0f0f0d] antialiased">
        {children}
      </body>
    </html>
  )
}
