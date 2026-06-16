# Inventory & Order Management System

A production-ready, full-stack **Inventory & Order Management System** built with a FastAPI + PostgreSQL backend and a React + TypeScript frontend. It manages products, customers, and orders with transactional inventory control, and ships with Docker images, database migrations, automated tests, and cloud deployment configuration.

> Built as a hiring-assessment submission to demonstrate clean architecture, type safety, testing discipline, and deployment readiness.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Architecture Diagram](#architecture-diagram)
- [Tech Stack](#tech-stack)
- [Local Setup](#local-setup)
- [Docker Setup](#docker-setup)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Deployment](#deployment)
- [Live URLs & Image](#live-urls--image)
- [Screenshots](#screenshots)
- [Project Structure](#project-structure)

---

## Project Overview

This application lets an operations team manage a product catalog, a customer list, and sales orders. Creating an order atomically validates stock, decrements inventory under a row-level lock, and records the price at purchase; deleting an order restores inventory. The backend follows a layered architecture (**Router → Service → Repository → Model**) with explicit transaction boundaries, and the frontend is a responsive single-page app with optimistic-feeling cache invalidation via TanStack Query.

---

## Features

**Products**
- Create, read, update, delete products
- Unique SKU enforcement, non-negative price and quantity
- Low-stock highlighting on the dashboard and product list

**Customers**
- Create, list, view, and delete customers
- Unique email enforcement
- Deletion blocked when a customer has existing orders (referential integrity)

**Orders**
- Create multi-line orders with server-side stock validation
- Atomic inventory decrement using `SELECT ... FOR UPDATE` to prevent oversell under concurrency
- Price-at-purchase capture, computed order totals
- Order deletion restores inventory

**Platform**
- Consistent JSON error envelope with machine-readable error codes
- Health check endpoint and container health checks
- Auto-applied database migrations on container start
- Interactive API docs (Swagger UI & ReDoc)
- Mobile-responsive UI with loading / error / empty states and toast notifications
- >90% backend test coverage gate

---

## Architecture Diagram

```
                        ┌─────────────────────────────────────────────┐
                        │                  Browser                     │
                        └───────────────────────┬─────────────────────┘
                                                 │ HTTPS
                                                 ▼
              ┌───────────────────────────────────────────────────────────┐
              │   Frontend  (Vercel / Nginx container)                     │
              │   React 18 · TypeScript · Vite · Tailwind · React Router   │
              │   TanStack Query · Axios · React Hook Form + Zod           │
              └───────────────────────────────┬───────────────────────────┘
                                               │  REST / JSON  (VITE_API_URL)
                                               ▼
              ┌───────────────────────────────────────────────────────────┐
              │   Backend  (Render / Docker container)                     │
              │   Gunicorn → Uvicorn workers                               │
              │   ┌───────────────────────────────────────────────────┐   │
              │   │  API Router  (FastAPI, CORS, exception handlers)    │   │
              │   │      ▼                                              │   │
              │   │  Service Layer  (business rules, transactions)      │   │
              │   │      ▼                                              │   │
              │   │  Repository Layer  (data access, SELECT FOR UPDATE) │   │
              │   │      ▼                                              │   │
              │   │  SQLAlchemy ORM Models                              │   │
              │   └───────────────────────────────────────────────────┘   │
              └───────────────────────────────┬───────────────────────────┘
                                               │  psycopg v3
                                               ▼
              ┌───────────────────────────────────────────────────────────┐
              │   PostgreSQL 16   (Render Postgres / postgres container)   │
              │   products · customers · orders · order_items              │
              │   Alembic-managed schema & migrations                      │
              └───────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer        | Technology |
|--------------|------------|
| **Backend**  | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, Gunicorn + Uvicorn workers |
| **Database** | PostgreSQL 16, `psycopg` v3 driver |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, React Router v6, TanStack Query v5, Axios, React Hook Form, Zod |
| **Tooling**  | Docker (multi-stage), Docker Compose, Nginx (frontend runtime), pytest + pytest-cov |
| **Hosting**  | Render (backend + Postgres), Vercel (frontend), Docker Hub (images) |

---

## Local Setup

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (or use the Docker Compose database below)

### 1. Backend

```bash
# from the repository root
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

# point at a running PostgreSQL instance
export DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/inventory_db"

# apply database migrations
alembic upgrade head

# run the API (auto-reload)
uvicorn app.main:app --reload --port 8000
```

The API is now at `http://localhost:8000` and interactive docs at `http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
cp .env.example .env               # sets VITE_API_URL=http://localhost:8000
npm install
npm run dev
```

The app is now at `http://localhost:5173`.

---

## Docker Setup

### Option A — Full stack via Docker Compose (recommended)

Spins up PostgreSQL and the backend (which auto-runs migrations on start):

```bash
cp .env.example .env               # adjust credentials if desired
docker compose up --build
```

- Backend: `http://localhost:8000` · docs at `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

### Option B — Build images individually

```bash
# Backend image (Dockerfile at repo root)
docker build -t inventory-backend:latest .

# Frontend image (frontend/Dockerfile, Nginx runtime)
# VITE_API_URL is baked in at build time
docker build \
  --build-arg VITE_API_URL=http://localhost:8000 \
  -t inventory-frontend:latest \
  ./frontend

# Run the frontend (serves the SPA on port 8080)
docker run -p 8080:80 inventory-frontend:latest
```

The frontend image uses a multi-stage build (Node build stage → Nginx runtime) with static-asset caching and SPA route fallback.

---

## Environment Variables

### Backend (`.env` at repo root — see `.env.example`)

| Variable          | Required | Default        | Description |
|-------------------|----------|----------------|-------------|
| `DATABASE_URL`    | Yes (prod) | —            | PostgreSQL connection string. `postgres://`, `postgresql://`, and `postgresql+psycopg://` are all accepted (auto-normalized to the psycopg v3 driver). |
| `ENVIRONMENT`     | No       | `development`  | `production` enables strict CORS (no wildcard origins). |
| `CORS_ORIGINS`    | Yes (prod) | (dev origins) | Comma-separated allowed origins, e.g. `https://your-app.vercel.app`. |
| `LOG_LEVEL`       | No       | `INFO`         | Logging verbosity. |
| `PORT`            | No       | `8000`         | Port the server binds to (injected by Render in production). |
| `WEB_CONCURRENCY` | No       | `2`            | Number of Gunicorn workers. |

### Docker Compose (`.env` at repo root)

| Variable            | Default         | Description |
|---------------------|-----------------|-------------|
| `POSTGRES_USER`     | `postgres`      | Database user. |
| `POSTGRES_PASSWORD` | `postgres`      | Database password. |
| `POSTGRES_DB`       | `inventory_db`  | Database name. |
| `POSTGRES_PORT`     | `5432`          | Host port for PostgreSQL. |
| `HOST_PORT`         | `8000`          | Host port for the backend. |

### Frontend (`frontend/.env` — see `frontend/.env.example`)

| Variable       | Required | Default                 | Description |
|----------------|----------|-------------------------|-------------|
| `VITE_API_URL` | Yes      | `http://localhost:8000` | Base URL of the backend API. Inlined at **build time** by Vite. |

---

## API Documentation

Base URL: `http://localhost:8000` · Interactive docs: `/docs` (Swagger UI), `/redoc` (ReDoc), OpenAPI schema at `/openapi.json`.

### Health
| Method | Path      | Description       |
|--------|-----------|-------------------|
| GET    | `/health` | Service health check |

### Products
| Method | Path                  | Description | Key status codes |
|--------|-----------------------|-------------|------------------|
| POST   | `/products`           | Create a product | `201`, `400`, `409` (duplicate SKU) |
| GET    | `/products`           | List products (`skip`, `limit`) | `200` |
| GET    | `/products/{id}`      | Get a product | `200`, `404` |
| PUT    | `/products/{id}`      | Update a product | `200`, `400`, `404`, `409` |
| DELETE | `/products/{id}`      | Delete a product | `204`, `404`, `409` (referenced) |

### Customers
| Method | Path                  | Description | Key status codes |
|--------|-----------------------|-------------|------------------|
| POST   | `/customers`          | Create a customer | `201`, `409` (duplicate email) |
| GET    | `/customers`          | List customers (`skip`, `limit`) | `200` |
| GET    | `/customers/{id}`     | Get a customer | `200`, `404` |
| DELETE | `/customers/{id}`     | Delete a customer | `204`, `404`, `409` (has orders) |

### Orders
| Method | Path               | Description | Key status codes |
|--------|--------------------|-------------|------------------|
| POST   | `/orders`          | Create an order (validates & decrements stock) | `201`, `400`, `404`, `422` (insufficient stock) |
| GET    | `/orders`          | List orders (`customer_id`, `skip`, `limit`) | `200` |
| GET    | `/orders/{id}`     | Get an order with line items & customer | `200`, `404` |
| DELETE | `/orders/{id}`     | Delete an order (restores stock) | `204`, `404` |

### Example: create a product

```bash
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Wireless Mouse","sku":"WM-001","price":"24.99","quantity_in_stock":120}'
```

### Error envelope

All handled errors return a consistent JSON shape:

```json
{
  "detail": "Product with SKU 'WM-001' already exists.",
  "code": "DUPLICATE_SKU"
}
```

---

## Testing

The backend test suite uses **pytest** with a coverage gate of **90%**. Integration tests require a PostgreSQL database.

```bash
# install dev dependencies
pip install -r requirements-dev.txt

# provide a test database (defaults to the URL below if unset)
export TEST_DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/inventory_test"

# run all tests with coverage
pytest

# run only unit tests (skip integration)
pytest -m "not integration"
```

Coverage is printed to the terminal (`term-missing`) and the run fails if total coverage drops below 90%. Tests cover service business rules, concurrency/rollback behavior for orders, and the REST API endpoints.

---

## Deployment

The project is configured for **Render** (backend + database), **Vercel** (frontend), and **Docker Hub** (images).

**Recommended order:**

1. **PostgreSQL (Render):** provision a managed Postgres instance and copy its connection URL.
2. **Backend (Render):** deploy using the root `Dockerfile`. The container entrypoint normalizes the database URL, runs `alembic upgrade head`, then starts Gunicorn. Health check path: `/health`.
   - Set: `DATABASE_URL`, `ENVIRONMENT=production`, `CORS_ORIGINS=<your Vercel domain>`.
3. **Frontend (Vercel):** set **Root Directory** to `frontend/`. `frontend/vercel.json` configures the Vite build, output directory, and SPA rewrites.
   - Set: `VITE_API_URL=<your Render backend URL>`.
4. **Close the CORS loop:** ensure `CORS_ORIGINS` on the backend includes the final Vercel domain.

**Docker Hub:**

```bash
docker build -t <your-dockerhub-username>/inventory-backend:latest .
docker push <your-dockerhub-username>/inventory-backend:latest

docker build --build-arg VITE_API_URL=<backend-url> \
  -t <your-dockerhub-username>/inventory-frontend:latest ./frontend
docker push <your-dockerhub-username>/inventory-frontend:latest
```

---

## Live URLs & Image

| Resource          | URL |
|-------------------|-----|
| **Backend URL**   | `https://<your-backend>.onrender.com` _(replace after deploy)_ |
| **Frontend URL**  | `https://<your-frontend>.vercel.app` _(replace after deploy)_ |
| **API Docs**      | `https://<your-backend>.onrender.com/docs` |
| **Docker Hub (backend)**  | `docker pull <your-dockerhub-username>/inventory-backend:latest` |
| **Docker Hub (frontend)** | `docker pull <your-dockerhub-username>/inventory-frontend:latest` |

---

## Screenshots

> Replace the placeholders below with real screenshots before submission.

| Dashboard | Products |
|-----------|----------|
| _![Dashboard](docs/screenshots/dashboard.png)_ | _![Products](docs/screenshots/products.png)_ |

| Create Order | Order Detail |
|--------------|--------------|
| _![Create Order](docs/screenshots/create-order.png)_ | _![Order Detail](docs/screenshots/order-detail.png)_ |

---

## Project Structure

```
.
├── app/                      # FastAPI backend
│   ├── api/                  # Routers, dependencies, exception handlers
│   ├── core/                 # Logging and cross-cutting setup
│   ├── db/                   # Engine/session and declarative base
│   ├── models/               # SQLAlchemy ORM models
│   ├── repositories/         # Data-access layer
│   ├── schemas/              # Pydantic request/response models
│   ├── services/             # Business logic & transactions
│   ├── config.py             # Settings (pydantic-settings)
│   └── main.py               # App factory (CORS, routers)
├── alembic/                  # Database migrations
├── scripts/
│   └── docker-entrypoint.sh  # Migrate then start Gunicorn
├── tests/                    # Unit & integration tests (pytest)
├── frontend/                 # React + Vite + TypeScript SPA
│   ├── src/
│   │   ├── api/              # Axios client & endpoint functions
│   │   ├── app/              # Providers, router, layout, query config
│   │   ├── components/       # Shared UI & common components
│   │   ├── features/         # Dashboard, products, customers, orders
│   │   ├── lib/ · types/     # Utilities & shared types
│   ├── Dockerfile            # Multi-stage build → Nginx runtime
│   ├── nginx.conf            # Static caching + SPA fallback
│   └── vercel.json           # Vercel build & SPA rewrites
├── Dockerfile                # Backend image (multi-stage)
├── docker-compose.yml        # Local Postgres + backend
├── .env.example              # Backend / Compose env template
└── requirements*.txt         # Python dependencies
```
