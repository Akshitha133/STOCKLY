# STOCKLY — One Platform. Every Branch.

A smart multi-tenant, multi-branch retail operations, POS billing, inventory control, purchasing, stock transfer, and demand-forecasting platform built with React, TypeScript, FastAPI, SQLAlchemy, Alembic, and PostgreSQL.

---

## Core Capabilities

- **Multi-Business Tenant Isolation:** Every business workspace maintains isolated branches, product catalogs, suppliers, purchase orders, stock transfers, POS bills, custom festivals, and settings.
- **Role-Based Access Control (RBAC):** Server-enforced permissions across five roles with financial redaction for store-level staff.
- **POS Billing & Checkout Safety:** Barcode/SKU lookup, per-SKU GST calculation, bill-level/item-level discounts, authoritative server-side catalog pricing, unknown-SKU rejection, bill cancellation with stock restoration, and PostgreSQL-backed idempotency protection (`Idempotency-Key`).
- **Inventory & Ledger Auditing:** Row-locked (`SELECT ... FOR UPDATE`) stock updates across opening stock, sales, cancellations/returns, adjustments, purchase receipts, and transfers, preventing negative inventory balances.
- **Suppliers, Purchase Orders & Partial Receiving:** Draft → Pending Approval → Approved → Partially Received / Received lifecycle with supplier SKU mappings and duplicate-receipt prevention.
- **Inter-Branch Stock Transfers:** Draft → Submitted → Approved / Rejected → Dispatched (`TRANSFER_OUT`) → Partially Received / Received (`TRANSFER_IN`) / Cancelled state machine within the same business workspace.
- **Demand Forecasting & Festival Alerts:** Chronological rolling-origin validation (`WAPE`, `MAE`, signed bias), feature ablation gating, Indian festival uplift calendar, and per-branch POS freshness safeguards (`Paused (Stale POS)` when trading data lags by more than 2 days).
- **Workspace Onboarding & Verification:** New business registration with proof document uploads and a dedicated reviewer verification queue.

---

## User Roles & Access Restrictions

| Role | Scope | Key Permissions & Restrictions |
| --- | --- | --- |
| **Owner (`owner_admin`)** | All branches in their business | Full operational access, company profit/margin/cost analytics, PO & transfer approvals, PO receiving, employee management, settings, and workspace verification. |
| **Branch Manager (`branch_manager`)** | Assigned branch only | Branch overview, sales revenue/orders, branch rankings (without competitor financials), local inventory, PO draft/submission, local transfers, and bill cancellation. Cost price, gross profit, margin %, and company-wide figures are redacted. |
| **Cashier (`cashier`)** | Assigned branch POS only | Redirected directly to `/pos`; barcode lookup, bill creation, and branch POS bill history without cost/profit fields or dashboard/admin access. |
| **Inventory Manager (`inventory_manager`)** | Catalog & warehouse scope | Product catalog, inventory adjustments/thresholds, consolidated stock, suppliers, POs/receiving, transfers, and forecasting without POS sales analytics or admin settings. |
| **Verification Reviewer (`reviewer`)** | Global review queue | Workspace/branch verification review and proof document inspection without operational retail access. |

---

## Technology Stack

- **Frontend:** React 19, TypeScript, Vite 6, Tailwind CSS 4, Recharts, Lucide React
- **Backend:** Python 3.13+, FastAPI, Uvicorn, SQLAlchemy 2, Alembic, Pydantic v2, Argon2 (`argon2-cffi`), PyJWT
- **Database:** PostgreSQL (`psycopg` v3)
- **Testing:** `pytest`, `httpx` / FastAPI `TestClient`, TypeScript compiler (`tsc`)

---

## Project Structure

```text
.
├── .gitignore
├── README.md
├── index.html
├── package.json
├── tsconfig.json / tsconfig.app.json / tsconfig.node.json
├── vite.config.ts
├── public/images/
├── src/
│   ├── App.tsx
│   ├── components/
│   │   ├── auth/          # Login & workspace registration UI
│   │   ├── common/        # Shared banners, protected images & controls
│   │   ├── dashboard/     # Overview KPIs, charts, insights & action tables
│   │   ├── layout/        # Sidebar & top navigation
│   │   └── views/         # POS, Inventory, Suppliers, POs, Transfers, Forecasting, Admin
│   ├── context/           # AuthContext & role-based URL routing
│   ├── data/              # Legacy reference data (unused at runtime)
│   ├── services/          # Typed API client (/api/*)
│   ├── types/             # TypeScript domain interfaces
│   └── utils/             # Formatters, live overview selectors, upload helpers
├── tests/                 # Frontend unit tests
└── backend/
    ├── .env.example
    ├── alembic.ini
    ├── alembic/           # Database schema migrations
    ├── app/
    │   ├── main.py        # FastAPI app & CORS configuration
    │   ├── api/           # Auth dependencies & modular route handlers
    │   ├── core/          # Settings, Argon2/JWT security, RBAC matrix
    │   ├── db/            # SQLAlchemy engine, Base & session management
    │   ├── models/        # ORM entities & database constraints
    │   ├── schemas/       # Request/response Pydantic models
    │   └── services/      # Analytics, forecasting, inventory, purchasing, transfers, verification
    ├── requirements.txt
    ├── seed_dev.py        # Idempotent development seed script
    └── tests/             # Pytest suite with protected-DB guard & isolated disposable DBs
```

---

## Prerequisites

- **Node.js** 20+ and **npm**
- **Python** 3.11+ (tested on Python 3.13)
- **PostgreSQL** 15+ running locally or reachable via network

---

## Local Setup Instructions

### 1. Create PostgreSQL Database

```bash
createdb vantage_retail
```

### 2. Configure Backend Environment

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your PostgreSQL credentials plus a strong random `JWT_SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Apply Alembic Migrations

```bash
cd backend
.venv/bin/alembic upgrade head
```

### 4. Seed Development Data (Optional)

The development seed script refuses to run when `APP_ENV=production`. Supply development passwords explicitly via environment variables (or omit them to have `seed_dev.py` generate random passwords and print them once):

```bash
cd backend
DEV_ADMIN_PASSWORD="YourDevAdminPassword!" DEV_STAFF_PASSWORD="YourDevStaffPassword!" .venv/bin/python seed_dev.py
```

### 5. Install Frontend Dependencies

From the repository root:

```bash
npm install
```

---

## Environment Variable Reference (`backend/.env`)

| Variable | Description | Example / Default |
| --- | --- | --- |
| `APP_ENV` | Runtime environment (`development` or `production`) | `development` |
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection string | `postgresql+psycopg://postgres:postgres@localhost:5432/vantage_retail` |
| `JWT_SECRET_KEY` | Signing secret for JWT access tokens (required, no default) | Random 64-char hex string |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token & cookie session lifetime in minutes | `480` |
| `COOKIE_SECURE` | Set `true` in production HTTPS deployments | `false` |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins | `http://localhost:5173,http://127.0.0.1:5173` |

Optional frontend environment variable (at build time when frontend and API are on different origins):

- `VITE_API_BASE_URL` — API origin prefix (defaults to `""` to use the Vite dev proxy `/api` → `http://127.0.0.1:8001` or same-origin reverse proxy in production).

---

## Running Development Servers

Start the backend API (`http://127.0.0.1:8001`):

```bash
cd backend
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Start the frontend dev server (`http://127.0.0.1:5173`) from the project root:

```bash
npm run dev -- --host 127.0.0.1 --port 5173
```

---

## Automated Testing

### Backend Test Suite (`pytest`)
All backend tests use isolated SQLite in-memory databases or disposable PostgreSQL databases created and dropped automatically during the test run. [backend/tests/conftest.py](backend/tests/conftest.py) enforces a `PROTECTED_DATABASES` connection guard preventing tests from connecting to `vantage_retail` or recovery databases.

```bash
cd backend
.venv/bin/pytest -v
```

### Frontend TypeScript Check & Production Build

```bash
npx tsc --noEmit
npm run build
```

---

## Production Deployment Considerations

1. **Secrets & Environment:** Set `APP_ENV=production`, a unique high-entropy `JWT_SECRET_KEY`, and production PostgreSQL credentials via environment secrets rather than committed files.
2. **HTTPS & Cookies:** Serve behind TLS and set `COOKIE_SECURE=true` so HTTP-only authentication cookies are only transmitted over HTTPS.
3. **CORS & API Routing:** Restrict `CORS_ORIGINS` to your deployed frontend origin(s). Either route `/api/*` through a reverse proxy to FastAPI or build the frontend with `VITE_API_BASE_URL` pointing to your backend origin.
4. **Database Migrations & Backups:** Run `alembic upgrade head` during deployment releases and schedule regular `pg_dump -Fc` backups in persistent off-host storage. Never run `seed_dev.py` in production.
5. **Uploaded Verification Proofs:** Persist `backend/uploads/` (or mount durable object/volume storage) outside container ephemeral layers.
