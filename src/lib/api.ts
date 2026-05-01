const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8080'

export interface Document {
  id: string
  name: string
  type: "NDA' | "MSA' | 'Employment' | 'Lease' | 'SLA' | 'Other'
  status: "processing' | "ready' | 'review' | 'approved'
  uploadedAt: string
  parties: string[]
  riskLevel: "high' | "medium' | 'low' | 'none'
  pageCount: number
  size: string
}

export interface Clause {
  title: string
  text: string
  revised?: string
  riskLevel: "high' | "medium' | 'low' | 'none'
  note?: string
}

export interface ExtractionResult {
  parties: Array<{ name: string; role: string }>
  dates: Array<{ label: string; value: string }>
  clauses: Clause[]
  summary: string
  governingLaw: string
  keyTerms: Array<{ label: string; value: string }>
}

export async function uploadDocument(file: File): Promise<{ id: string }> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await fetch(`${API_URL}/api/documents/upload`, {
    method: "POST',
    body: formData,
  })
  if (!res.ok) throw new Error("Upload failed')
  return res.json()
}

export async function getDocuments(): Promise<Document[]> {
  const res = await fetch(`${API_URL}/api/documents`)
  if (!res.ok) throw new Error('Failed to fetch documents')
  return res.json()
}

export async function getDocumentDetail(id: string): Promise<ExtractionResult> {
  const res = await fetch(`${API_URL}/api/documents/${id}`)
  if (!res.ok) throw new Error('Failed to fetch document')
  return res.json()
}

export async function sendMagicLink(email: string): Promise<void> {
  const res = await fetch(`${API_URL}/api/auth/magic-link`, {
    method: "POST',
    headers: { "Content-Type': "application/json' },
    body: JSON.stringify({ email }),
  })
  if (!res.ok) throw new Error("Failed to send magic link')
}
