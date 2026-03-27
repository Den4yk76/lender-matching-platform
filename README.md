# Lender Matching Platform

A loan underwriting and lender matching system that evaluates business loan applications against multiple equipment finance lenders' credit policies.

## Architecture Overview

```
┌─────────────┐     ┌──────────────────┐     ┌────────────┐
│   React UI  │────>│  FastAPI Backend  │────>│ PostgreSQL │
│  (Vite/TS)  │<────│  (Python 3.12)   │<────│  / SQLite  │
└─────────────┘     └──────────────────┘     └────────────┘
                           │
                    ┌──────┴──────┐
                    │   Matching  │
                    │   Engine    │
                    │  (14 rule   │
                    │  evaluators)│
                    └─────────────┘
```

### Key Components

- **Backend**: Python + FastAPI with async SQLAlchemy ORM
- **Frontend**: React 18 + TypeScript + Tailwind CSS + TanStack Query
- **Database**: SQLite for local dev, PostgreSQL for production (Docker)
- **Matching Engine**: Strategy-pattern rule evaluators with parallel lender evaluation

### Data Model

**Lender > Program > Tier** hierarchy:
- `lenders` — name, global restrictions (excluded states/industries/equipment)
- `lender_programs` — program type, eligibility gates, priority
- `lender_tiers` — ranked tiers with criteria (FICO, PayNet, TIB, loan range, etc.)
- `applications` — borrower/guarantor/credit/loan/equipment data (~45 fields)
- `match_runs` — execution tracking for underwriting workflow
- `match_results` — per-lender eligibility, fit score, best program/tier
- `match_result_details` — per-rule pass/fail with expected vs actual values

### Matching Engine

14 rule evaluators registered in a strategy pattern:
- FICO, PayNet, Time-in-Business, Loan Amount Range
- Geographic Restrictions, Industry Restrictions, Equipment Eligibility
- Bankruptcy History, Credit History (tax liens, judgements, etc.)
- Citizenship, Homeownership, Comparable Credit, Revolving Credit
- Special: Medical License, Industry Experience, Down Payment, Revenue, Fleet Size

Workflow: Global restrictions → Program eligibility gates → Tier evaluation (best-first) → Fit score calculation (0-100 weighted composite)

### 5 Pre-loaded Lenders

| Lender | Programs | Key Differentiators |
|--------|----------|-------------------|
| Stearns Bank | 3 (Standard, No-PayNet, Corp-Only) | Tier-based FICO/PayNet/TIB matrix |
| Apex Commercial | 6 (A/B/C rates, Medical, A+, Corp) | Geographic restrictions, medical specialty |
| Advantage+ | 1 (Standard + Startup tier) | Non-trucking only, max $75K, strict credit history |
| Citizens Bank | 4 (Tier 1/2/3 + Startup) | Equipment-specific terms, homeownership required |
| Falcon Equipment Finance | 2 (Standard A-E, Trucking) | Widest credit range (A-E), trucking specialization |

## Local Development Setup

### Prerequisites
- Python 3.11+ (3.12 recommended)
- Node.js 18+
- npm 9+

### Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate    # macOS/Linux
pip install -e ".[dev]"      # Or: pip install fastapi uvicorn sqlalchemy aiosqlite pydantic pydantic-settings
uvicorn app.main:app --reload --port 8000
```

The backend auto-creates tables and seeds 5 lenders on first startup.

### Frontend Setup

```bash
cd frontend
npm install
npm run dev    # Runs on http://localhost:5173
```

Vite proxies `/api/*` requests to `http://localhost:8000`.

### Run Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```

### Docker Compose (PostgreSQL)

```bash
docker-compose up --build
```

Access: Frontend at `http://localhost:5173`, API at `http://localhost:8000`

## API Documentation

### Applications

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/applications` | List all applications (optional `?status=` filter) |
| POST | `/api/applications` | Create new application |
| GET | `/api/applications/:id` | Get application detail |
| PUT | `/api/applications/:id` | Update application |
| DELETE | `/api/applications/:id` | Delete application |
| POST | `/api/applications/:id/match` | Trigger matching run |
| GET | `/api/applications/:id/matches` | Get match runs with results |

### Lenders

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/lenders` | List all lenders with programs/tiers |
| GET | `/api/lenders/:id` | Get lender detail |
| POST | `/api/lenders` | Create lender (with programs/tiers) |
| PUT | `/api/lenders/:id` | Update lender |
| DELETE | `/api/lenders/:id` | Delete lender |
| POST | `/api/lenders/:id/programs` | Add program to lender |
| PUT | `/api/lenders/programs/:id` | Update program |
| POST | `/api/lenders/programs/:id/tiers` | Add tier to program |
| PUT | `/api/lenders/tiers/:id` | Update tier criteria |
| DELETE | `/api/lenders/tiers/:id` | Delete tier |

### Match Results

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/matches/runs/:id` | Get specific match run |
| GET | `/api/matches/results/:id` | Get match result with rule details |

### Interactive API Docs

FastAPI auto-generates docs at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`.
