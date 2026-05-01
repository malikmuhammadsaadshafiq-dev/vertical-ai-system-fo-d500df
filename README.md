<div align="center">

<svg width="100%" viewBox="0 0 1200 320" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="hero" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#0ea5e9"/><stop offset="50%" stop-color="#8b5cf6"/><stop offset="100%" stop-color="#ec4899"/></linearGradient><pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M 48 0 L 0 0 0 48" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="1"/></pattern></defs><rect width="1200" height="320" fill="url(#hero)"/><rect width="1200" height="320" fill="url(#grid)"/><text x="600" y="180" font-family="system-ui,Inter,sans-serif" font-size="64" font-weight="800" fill="white" text-anchor="middle" letter-spacing="-1">[Vertical AI System for Legal Services] Deploy MVP: Vercel (Next.js frontend) + GitHub repo. Backend on Railway/Fly.io with persistent volume for SQLite + uploads. Env: NVIDIA_API_KEY, NVIDIA_BASE_URL, JWT_SECRET, NEXT_PUBLIC_API_URL. GitHub Actions CI</text><text x="600" y="230" font-family="system-ui,Inter,sans-serif" font-size="18" font-weight="500" fill="rgba(255,255,255,.85)" text-anchor="middle">Built autonomously by MVP Factory</text></svg>

# [Vertical AI System for Legal Services] Deploy MVP: Vercel (Next.js frontend) + GitHub repo. Backend on Railway/Fly.io with persistent volume for SQLite + uploads. Env: NVIDIA_API_KEY, NVIDIA_BASE_URL, JWT_SECRET, NEXT_PUBLIC_API_URL. GitHub Actions CI

> Vercel (Next.js frontend) + GitHub repo. Backend on Railway/Fly.io with persistent volume for SQLite + uploads. Env: NVIDIA_API_KEY, NVIDIA_BASE_URL, JWT_SECRET, NEXT_PUBLIC_API_URL. GitHub Actions CI: pytest + npm build on PR.

<svg width="100%" viewBox="0 0 920 36" xmlns="http://www.w3.org/2000/svg"><style>.bl{font-family:system-ui,sans-serif;font-size:12px;font-weight:600}</style><rect x="0" y="0" width="96" height="28" rx="6" fill="#000000"/><text class="bl" x="48.0" y="18" text-anchor="middle" fill="#fff">Next.js 14</text><rect x="102" y="0" width="80" height="28" rx="6" fill="#61dafb"/><text class="bl" x="142.0" y="18" text-anchor="middle" fill="#000">React 18</text><rect x="188" y="0" width="96" height="28" rx="6" fill="#3178c6"/><text class="bl" x="236.0" y="18" text-anchor="middle" fill="#fff">TypeScript</text><rect x="290" y="0" width="112" height="28" rx="6" fill="#06b6d4"/><text class="bl" x="346.0" y="18" text-anchor="middle" fill="#fff">Tailwind CSS</text><rect x="408" y="0" width="80" height="28" rx="6" fill="#009688"/><text class="bl" x="448.0" y="18" text-anchor="middle" fill="#fff">FastAPI</text><rect x="494" y="0" width="104" height="28" rx="6" fill="#3776ab"/><text class="bl" x="546.0" y="18" text-anchor="middle" fill="#fff">Python 3.11</text><rect x="604" y="0" width="80" height="28" rx="6" fill="#000000"/><text class="bl" x="644.0" y="18" text-anchor="middle" fill="#fff">Vercel</text><rect x="690" y="0" width="80" height="28" rx="6" fill="#10b981"/><text class="bl" x="730.0" y="18" text-anchor="middle" fill="#fff">MIT</text></svg>

</div>

## Overview

Vercel (Next.js frontend) + GitHub repo. Backend on Railway/Fly.io with persistent volume for SQLite + uploads. Env: NVIDIA_API_KEY, NVIDIA_BASE_URL, JWT_SECRET, NEXT_PUBLIC_API_URL. GitHub Actions CI: pytest + npm build on PR.

This repository was generated end-to-end by **[MVP Factory](https://github.com/malikmuhammadsaadshafiq-dev)** — a multi-agent system where specialized AI engineers (CTO, Frontend, Backend, Tester, Deployer, QA) collaborate to research, design, build, and ship production MVPs.

## Architecture

<svg width="100%" viewBox="0 0 900 200" xmlns="http://www.w3.org/2000/svg"><defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#475569"/></marker></defs><style>.box{fill:#fff;stroke:#cbd5e1;stroke-width:2;rx:10}.label{font-family:system-ui,sans-serif;font-size:14px;font-weight:600;fill:#0f172a}.sub{font-family:system-ui,sans-serif;font-size:11px;fill:#64748b}</style><rect class="box" x="20"  y="60" width="160" height="80" rx="10"/><text class="label" x="100" y="95"  text-anchor="middle">Browser</text><text class="sub"   x="100" y="115" text-anchor="middle">React + Tailwind</text><rect class="box" x="220" y="60" width="160" height="80" rx="10"/><text class="label" x="300" y="95"  text-anchor="middle">Next.js 14</text><text class="sub"   x="300" y="115" text-anchor="middle">App Router · Vercel</text><rect class="box" x="420" y="60" width="160" height="80" rx="10"/><text class="label" x="500" y="95"  text-anchor="middle">FastAPI</text><text class="sub"   x="500" y="115" text-anchor="middle">Python serverless</text><rect class="box" x="620" y="60" width="160" height="80" rx="10"/><text class="label" x="700" y="95"  text-anchor="middle">Storage</text><text class="sub"   x="700" y="115" text-anchor="middle">SQLite / Postgres</text><line x1="180" y1="100" x2="218" y2="100" stroke="#475569" stroke-width="2" marker-end="url(#arr)"/><line x1="380" y1="100" x2="418" y2="100" stroke="#475569" stroke-width="2" marker-end="url(#arr)"/><line x1="580" y1="100" x2="618" y2="100" stroke="#475569" stroke-width="2" marker-end="url(#arr)"/></svg>

The frontend is a Next.js 14 app deployed on Vercel; the backend is a FastAPI service running as Vercel Python serverless functions; storage defaults to SQLite for local development and is swappable for Postgres in production.

## Features

- **Modern UI** — Next.js 14 App Router, React 18, Tailwind CSS
- **Type-safe** — full TypeScript across the stack
- **Serverless-ready** — Python API runs on Vercel `@vercel/python`
- **Tested** — unit and integration tests in `api/` and `__tests__/`
- **CI/CD** — automatic deploys on every push to `main`
- **Open source** — MIT licensed, ready to fork and ship

## Quick Start

```bash
git clone <repo-url>
cd <repo>
npm install
npm run dev          # http://localhost:3000
```

For the Python API:

```bash
cd api
pip install -r requirements.txt
uvicorn index:app --reload --port 8000
```

## Environment

Copy `.env.example` (when present) to `.env.local` and fill in your own values. **Never commit real keys.**

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
DATABASE_URL=YOUR_DATABASE_URL_HERE
YOUR_API_KEY=YOUR_API_KEY_HERE
```

## API Reference

| Endpoint        | Method | Description                |
|-----------------|--------|----------------------------|
| `/api/health`   | GET    | Health check               |
| `/api/...`      | GET    | Domain endpoints — see `api/` |

## Project Structure

```
.
├── api/                # Python FastAPI serverless functions
├── src/
│   ├── app/            # Next.js App Router pages
│   ├── components/     # React components
│   └── lib/            # Shared utilities
├── public/             # Static assets
├── package.json
├── vercel.json         # Python runtime config
└── README.md
```

## Deployment

This project deploys to Vercel automatically. To deploy manually:

```bash
npm install -g vercel
vercel --prod
```

## Contributing

Issues and PRs welcome — this is a public sandbox for autonomous-agent-built software.

## License

MIT © [Vertical AI System for Legal Services] Deploy MVP: Vercel (Next.js frontend) + GitHub repo. Backend on Railway/Fly.io with persistent volume for SQLite + uploads. Env: NVIDIA_API_KEY, NVIDIA_BASE_URL, JWT_SECRET, NEXT_PUBLIC_API_URL. GitHub Actions CI, generated by [MVP Factory](https://github.com/malikmuhammadsaadshafiq-dev) autonomous agents.
