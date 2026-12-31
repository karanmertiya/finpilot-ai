# FinPilot AI — Deployment Setup

## Local development

Run commands from the repository root. Copy `.env.example` to `.env`; the checked-in values are for local development only.

```powershell
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python scripts/seed_data.py
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

In a second terminal:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

Open `http://localhost:3000`. The frontend calls the API at `http://localhost:8000/api/v1` and signs in to the synthetic demo account. For chat responses without a provider key, set `LLM_PROVIDER=mock` in the root `.env`; for Gemini, set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY`.

## Docker Compose (local)

From the repository root:

```powershell
docker compose up --build -d
docker compose exec backend python /app/scripts/seed_data.py
```

The seed command loads the demo transactions, budgets, goals, and sample document. Compose uses local-only Postgres credentials and a development JWT key. Do not use that configuration for a public deployment.

## Hosted deployment: Render API + Vercel frontend

FinPilot's auth is implemented in its FastAPI backend with JWTs. It does not use Supabase Auth. Its database can be any reachable PostgreSQL service, including Supabase Postgres or Neon; the document embeddings are stored as JSON, so no `pgvector` extension is required.

### 1. PostgreSQL

Create a PostgreSQL database in Supabase, Neon, or another provider. Copy a PostgreSQL connection string and use it as Render's `DATABASE_URL`. For a public database connection, use the provider's SSL connection string (commonly ending with `?sslmode=require`). Keep the database password private.

### 2. Render API

Create a Render Blueprint from this repository's root `render.yaml`. The Blueprint installs the backend requirements, starts FastAPI on Render's `$PORT`, and checks `/api/v1/health`.

Before the first deploy, set these prompted values in Render:

- `DATABASE_URL`: the PostgreSQL connection string from step 1.
- `CORS_ORIGINS`: a JSON array containing the exact Vercel site origin, such as `["https://your-project.vercel.app"]`. Add a custom domain as another entry if you use one.

Render generates `SECRET_KEY`. The Blueprint runs `scripts/seed_data.py` once after its first successful deploy so the demo sign-in has sample data. The health endpoint returns HTTP 503 if PostgreSQL cannot be reached.

The Blueprint defaults to the deterministic `mock` chat provider, so the API starts without an AI key. To use Gemini, set `LLM_PROVIDER=gemini` and add `GEMINI_API_KEY` in Render's environment settings.

### 3. Vercel frontend

Import the same repository in Vercel and set **Root Directory** to `frontend`. Add this environment variable for Production and Preview:

```text
NEXT_PUBLIC_API_URL=https://YOUR-RENDER-SERVICE.onrender.com/api/v1
```

Deploy or redeploy after adding/changing the variable. Next.js embeds `NEXT_PUBLIC_*` values in the browser bundle at build time, so an old deployment will keep its previous API URL. The value is public; never put database credentials, JWT secrets, or AI provider keys in Vercel's `NEXT_PUBLIC_*` variables.

After the Vercel URL is known, make sure Render's `CORS_ORIGINS` includes that exact origin and redeploy the API if you changed it. Keep the trailing slash off `NEXT_PUBLIC_API_URL`.

## What goes where

| Value | Set it in | Used by |
| --- | --- | --- |
| `DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`, `GEMINI_API_KEY` | Render service environment | FastAPI API and auth |
| `NEXT_PUBLIC_API_URL` | Vercel project environment | Browser frontend |
| Supabase Auth keys / redirect URLs | Not used by FinPilot | GitChat uses Supabase Auth instead |

Back up the hosted PostgreSQL database using the database provider's backup/export tools before changing schemas or deleting data.