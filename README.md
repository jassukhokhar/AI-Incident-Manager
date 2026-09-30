# 🛡️ AI Incident Manager

An intelligent, full-stack **SRE platform** that ingests raw production logs and automatically
analyzes them through a **7-agent LangGraph pipeline** — extracting the failure, finding the
root cause (grounded in **RAG** over past incidents), assessing severity, recommending fixes,
and generating a full post-mortem report.

🔗 **Live App (Vercel):** https://ai-incident-manager-chi.vercel.app/

---

## ✨ Features

- **7-Agent LangGraph Pipeline** — `log_analyzer → root_cause → monitoring → severity → fix → recovery → report`, each step enriching a shared state with per-agent fallbacks.
- **RAG-Grounded Root Cause Analysis** — embeds each incident and runs a `pgvector` cosine-similarity search over past incidents to ground the diagnosis in history.
- **Async Processing** — `POST /incidents` returns instantly (`202`); the AI pipeline runs in the background so the UI never blocks.
- **Live Progress Streaming (SSE)** — watch each agent complete in real time.
- **Context-Aware Incident Chatbot** — ask questions about a specific incident, grounded in its analysis.
- **Analytics Dashboard** — 7-day incident trend + severity breakdown charts.
- **Firebase Auth + RBAC** — secure login with a configured admin role.
- **Security-Hardened** — token revocation checks, rate limiting, input caps, prompt-injection guards, IDOR protection, and ORM-only queries (no SQL injection).

---

## 🛠️ Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Frontend** | React 19, Vite, Tailwind CSS v4, React Router 7, Framer Motion, Recharts |
| **Backend** | FastAPI, Uvicorn, Pydantic v2, SlowAPI, Python 3.14 |
| **Agentic AI** | LangGraph, LangChain, Groq (`openai/gpt-oss-20b`, `openai/gpt-oss-120b`) |
| **RAG / Embeddings** | Google Gemini (`gemini-embedding-001`, 768-dim), pgvector |
| **Database** | PostgreSQL 17 + `pgvector`, SQLAlchemy 2.0 |
| **Auth** | Firebase Authentication + `firebase-admin` |
| **Deploy** | Vercel (frontend), Render (backend + Postgres), Docker Compose (local) |

---

## 🐳 Run with Docker

Spin up the full stack (FastAPI + PostgreSQL/pgvector + Nginx + Prometheus + Grafana) locally.

**Prerequisites:** [Docker](https://www.docker.com/) installed and running.

1. **Add your secrets** to `backend/.env`:
   ```env
   GROQ_API_KEY=your_groq_key
   GEMINI_API_KEY=your_gemini_key
   ADMIN_EMAIL=you@example.com
   ```
   And place your Firebase service-account JSON at `backend/firebase-service-account.json`
   (git-ignored — never commit it).

2. **Build & launch:**
   ```bash
   docker compose up --build
   ```

3. **Open:**
   | Service | URL |
   |---------|-----|
   | App (via Nginx) | http://localhost:8080 |
   | Grafana | http://localhost:3000 |
   | Prometheus | http://localhost:9090 |

4. **Stop:** `docker compose down` (add `-v` to also wipe the database volume).

> Optionally scale the API behind Nginx: `docker compose up --build --scale app=3`

---

## 📂 Project Structure

```
AI-IncidentManager/
├── backend/
│   ├── src/
│   │   ├── main.py                 # FastAPI app + all routes
│   │   ├── auth/deps.py            # Firebase token verification + RBAC
│   │   ├── ai/
│   │   │   ├── graph.py            # LangGraph 7-agent workflow
│   │   │   ├── agents.py           # the 7 agent functions
│   │   │   ├── retrieval.py        # RAG: embed / index / recall
│   │   │   ├── client.py           # Groq LLM client
│   │   │   ├── prompts.py          # per-agent system prompts
│   │   │   └── schemas.py          # Pydantic output schemas
│   │   ├── pipeline/               # deterministic log pre-processing
│   │   ├── services/               # background pipeline runner
│   │   └── db/                     # SQLAlchemy models + engine
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                       # React SPA (Vite)
│   └── src/
│       ├── api.js                  # fetch wrappers + auth headers
│       ├── firebase.js             # Firebase client config
│       └── components/             # dashboard, auth, landing page
├── nginx/                          # local reverse proxy
├── docker-compose.yml              # full local stack
└── README.md
```
