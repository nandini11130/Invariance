# Invariant — Setup & Demo Instructions

Step-by-step guide to get the app running and walk through the demo. For technical details
(project layout, API docs, contribution workflow) see [README.md](README.md).

## 1. Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer
- Git

## 2. Get the code

```powershell
git clone https://github.com/Infosys-EAIS-CRL-AI-Hackathon/GitHappens_Bangalore_EmpID_1415586.git
cd GitHappens_Bangalore_EmpID_1415586
```

## 3. Start the backend

Open a terminal:

```powershell
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Leave this terminal running. Verify it's up by opening http://127.0.0.1:8000/api/health — it
should return `{"status":"ok"}`.

## 4. Start the frontend

Open a **second** terminal:

```powershell
cd frontend
npm install
npm run dev
```

Leave this running too. It serves the app at http://localhost:3000.

No API keys are required — without an `OPENAI_API_KEY`, the app automatically uses a
deterministic, catalog-grounded fallback instead of a live LLM call, so the full demo still works.

## 5. Open the app

Go to **http://localhost:3000** in your browser.

## 6. Walk through the demo

Click each scenario card and watch the pipeline unfold in the "Investigation Timeline" panel:

1. **Truncated Postal Code (GREEN)** — low-risk fix. Click the card, then click
   **Zero-Touch Auto-Replay**. Watch it pass the pre-flight dry-run and auto-complete with no
   human involved. Check the "Business KPI Impact" panel and the SHA-256 audit ledger entry.

2. **Dark Store Node Decommissioned (AMBER)** — routing fix, higher risk. Click the card, then
   **Request Maker-Checker Approval**. Pick a role (Fulfillment Director / Integration Manager),
   review the AI-drafted justification (editable), then **Sign & Replay**.

3. **Black Friday Bundle UOM Drift (RED)** — highest risk (touches quantity/inventory). Same
   maker-checker flow as above, but notice the higher risk score and why it's blocked from
   auto-replay.

You can also jump straight to a specific demo via `http://localhost:3000/demo/autonomous-fix` or
`http://localhost:3000/demo/high-risk-block`.

## 7. Troubleshooting

- **`ModuleNotFoundError: No module named 'app'`** — run uvicorn from inside `backend/`, not the
  repo root: `python -m uvicorn app.main:app --reload --port 8000`.
- **Port already in use** — another process is bound to 8000 or 3000; stop it or change the port
  (`--port 8001` for uvicorn, or `set PORT=3001 && npm run dev` for Next.js).
- **Frontend shows a network/CORS error calling the API** — make sure the backend terminal is
  still running and `CORS_ORIGINS` (backend `.env`) includes `http://localhost:3000` (it does by
  default).
- **Blank/500 page after a dependency upgrade** — delete `frontend/.next` and
  `frontend/node_modules`, then `npm install` again.
