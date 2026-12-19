# QuickCart AI

**Your Intelligent Shopping Companion.**

QuickCart AI is an AI-powered intelligent shopping platform designed to understand everyday shopping needs, discover relevant products, interpret recipes and help users build smarter, more organized shopping baskets.

QuickCart AI is positioned as a broader intelligent shopping experience — not merely a grocery shopping assistant. It combines natural-language understanding, semantic product matching, recipe interpretation, basket optimization and trip/event planning into one platform.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Vision and Mission](#vision-and-mission)
3. [Current Features](#current-features)
4. [How QuickCart AI Works](#how-quickcart-ai-works)
5. [System Architecture](#system-architecture)
6. [Technology Stack](#technology-stack)
7. [Repository Folder Structure](#repository-folder-structure)
8. [Prerequisites](#prerequisites)
9. [Installation and Local Setup](#installation-and-local-setup)
10. [Environment Variables](#environment-variables)
11. [Running Frontend and Backend](#running-frontend-and-backend)
12. [API Documentation](#api-documentation)
13. [Testing Instructions](#testing-instructions)
14. [Production Deployment (Vercel + Render)](#production-deployment-vercel--render)
15. [Future Roadmap](#future-roadmap)
16. [Current Limitations](#current-limitations)
17. [Team and Contributions](#team-and-contributions)
18. [License Status](#license-status)

---

## Project Overview

### The problem

Everyday shopping is fragmented and time-consuming. Users juggle handwritten lists, recipe ingredient scaling, basket budgeting, travel packing lists and event shopping across multiple apps and retailers. There is no single assistant that understands a free-text shopping situation, maps it to real products, and returns an organized, budget-aware basket.

### What QuickCart AI solves

QuickCart AI makes shopping more intelligent, convenient and organized by:

- Turning plain-language requests (e.g. "paneer butter masala for 4 people" or "a 3-day Goa trip for 2") into structured shopping requirements.
- Matching requests to relevant products using semantic search rather than keyword-only lookup.
- Scaling recipe ingredients to serving size and consolidating them into an optimized basket.
- Generating day-by-day travel meal plans and quantity calculations (including drinking water).
- Producing category-organized, budget-aware shopping lists for trips and events.

The platform works end-to-end using a built-in sample catalogue with no external account required. Live retailer availability can optionally be queried when a QuickCommerceAPI key and paid-provider credits are available.

---

## Vision and Mission

**Vision:** To be the most intelligent, convenient and organized shopping companion for everyday households — helping people buy what they need, nothing more and nothing less.

**Mission:** To give every shopper an AI assistant that understands natural-language shopping needs, discovers the right products, interprets recipes and plans baskets, trips and events — all while staying transparent about prices, availability and budget.

---

## Current Features

The table below distinguishes **implemented** features (available in the current codebase) from **planned** features (on the roadmap, not yet built). No planned feature is described as available.

| Feature | Status | Description |
|---|---|---|
| AI Shopping Assistant | Implemented | Understands a free-text shopping situation (Ask QuickCart) and returns structured requirements, product recommendations matched to the catalogue, safety notes and an estimated total. |
| Recipe Assistant | Implemented | Parses natural-language recipe requests, scales ingredients to serving count, and returns cooking instructions and dietary information. |
| Intelligent Product Discovery | Implemented | Searches the sample product catalogue by semantics and supports an explicit live mode when QuickCommerceAPI is configured. |
| Semantic Product Matching | Implemented | Ranks products using sentence embeddings (`sentence-transformers`) and a FAISS vector index, with a TF-IDF fallback and category constraints to avoid cross-category mismatches. |
| Smart Basket Optimization | Implemented | Consolidates ingredients from one or more recipes into priced line items, flags unmatched ingredients for review, and estimates a total. |
| Trip Planner | Implemented | Generates a day-by-day travel meal plan, quantity calculations (including drinking water), a category-organized priced basket and budget handling from destination, duration and travellers. |
| Event Planner | Implemented | Generates an event shopping list with calculated requirements, a priced basket, optional live retailer comparison (when live data is available) and budget handling. |
| Shopping List / List Recognition | Implemented | Matches pasted grocery lists against the product catalogue and lets users add matches to the basket. |

Experimental behaviours and data sources:

- Core planning features (recipes, basket, trip, event, Ask QuickCart, product discovery in sample mode) use the built-in **sample catalogue**. Prices and availability are illustrative estimates, not live retailer prices, and no real order is placed.
- Live retailer search (`/api/v1/search-products`, `/api/v1/products/search` with `mode="live"`, Event Planner with `use_live=true`) requires `QUICKCOMMERCE_API_KEY`. Without a key or when the provider fails, live search returns an explicit error/empty result and never fabricates sample products as live data.
- Instamart OAuth endpoints are demo stubs and require live Swiggy developer credentials for real use.

---

## How QuickCart AI Works

1. **User input** — A shopper types a natural-language request into the React frontend (Home search bar, AI Assistant, Trip Planner, Event Planner, Recipes or Shopping List page).
2. **Request reaches the backend** — In development, Vite proxies `/api/v1` calls to the FastAPI backend on `http://127.0.0.1:8000`. In production, the frontend uses `VITE_API_BASE_URL` (the Render backend URL).
3. **Situation understanding** — For shopping/trip/event requests, the backend parses the intent (category, duration, people, budget, problems) using `personal_shopping/situation_understanding.py`.
4. **Product matching** — The backend ranks products from the sample catalogue using semantic search (`sentence-transformers` + `faiss-cpu`, with a TF-IDF fallback if model loading is unavailable) in `product_intelligence/semantic_search.py`, applying category constraints so a vegetable never matches a cleaning product.
5. **Plan/basket assembly** — The relevant engine (travel planner, event planner, basket optimization or recipe intelligence) builds quantities, prices and a day-by-day or category-organized plan.
6. **Response** — The backend returns structured JSON (basket, meal plan, trip plan, event list, or product results) which the frontend renders.
7. **Live lookup (optional)** — If `QUICKCOMMERCE_API_KEY` is configured, live product search can query Blinkit, Zepto and Swiggy Instamart via QuickCommerceAPI. Live results are marked `source: "live"` and cached in memory for 10 minutes to reduce credit usage.

---

## System Architecture

```mermaid
graph TD
    User[Shopper / User]
    Frontend[Frontend<br/>React 18 + TypeScript + Vite<br/>pages: Home, Recipes, Trip Planner,<br/>Event Planner, Ask QuickCart, About]
    Backend[Backend<br/>FastAPI + Pydantic + Uvicorn<br/>backend/app/main.py]
    PS[Personal Shopping<br/>situation understanding +<br/>recommendations + need generator]
    SS[Product Intelligence<br/>semantic search + sample catalogue]
    TP[Travel Planner<br/>day-by-day meals + water calc + basket]
    EP[Event Planner<br/>event shopping list + budget]
    BO[Basket Optimization<br/>recipe basket consolidation]
    RI[Recipe Intelligence<br/>recipe parsing + scaling]
    Catalogue[(Sample Product Catalogue<br/>product_intelligence/sample_catalogue.py)]
    Embeddings[Embeddings + Vector Index<br/>sentence-transformers + faiss-cpu]
    QCAPI[(QuickCommerceAPI<br/>Blinkit / Zepto / Instamart<br/>optional, needs API key)]

    User --> Frontend
    Frontend -->|HTTP /api/v1 (proxy or VITE_API_BASE_URL)| Backend
    Backend --> PS
    Backend --> SS
    Backend --> TP
    Backend --> EP
    Backend --> BO
    Backend --> RI
    SS --> Embeddings
    Embeddings --> Catalogue
    Backend -.->|optional<br/>QUICKCOMMERCE_API_KEY| QCAPI
```

---

## Technology Stack

**Backend (Python 3.12+)**

| Layer | Technology | Purpose |
|---|---|---|
| API framework | FastAPI | REST API, automatic OpenAPI/Swagger docs |
| Data validation | Pydantic v2 | Request/response schemas |
| ASGI server | Uvicorn | Runs the FastAPI application |
| Vector search | sentence-transformers + faiss-cpu + numpy | Semantic product embeddings and ranking |
| Text fallback | scikit-learn (TF-IDF) | Keyword/semantic fallback when embeddings are unavailable |
| Database ORM | SQLAlchemy | Installed dependency; no database models or server-side persistence are implemented yet (the app is stateless). |
| Testing | pytest + httpx | Unit and integration tests |
| MCP | mcp | Installed dependency for future MCP work; no current endpoint uses it. |

**Frontend (TypeScript / React)**

| Layer | Technology | Purpose |
|---|---|---|
| UI framework | React 18 | Component-based interface |
| Build tool | Vite 5 | Dev server and production bundling |
| Language | TypeScript | Static typing |
| Styling | CSS + React Bootstrap | Components and layout |
| Icons | lucide-react | Iconography |
| Routing | react-router-dom 6 | Client-side navigation |
| State | zustand (persist) | Basket state persisted in browser `localStorage` |

**Infrastructure**

- Python 3.12+ (validated with Python 3.13.7)
- Node.js 18+ for Vite builds (validated with Node 24.14.1; frontend TypeScript unit tests require Node 22.6+ for `--experimental-strip-types`)
- Optional: QuickCommerceAPI key with provider credits for live retailer search
- Deployment target: Vercel (frontend) and Render (backend)

---

## Repository Folder Structure

```
QuickCart-Ai/
├── README.md
├── .env.example                  # Combined environment template (placeholders)
├── .gitignore
├── LICENSE
├── render.yaml                   # Render Blueprint for backend
├── main.py                       # Root-level Input Intelligence FastAPI demo module
├── parser.py                     # Root-level grocery / recipe parser
├── schemas.py                    # Root-level Pydantic models
├── requirements.txt              # Root-level Python dependencies (demo module)
├── package.json                  # Root package (Playwright smoke test)
├── package-lock.json
├── app/                          # Root-level Input Intelligence package
│   ├── grocery_understanding/
│   ├── integration/
│   ├── optimization/
│   └── schemas/
├── backend/                      # Primary FastAPI backend service
│   ├── .env.example              # Backend env template (placeholders)
│   ├── app/
│   │   ├── main.py               # FastAPI app + all /api/v1 routes
│   │   ├── api/v1/instamart/     # Instamart OAuth endpoint package
│   │   ├── basket_optimization/  # Basket plan engine + schemas
│   │   ├── event_planner/        # Event planner engine + schemas
│   │   ├── grocery_understanding/# Quantity normalization
│   │   ├── integrations/
│   │   │   ├── quickcommerce.py  # QuickCommerceAPI client
│   │   │   └── instamart/
│   │   ├── personal_shopping/    # Ask QuickCart API + intent/recommendations
│   │   ├── product_intelligence/ # Sample catalogue + semantic search
│   │   ├── recipe_intelligence/  # Recipe database, parser, scaler, service
│   │   └── travel_planner/       # Trip planner engine + schemas
│   ├── requirements.txt
│   ├── pytest.ini
│   └── tests/                    # Backend test suite
├── frontend/                     # React + Vite + TypeScript SPA
│   ├── .env.example              # Frontend env template (placeholders)
│   ├── vercel.json               # Vercel build settings + SPA rewrites
│   ├── package.json
│   ├── vite.config.ts            # Dev server + /api/v1 proxy to :8000
│   ├── tsconfig.json
│   ├── index.html
│   ├── public/
│   ├── scripts/test-pages.cjs    # Playwright smoke script
│   ├── src/
│   │   ├── App.tsx               # Routing and shell navigation
│   │   ├── main.tsx
│   │   ├── assets/
│   │   ├── components/           # Basket, ProductGridPreview, UI
│   │   ├── data/
│   │   ├── lib/                  # API clients, types, basket/recipe/event logic
│   │   ├── pages/                # Home, Recipes, TripPlanner, EventPlanner,
│   │   │   │                     # AskQuickCart, BasketPlan, ShoppingList,
│   │   │   │                     # BudgetOptimizer, ListRecognition, About, …
│   │   └── store/                # basketStore, authStore, addressStore
│   ├── *.test.ts                 # Frontend TypeScript unit tests
│   └── dist/                     # Production build output (git-ignored)
├── tests/
└── node_modules/                 # git-ignored
```

Note: `.venv/`, `__pycache__/`, `.pytest_cache/`, `node_modules/`, `dist/`, `.env` and `.env.local` are git-ignored and should not be committed.

---

## Prerequisites

Before installing, ensure you have:

- **Python 3.12 or newer** (validated with Python 3.13.7) and `pip`
- **Node.js 18 or newer** and `npm` (validated with Node 24.14.1)
- A terminal such as **Windows PowerShell**

The backend Python dependencies live in `backend/requirements.txt` and are pinned to the validated stack.

---

## Installation and Local Setup

Run these commands in **Windows PowerShell** from the repository root:

```powershell
# 1. Create and activate a Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install backend Python dependencies
pip install -r backend\requirements.txt

# 3. Install frontend dependencies
cd frontend
npm install
cd ..

# 4. Optional: install root Playwright dependency for UI smoke tests
npm install
npx playwright install chromium
```

If PowerShell blocks script execution, run this once in an elevated PowerShell session, then retry activation:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Environment Variables

QuickCart AI works fully without any environment variables using the built-in sample catalogue. Environment values are optional unless you enable live retailer search or deploy the SPA separately from the backend.

| Variable | Where | Required | Purpose |
|---|---|---|---|
| `QUICKCOMMERCE_API_KEY` | Backend env / `backend/.env` | Optional | QuickCommerceAPI key for live retailer search (Blinkit, Zepto, Swiggy Instamart). Backend-only secret — never put it in a `VITE_*` variable or commit it. |
| `CORS_ORIGINS` | Backend env / `backend/.env` | Optional | Comma-separated list of allowed browser origins (e.g. `https://quickcart-ai.vercel.app`). Unset/empty defaults to `*` with credentials disabled for local development. Set this to your Vercel origin(s) in production. |
| `VITE_API_BASE_URL` | `frontend/.env.local` or Vercel env | Optional locally, required on Vercel | Backend base URL without `/api/v1` (trailing slash stripped), e.g. `https://quickcart-ai-backend.onrender.com`. Empty means same-origin requests: `npm run dev` proxies `/api/v1` to `http://127.0.0.1:8000`. Public build-time value; never put secrets here. |

The backend reads a minimal `.env` parser (no `python-dotenv` dependency) from these locations, in order, and process environment variables always take precedence:

1. `backend/.env`
2. `<cwd>/backend/.env`
3. `<cwd>/.env`

Templates with safe placeholders:

- `.env.example` — combined reference
- `backend/.env.example` — backend variables only
- `frontend/.env.example` — frontend build-time variable only

Copy a template to `.env` / `.env.local` as appropriate and fill in your own values. `.env` files are git-ignored and must never be committed. Replace placeholder API keys with your own; placeholders are ignored by the backend.

**Live search configuration notes**

- If `QUICKCOMMERCE_API_KEY` is set to a valid key with available credits, live search endpoints query the provider. The default search location is Bengaluru (`lat=12.9116`, `lon=77.6389`).
- If not set (or placeholder), live search returns a clear "missing/not configured" error and empty products; it never fabricates sample products as live. Sample-catalogue endpoints and all planning features continue to work normally.
- Successful live search responses are cached in memory for 10 minutes per process to reduce credit usage; restarts clear the cache.

---

## Running Frontend and Backend

Run the backend and frontend in separate terminals.

### Backend (FastAPI)

The application module lives in `backend/app`, so start Uvicorn from the `backend/` directory with the virtual environment activated:

```powershell
cd backend
..\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload
```

(Or run directly without activation: `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.)

The API starts locally at:

- API root: `http://127.0.0.1:8000/`
- Health check: `http://127.0.0.1:8000/health`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

> Starting Uvicorn from the repository root with a different `main.py` (the Input-Intelligence demo app) serves an app without the `/api/v1` routes. Always use `app.main:app` from `backend/` (or set `PYTHONPATH=backend`).

### Frontend (React + Vite)

From the `frontend/` directory:

```powershell
cd frontend
npm run dev
```

- Dev server: `http://localhost:5173` (default Vite port)
- The dev server proxies `/api/v1` to `http://127.0.0.1:8000` via `vite.config.ts`.
- Production build: `npm run build` (runs `tsc --noEmit && vite build`)
- Preview production build: `npm run preview`

To point a local frontend at a different backend, create `frontend/.env.local` with `VITE_API_BASE_URL=http://127.0.0.1:8000` (or your deployed backend URL) and restart the dev server / rebuild.

---

## API Documentation

Once the backend is running, interactive documentation is available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

### Key endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /health` | GET | Health check (`{"status": "ok"}`) |
| `GET /api/v1/health` | GET | API v1 health check |
| `POST /api/v1/normalize` | POST | Normalize grocery quantities with pantry deduction and pack optimization |
| `POST /api/v1/recipes/plan` | POST | Plan a recipe with ingredient scaling |
| `GET /api/v1/recipes/` | GET | List available recipes |
| `POST /api/v1/basket/plan` | POST | Build an optimized shopping basket from recipes |
| `POST /api/v1/trip-plan` | POST | Generate a travel grocery basket and day-by-day meal plan |
| `POST /api/v1/event-plan` | POST | Generate an event shopping list with budget handling (optional live comparison) |
| `GET /api/v1/products/` | GET | Get the sample product catalogue |
| `POST /api/v1/products/semantic-search` | POST | Semantically rank sample-catalogue products |
| `GET /api/v1/products/{product_id}` | GET | Get a single product by ID |
| `POST /api/v1/products/search` | POST | Unified product search with explicit `mode`: `sample` (local catalogue) or `live` (QuickCommerceAPI) |
| `POST /api/v1/search-products` | POST | Legacy live search via QuickCommerceAPI; explicit error/empty result when unavailable (never fabricates samples) |
| `GET /api/v1/api-health` | GET | Reports whether an API key is configured (does not perform a provider connectivity/credit check) |
| `POST /api/v1/ask-quickcart` | POST | Ask QuickCart personal shopping assistant |
| `POST /api/v1/ask-quickcart/add-to-basket` | POST | Acknowledge adding a recommended product to the basket |
| `GET /api/v1/instamart/authorize` | GET | Instamart OAuth authorize URL (demo stub) |
| `GET /api/v1/instamart/addresses` | GET | Instamart user addresses (demo stub) |
| `POST /api/v1/instamart/search` | POST | Instamart product search (demo stub) |

Prices returned by the sample catalogue are illustrative estimates, not live retailer prices; no real order is placed. CORS responses allow the origins configured in `CORS_ORIGINS` (default `*`, credentials disabled when wildcard).

---

## Testing Instructions

### Backend tests

The backend test suite lives in `backend/tests/` (plus module-level tests configured in `backend/pytest.ini`). Run it from the `backend/` directory with the virtual environment activated:

```powershell
cd backend
..\.venv\Scripts\Activate.ps1
python -m pytest
```

The full suite takes a couple of minutes on a first run because semantic-search tests load sentence-transformer model weights.

> Credit-safety tip: one endpoint test calls `POST /api/v1/search-products`. If `backend/.env` contains a real `QUICKCOMMERCE_API_KEY`, that test can make real provider requests. To validate without consuming paid credits, override the variable for the test process with a non-secret placeholder such as `$env:QUICKCOMMERCE_API_KEY = "invalid-test-key"` before running pytest (environment variables take precedence over `.env`), then remove it afterward. Never print or commit real keys.

### Frontend checks

From the `frontend/` directory:

```powershell
cd frontend
npx tsc --noEmit
node --experimental-strip-types --test basketLogic.test.ts basketPlanRequest.test.ts eventPlanner.test.ts recipesApi.test.ts
npm run build
```

- `tsc --noEmit` type-checks the project without emitting files.
- The Node test command runs the frontend unit tests (34 tests; requires Node 22.6+ for TypeScript type stripping).
- `npm run build` runs `tsc --noEmit && vite build` and produces `dist/`. When deploying, `VITE_API_BASE_URL` is baked into the bundle at build time.

### Optional Playwright UI smoke test

With the backend and frontend dev servers running (use a non-secret key override on the backend if you want to avoid live-credit requests during the smoke test), run from the repository root:

```powershell
node frontend\scripts\test-pages.cjs
```

The script visits the main pages, submits Trip Planner, Event Planner and Shopping List forms, and reports console/page errors. Install Chromium once with `npx playwright install chromium` if needed.

---

## Production Deployment (Vercel + Render)

QuickCart AI deploys as a Vercel static frontend (`frontend/`) talking to a Render Python web service (`backend/`).

### 1. Backend on Render

Use the included `render.yaml` Blueprint (Render Dashboard → New → Blueprint) or configure a Web Service manually with:

| Setting | Value |
|---|---|
| Repository | `prajwalyr849-sudo/quickcart-ai` |
| Branch | `main` |
| Root Directory | `backend` |
| Runtime | Python (`PYTHON_VERSION=3.13.7`, or another Python ≥ 3.12) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |
| Environment variables | `QUICKCOMMERCE_API_KEY` (optional, secret), `CORS_ORIGINS` (your Vercel origin(s)) |

Verify after deploy:

- `GET https://<render-service>.onrender.com/health` returns `{"status":"ok"}`.
- `GET https://<render-service>.onrender.com/api/v1/recipes/` returns the recipe catalogue.

**Render free-plan and build caveats (do not assume otherwise):**

- Free services spin down after inactivity; the next request incurs a cold start. Semantic search may also download/load the `sentence-transformers/all-MiniLM-L6-v2` model (~90 MB) on first use, so first-request latency can be significant.
- Free instances have ephemeral filesystems and no guaranteed persistent storage; do not rely on disk writes, downloaded model caches, or in-memory live-search caches persisting across restarts/deploys.
- The backend itself is stateless: there is no database schema or server-side session store. Basket contents persist only in the user's browser (`localStorage`).
- `backend/requirements.txt` includes `sentence-transformers`, `torch` and `faiss-cpu`, which are large dependencies. Builds and image sizes are substantially heavier than a plain FastAPI app and may approach free-tier build limits or take several minutes. Do not remove these dependencies if semantic search is required; plan for a paid instance/larger build resources if the free tier cannot complete the install.
- If model loading or `faiss` import fails at runtime, semantic search falls back to TF-IDF/lexical ranking instead of failing requests.

### 2. Frontend on Vercel

Import the repository into Vercel with:

| Setting | Value |
|---|---|
| Repository | `prajwalyr849-sudo/quickcart-ai` |
| Branch | `main` |
| Root Directory | `frontend` |
| Framework Preset | Vite |
| Install Command | `npm install` |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Environment variable | `VITE_API_BASE_URL=https://<render-service>.onrender.com` (no `/api/v1`, no trailing slash needed) |

`frontend/vercel.json` records the Vite build settings and rewrites all SPA routes to `/index.html` so deep links (e.g. `/trip-planner`, `/event-planner`) work on refresh. Vercel environment variables are applied at build time — after changing `VITE_API_BASE_URL` or adding the Render URL, **redeploy** the frontend. `VITE_*` values are embedded in the client bundle and are public; never put `QUICKCOMMERCE_API_KEY` or any secret in them.

### 3. CORS, security and live-data notes

- Set the backend `CORS_ORIGINS` to the deployed frontend origin(s), e.g. `https://quickcart-ai.vercel.app` (comma-separate extra origins such as preview/staging domains). Leaving it unset defaults to `*` with credentials disabled, which is convenient for local development but should be restricted in production.
- Never commit `.env`, API keys or secrets. `.gitignore` excludes `.env` files while keeping `.env.example` templates tracked.
- `GET /api/v1/api-health` only reports whether a key is configured; it does not test provider connectivity or credit balance. Live provider behaviour (success, 401, 429, timeout, empty results) depends on the configured account and should be verified explicitly after deployment.
- **Live vs sample data:** sample-catalogue search, recipes, basket optimization, trips, non-live events, Ask QuickCart and shopping-list matching use illustrative sample data. Only explicit live modes (`/api/v1/search-products`, `/api/v1/products/search` with `mode: "live"`, Event Planner with `use_live: true`) call QuickCommerceAPI, and those responses are labelled `source: "live"`. Live failures never fabricate products.
- **Dependency advisories:** `frontend` `npm audit` currently reports advisories in Vite 5 / esbuild and react-router-dom 6 whose fixes require semver-major upgrades (Vite 8 / react-router-dom 7). They were left unchanged to avoid breaking changes in this sync; track a planned major-upgrade window. Root `npm audit` is clean.

---

## Future Roadmap

The following items are **planned** and are not yet implemented. None should be interpreted as currently available.

- More intelligent product recommendations.
- Improved semantic search and matching.
- Live retailer product availability and pricing.
- Product comparisons and alternatives.
- Personalized shopping experiences.
- Advanced budget-aware basket optimization.
- Voice-based shopping.
- Image-based product and grocery recognition.
- Advanced meal and shopping planning.
- Expanded retailer integrations and checkout assistance where supported.

---

## Current Limitations

- Prices are illustrative catalogue estimates, not live retailer prices; no real order is placed or checkout processed.
- Live retailer search requires a configured `QUICKCOMMERCE_API_KEY` with provider credits; otherwise live endpoints return explicit errors/empty results and the app uses sample-catalogue features.
- The product catalogue is a static sample set, not a comprehensive retailer inventory.
- Travel and event plans use estimated quantities and prices; users should verify against actual needs and local prices.
- Instamart OAuth endpoints are demo stubs requiring live OAuth credentials.
- Backend persistence is not implemented: the FastAPI app is stateless and basket state lives in browser local storage. Report/order history is not stored server-side.
- The production SPA requires `VITE_API_BASE_URL` to be set at build time (Vercel) so it can reach the separately hosted Render backend; empty base uses same-origin requests, which only works with the Vite dev proxy locally.
- Semantic search quality depends on model availability; without the model/FAISS, ranking falls back to TF-IDF/lexical scoring.

---

## Team and Contributions

QuickCart AI is a collaborative shopping-platform project. Contributions are welcome. Please open an issue or pull request to discuss proposed changes before implementing significant features.

When contributing:

- Follow the existing code style and conventions in each module.
- Add or update tests for new functionality.
- Keep `.env` and secrets out of version control.
- Do not claim planned roadmap features as implemented in documentation or code comments.

---

## License Status

This repository is distributed under the **MIT License**. See `LICENSE` for the full license text.
