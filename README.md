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
9. [Installation and Local Setup (Windows)](#installation-and-local-setup-windows)
10. [Environment Variables](#environment-variables)
11. [Running Frontend and Backend](#running-frontend-and-backend)
12. [API Documentation](#api-documentation)
13. [Testing Instructions](#testing-instructions)
14. [Deployment Architecture and Requirements](#deployment-architecture-and-requirements)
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

The platform works end-to-end using a built-in sample catalogue with no external account required, and can optionally query live retailer availability when a QuickCommerceAPI key is configured.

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
| Intelligent Product Discovery | Implemented | Searches the sample product catalogue by keyword or semantics and returns ranked, category-organized results. |
| Semantic Product Matching | Implemented | Ranks products using sentence embeddings (sentence-transformers) and a FAISS vector index, with category constraints to avoid cross-category mismatches. |
| Smart Basket Optimization | Implemented | Consolidates ingredients from one or more recipes into priced line items, flags unmatched ingredients for review, and estimates a total. |
| Trip Planner | Implemented | Generates a day-by-day travel meal plan, quantity calculations (including drinking water), a category-organized priced basket and budget handling from destination, duration and travellers. |
| Event Planner | Implemented | Generates an event shopping list with calculated requirements, a priced basket, retailer comparison (when live data is available) and budget handling. |

Experimental behaviours: live retailer search (QuickCommerceAPI) works only when `QUICKCOMMERCE_API_KEY` is configured; otherwise it degrades gracefully to the sample catalogue.

---

## How QuickCart AI Works

1. **User input** — A shopper types a natural-language request into the React frontend (Home search bar, AI Assistant, Trip Planner, Event Planner or Recipes page).
2. **Request reaches the backend** — The frontend proxies `/api/v1` calls to the FastAPI backend running on `http://127.0.0.1:8000`.
3. **Situation understanding** — For shopping/trip/event requests, the backend parses the intent (category, duration, people, budget, problems) using `personal_shopping/situation_understanding.py`.
4. **Product matching** — The backend ranks products from the sample catalogue using semantic search (`sentence-transformers` + `faiss-cpu`) in `product_intelligence/semantic_search.py`, applying category constraints so a vegetable never matches a cleaning product.
5. **Plan/basket assembly** — The relevant engine (travel planner, event planner, basket optimization or recipe intelligence) builds quantities, prices and a day-by-day or category-organized plan.
6. **Response** — The backend returns structured JSON (basket, meal plan, trip plan, event list, or product results) which the frontend renders.
7. **Live lookup (optional)** — If `QUICKCOMMERCE_API_KEY` is set, product search can query live providers (Blinkit, Zepto, Instamart) via QuickCommerceAPI; otherwise it falls back to the sample catalogue.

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
    Frontend -->|HTTP /api/v1 (proxy)| Backend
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

**Backend (Python)**

| Layer | Technology | Purpose |
|---|---|---|
| API framework | FastAPI | REST API, automatic OpenAPI/Swagger docs |
| Data validation | Pydantic | Request/response schemas |
| ASGI server | Uvicorn | Runs the FastAPI application |
| Vector search | sentence-transformers + faiss-cpu | Semantic product embeddings and ranking |
| Numerics | numpy | Embedding/vector math |
| Database ORM | SQLAlchemy | Data access layer |
| Testing | pytest + httpx | Unit and integration tests |
| MCP | mcp | Model Context Protocol support |

**Frontend (TypeScript / React)**

| Layer | Technology | Purpose |
|---|---|---|
| UI framework | React 18 | Component-based interface |
| Build tool | Vite | Dev server and production bundling |
| Language | TypeScript | Static typing |
| Styling | CSS + React Bootstrap | Components and layout |
| Icons | lucide-react | Iconography |
| Routing | react-router-dom | Client-side navigation |
| State | zustand | Basket, auth and address stores |

**Infrastructure**

- Python 3.10+ (tested with 3.12)
- Node.js 18+ and npm
- Optional: QuickCommerceAPI key for live retailer search

---

## Repository Folder Structure

```
QuickCart-Ai/
├── README.md
├── .env.example                  # Environment configuration template (safe placeholders)
├── .gitignore
├── LICENSE
├── main.py                       # Root-level Input Intelligence FastAPI demo module
├── parser.py                     # Root-level grocery / recipe parser
├── schemas.py                    # Root-level Pydantic models
├── requirements.txt              # Root-level Python dependencies
├── package.json                  # Root package (playwright)
├── package-lock.json
├── app/                          # Root-level Input Intelligence package
│   ├── grocery_understanding/
│   ├── integration/
│   ├── optimization/
│   └── schemas/
├── backend/                      # Primary FastAPI backend service
│   ├── app/
│   │   ├── main.py               # FastAPI app + all /api/v1 routes
│   │   ├── api/v1/instamart/     # Instamart OAuth endpoints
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
│   ├── package.json
│   ├── vite.config.ts            # Dev server + /api/v1 proxy to :8000
│   ├── tsconfig.json
│   ├── index.html
│   ├── public/
│   ├── src/
│   │   ├── App.tsx               # Routing and shell navigation
│   │   ├── main.tsx
│   │   ├── assets/
│   │   ├── components/           # Basket, ProductGridPreview, UI
│   │   ├── data/
│   │   ├── lib/
│   │   ├── pages/                # Home, Recipes, TripPlanner, EventPlanner,
│   │   │   │                     # AskQuickCart, BasketPlan, ShoppingList,
│   │   │   │                     # BudgetOptimizer, ListRecognition, About, …
│   │   └── store/                # basketStore, authStore, addressStore
│   └── dist/                     # Production build output
├── tests/
└── node_modules/
```

Note: `.venv/`, `__pycache__/`, `.pytest_cache/`, `node_modules/` and `dist/` are git-ignored and should not be committed.

---

## Prerequisites

Before installing, ensure you have:

- **Python 3.10 or newer** (tested with Python 3.12) and `pip`
- **Node.js 18 or newer** and `npm` (for the frontend)
- A terminal such as **Windows PowerShell**

The Python virtual environment is created at the project root (`.venv/`). The backend Python dependencies live in `backend/requirements.txt`.

---

## Installation and Local Setup (Windows)

Run these commands in **Windows PowerShell** from the repository root:

```powershell
# 1. Create and activate the Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install backend Python dependencies
pip install -r backend/requirements.txt

# 3. Install frontend dependencies
cd frontend
npm install
cd ..
```

If PowerShell blocks script execution, run this once in an elevated PowerShell session, then retry activation:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Environment Variables

QuickCart AI works fully without any environment variables, using the built-in sample catalogue. The only optional variable is for live retailer search.

### `.env.example`

Copy `.env.example` to `.env` at the project root (or `backend/.env`) and fill in your own values. The `.env` file is git-ignored and must never be committed. The backend reads `.env` from these locations, in order:

1. `backend/.env`
2. `<cwd>/backend/.env`
3. `<cwd>/.env`

**`QUICKCOMMERCE_API_KEY`** (optional)

API key for live product search across Blinkit, Zepto and Swiggy Instamart via QuickCommerceAPI.

- If set: live product search endpoints query real providers.
- If not set: live search returns a graceful "key missing" message; sample catalogue, semantic search, health, basket optimization, recipes and grocery normalization all continue to work normally.

Get a key from your QuickCommerceAPI provider dashboard. Never share it.

**Frontend (Vite + React)**

The frontend reads no application environment variables. There are no `VITE_*` variables in use, so nothing is required to run `npm run dev`, `npm run build` or `npm run preview`. If you later add a frontend API base URL, prefix it with `VITE_`, e.g.:

```
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### `.env.example` (safe placeholders)

```ini
# ---------------------------------------------------------------------------
# QuickCart AI - Environment configuration template
# ---------------------------------------------------------------------------
# Copy this file to `.env` (project root) or `backend/.env` and fill in your
# own values. The `.env` file is git-ignored (.gitignore) and must NEVER be
# committed. Do not commit real secrets.
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# QuickCommerceAPI (optional)
# ---------------------------------------------------------------------------
# API key for live product search across Blinkit, Zepto and Swiggy Instamart
# via the QuickCommerceAPI platform aggregation service.
#
#   OPTIONAL: The application runs fully without this key.
#   - If set: live product search endpoints query live providers.
#   - If not set: live search returns a graceful "key missing" error; the
#             sample catalogue and all other features work normally.
#
# Replace the placeholder below with your own key. NEVER commit a real key.
# ---------------------------------------------------------------------------
QUICKCOMMERCE_API_KEY=your_quickcommerce_api_key_here

# ---------------------------------------------------------------------------
# Frontend (Vite + React)
# ---------------------------------------------------------------------------
# The frontend reads NO application environment variables. No VITE_* variables
# are in use. To add a frontend API base URL later, prefix with VITE_:
#
#   VITE_API_BASE_URL=http://127.0.0.1:8000
# ---------------------------------------------------------------------------
```

---

## Running Frontend and Backend

### Backend (FastAPI)

From the repository root, with the virtual environment activated:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload
```

The API will start locally:

- API root: `http://127.0.0.1:8000/`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

> The `.env.example` notes the backend can also be run from `backend/` with `python -m uvicorn app.main:app --reload`.

### Frontend (React + Vite)

From the `frontend/` directory:

```powershell
cd frontend
npm run dev
```

The Vite dev server proxies `/api/v1` to `http://127.0.0.1:8000` so frontend API calls reach the backend during development.

- Dev server: `http://localhost:5173` (default Vite port)
- Production build: `npm run build` (runs `tsc --noEmit && vite build`)
- Preview production build: `npm run preview`

Run the backend and frontend in separate terminals.

---

## API Documentation

Once the backend is running, interactive documentation is available at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

### Key endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /health` | GET | Health check |
| `GET /api/v1/health` | GET | API v1 health check |
| `POST /api/v1/normalize` | POST | Normalize grocery quantities with pantry deduction and pack optimization |
| `POST /api/v1/recipes/plan` | POST | Plan a recipe with ingredient scaling |
| `GET /api/v1/recipes/` | GET | List available recipes |
| `POST /api/v1/basket/plan` | POST | Build an optimized shopping basket from recipes |
| `POST /api/v1/trip-plan` | POST | Generate a travel grocery basket and day-by-day meal plan |
| `POST /api/v1/event-plan` | POST | Generate an event shopping list with budget handling |
| `GET /api/v1/products/` | GET | Get the sample product catalogue |
| `POST /api/v1/products/semantic-search` | POST | Semantically rank sample-catalogue products |
| `GET /api/v1/products/{product_id}` | GET | Get a single product by ID |
| `POST /api/v1/products/search` | POST | Search products (mode: sample or live) |
| `POST /api/v1/search-products` | POST | Search products via QuickCommerceAPI or sample catalogue |
| `GET /api/v1/api-health` | GET | QuickCommerceAPI availability check |
| `POST /api/v1/ask-quickcart` | POST | Ask QuickCart personal shopping assistant |
| `POST /api/v1/ask-quickcart/add-to-basket` | POST | Add a recommended product to the basket |
| `GET /api/v1/instamart/authorize` | GET | Instamart OAuth authorize URL (demo) |
| `GET /api/v1/instamart/addresses` | GET | Instamart user addresses (demo) |
| `POST /api/v1/instamart/search` | POST | Instamart product search (demo) |

Prices returned by the sample catalogue are illustrative estimates, not live retailer prices; no real order is placed.

---

## Testing Instructions

### Backend tests

The backend test suite lives in `backend/tests/`. Run it with pytest from the repository root (virtual environment activated):

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest
```

To run from the `backend/` directory:

```powershell
cd backend
python -m pytest
```

Pytest configuration is in `backend/pytest.ini` (test paths: `tests`, `app/product_intelligence/tests`, `app/integrations/instamart`, `app/grocery_understanding`).

### Frontend checks

From the `frontend/` directory:

```powershell
cd frontend
npm run build
```

The build script runs `tsc --noEmit && vite build`, which type-checks the project and produces a production bundle.

---

## Deployment Architecture and Requirements

QuickCart AI is designed as a two-part deployment:

1. **Backend** — A FastAPI service (Python) exposing `/api/v1` REST endpoints. Deployable on any host that runs Python 3.10+ (e.g. a VM, container or PaaS). Requires `backend/requirements.txt` to be installed.
2. **Frontend** — A static React SPA (Vite) that consumes the backend API. Build with `npm run build` and serve the `dist/` output from any static host or behind a reverse proxy.

**Runtime requirements**

- Backend: Python 3.10+, `backend/requirements.txt` dependencies
- Frontend: Node.js 18+, `frontend/package.json` dependencies; built output served statically
- Network: frontend must reach the backend `/api/v1` base URL (configure via proxy in dev or `VITE_API_BASE_URL` in production)
- Optional: `QUICKCOMMERCE_API_KEY` for live retailer search

**Security**

- Never commit `.env`, real API keys or secrets.
- Restrict CORS origins in production (the dev setup allows all origins).
- The Instamart OAuth endpoints are demo stubs and require live credentials from the Swiggy developer portal for production use.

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
- Live retailer search requires a configured `QUICKCOMMERCE_API_KEY`; otherwise it falls back to the sample catalogue.
- The product catalogue is a static sample set, not a comprehensive retailer inventory.
- Travel and event plans use estimated quantities and prices; users should verify against actual needs and local prices.
- Instamart integration endpoints are demo stubs requiring live OAuth credentials.
- The frontend reads no `VITE_*` environment variables; the API base URL is proxied in development only.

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

This repository is distributed under the **ISC License**. See `LICENSE` for the full license text.
