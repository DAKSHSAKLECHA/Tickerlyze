# Tickerlyze

Public stock-research portfolio built with React, Flask, Yahoo Finance data and free OpenRouter models. Visitors can search stocks, explore charts and indicators, track earnings, update a shared watchlist and generate or view saved AI summaries. No login is required; shared records are public.

## Run locally

Use Python 3.13 and Node.js 20.19 or newer.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe app.py
```

Set `OPENROUTER_API_KEY` in `backend/.env` to enable AI generation. In another terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173`. Local Flask listens only on `127.0.0.1`; the debugger is disabled. Provider credentials belong only on the backend and must never be committed or embedded in frontend code.

## Deploy

- Backend root: `backend`. Use a maintained Python 3.13 release and install `requirements.txt`, which uses pinned constraints from `requirements.lock.txt`. Start with `gunicorn "app:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`.
- Render: set the Start Command above in the service settings and set Health Check Path to `/api/health`. Render supplies `PORT`; do not override it. If the service still uses `python app.py`, startup detects `RENDER=true` and binds to `0.0.0.0`, but Gunicorn is recommended for production.
- Frontend root: `frontend`. Build with `npm run build`; publish `dist`. Check the backend destination in `frontend/vercel.json`.
- Set `APP_ENV=production`, `OPENROUTER_API_KEY` and exact trusted frontend URLs in `CORS_ORIGINS`. No password or session secret is required. Public endpoints retain origin checks, input validation, bounded work and rate limits.
- Local SQLite uses `backend/storage` by default. Hosted data needs persistent storage or `DATABASE_URL` for PostgreSQL with `sslmode=require` or stronger. Verify the host's TLS, backups, effective security headers and actual proxy chain before setting `TRUST_PROXY_COUNT`.
- In-flight work is shared in memory under the documented single-worker setup. Multiple processes require shared admission control. Frontend CSP permits inline styles for React/Recharts while blocking inline scripts.

## Data and AI

The in-app Privacy & data use page explains the shared demo, providers and retention. AI receives public market facts through OpenRouter, with restricted data collection, zero-data-retention routing and zero model pricing. Compatible free providers can be unavailable; cached research keeps its original generation time.

AI chooses summary highlights; all supplied supporting observations and concerns are displayed. Model/method provenance, retrieval time and source price time are retained. Data may be delayed or wrong, and historical indicators do not predict returns. Educational use only; no buy/sell recommendations or independent news research.

At most 100 latest-symbol analyses and 256 snapshots are retained. Remove watchlist symbols in the UI. To deliberately erase saved research and snapshots while preserving the watchlist, run `.\.venv\Scripts\python.exe manage.py purge-research --confirm` from `backend`. Hosting logs and backups require separate controls.

## Verify the build

```powershell
cd backend
.\.venv\Scripts\python.exe -m pip check
cd ../frontend
npm run build
```

Keep dependency locks updated and scan dependencies when upgrading them.
