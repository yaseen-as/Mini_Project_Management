# PMS — Mini Project Management API + Dashboard

A small full-stack system: a company manages **projects** and the **tasks** assigned to its users. JWT auth, role-based access control, layered FastAPI backend, and a minimal Next.js dashboard.

> Built for the take-home brief. Stack: **FastAPI (Python 3.12) · PostgreSQL · Next.js 15 · Tailwind + shadcn-style UI**.

---

## TL;DR

```bash
docker compose up --build
```

- API:     <http://localhost:8000>     (Swagger: <http://localhost:8000/docs>)
- Web:     <http://localhost:3000>
- Postgres: `localhost:5432` (user `pms`, password `pms`, db `pms`)

Seeded accounts (created by the first migration):

| Role      | Email                | Password   |
|-----------|----------------------|------------|
| admin     | admin@example.com    | admin123   |
| developer | dev@example.com      | dev12345   |

---

## Architecture

```
┌────────────────────────┐   HTTP    ┌────────────────────────┐   SQL    ┌──────────────┐
│  Next.js (App Router)  │ ────────► │  FastAPI (api/v1/*)    │ ───────► │ PostgreSQL   │
│  shadcn + Tailwind     │   JWT     │  routers ─ services ─  │          │              │
│  TanStack Query        │           │  repositories ─ models │          │              │
└────────────────────────┘           └────────────────────────┘          └──────────────┘
```

Backend layers (`backend/app/`):

| Layer          | Folder            | Responsibility                                      |
|----------------|-------------------|-----------------------------------------------------|
| API            | `api/v1/`         | HTTP, dependency injection, status codes            |
| Service        | `services/`       | Business rules, RBAC checks, transactions           |
| Repository     | `repositories/`   | DB access (SQLAlchemy queries)                      |
| Model          | `models/`         | ORM definitions                                     |
| Schema         | `schemas/`        | Pydantic DTOs (request/response/validation)         |
| Core           | `core/`           | Settings, security, FastAPI dependencies            |

A custom `AppError` is raised from the service layer and rendered by a global
handler as `{ "error": { "code": ..., "message": ... } }`. SQLAlchemy
`IntegrityError` becomes a 409.

Frontend (`frontend/src/`):

```
app/
  login/page.tsx             public login screen
  (app)/                     auth-gated route group
    layout.tsx               sidebar + logout + guard
    projects/page.tsx        list + search + create + delete
    tasks/page.tsx           list + filters + create + inline status edit
components/
  ui/                        shadcn-style primitives
  create-project-dialog.tsx
  create-task-dialog.tsx
lib/
  api.ts                     axios + auth interceptor + 401 handling
  auth.tsx                   AuthProvider, useAuth
  queries.ts                 all TanStack Query hooks
types/api.ts                 mirror of backend schemas
```

---

## ER diagram

See [`docs/er-diagram.md`](docs/er-diagram.md). Quick view:

```
users ──< projects ──< tasks
   └─────────────────< tasks   (tasks.assigned_to nullable, ON DELETE SET NULL)
```

---

## Setup — local (without Docker)

### Backend

```bash
cd backend
cp .env.example .env             # edit DATABASE_URL etc.
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head             # creates schema + seeds admin/dev users
uvicorn app.main:app --reload --port 8000
```

Run the test suite:

```bash
DATABASE_URL=sqlite:///./test.db pytest -q
```

The pytest suite uses an in-process SQLite database so it has no external
dependencies — `psycopg2` is not invoked. Postgres is only required at runtime.

### Frontend

```bash
cd frontend
cp .env.example .env.local       # NEXT_PUBLIC_API_URL=http://localhost:8000
npm install
npm run dev                      # http://localhost:3000
```

---

## Setup — Docker

```bash
docker compose up --build
```

This brings up:

- **db** — Postgres 16 (named volume `pms_db`, health-checked)
- **api** — FastAPI; runs `alembic upgrade head` then `uvicorn` on container start
- **web** — Next.js production build on port 3000

Stop with `docker compose down`. Add `-v` to wipe the database volume.

---

## API summary

All endpoints live under `/api/v1`. Full schema lives at `/docs` (Swagger UI) once the API is running.

| Method | Path                          | Auth                | Notes                                |
|--------|-------------------------------|---------------------|--------------------------------------|
| POST   | `/auth/login`                 | public              | `{access_token, token_type, user}`   |
| GET    | `/auth/me`                    | bearer              | current user echo                    |
| POST   | `/users`                      | admin               | hashes password, validates email     |
| GET    | `/users`                      | bearer              | paginated                            |
| POST   | `/projects`                   | bearer              | `created_by = current user`          |
| GET    | `/projects`                   | bearer              | paginated, `?q=` search              |
| PATCH  | `/projects/{id}`              | admin               | partial update                       |
| DELETE | `/projects/{id}`              | admin               | cascades to tasks                    |
| POST   | `/tasks`                      | admin               |                                      |
| GET    | `/tasks`                      | bearer              | `?project_id&status&assigned_to`     |
| PATCH  | `/tasks/{id}/assign`          | admin               | reassign / clear                     |
| PATCH  | `/tasks/{id}/status`          | admin **or** assignee | developer self-update path         |

Pagination shape:

```json
{ "items": [...], "total": 42, "page": 1, "size": 20, "pages": 3 }
```

Error shape:

```json
{ "error": { "code": "invalid_credentials", "message": "Invalid email or password." } }
```

Validation errors land as 422 with the standard FastAPI body.

A ready-to-import Postman collection is at [`docs/postman_collection.json`](docs/postman_collection.json) — `Login` writes the access token into the `token` collection variable, so subsequent requests authenticate automatically.

---

## RBAC matrix

| Action                              | Admin | Developer                    |
|-------------------------------------|:-----:|:----------------------------:|
| Login / view self / list users      |  ✔︎   | ✔︎                           |
| Create user                         |  ✔︎   | ✖︎                           |
| Create project                      |  ✔︎   | ✔︎ (becomes `created_by`)    |
| List projects                       |  ✔︎   | ✔︎                           |
| Update / delete project             |  ✔︎   | ✖︎                           |
| Create / assign tasks               |  ✔︎   | ✖︎                           |
| List tasks (any filter)             |  ✔︎   | ✔︎                           |
| Update task status                  |  ✔︎   | ✔︎ — only on tasks assigned to them |

---

## Environment variables

Backend (`backend/.env`):

| Var | Default | Notes |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg2://pms:pms@localhost:5432/pms` | SQLAlchemy URL |
| `SECRET_KEY` | _(required in prod)_ | HS256 signing key |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | |
| `JWT_ALGORITHM` | `HS256` | |
| `CORS_ORIGINS` | `http://localhost:3000` | comma-separated |
| `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` | `admin@example.com` / `admin123` | used by initial migration |
| `SEED_DEV_EMAIL` / `SEED_DEV_PASSWORD` | `dev@example.com` / `dev12345` | used by initial migration |

Frontend (`frontend/.env.local`):

| Var | Default | Notes |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | base URL for axios |

Examples live at `backend/.env.example` and `frontend/.env.example`.

---

## Tests

```bash
cd backend
DATABASE_URL=sqlite:///./test.db pytest -q
```

Covers:
- Login success & failure
- `auth/me` token gating
- Admin-only user creation; duplicate-email 409
- Project create / list / update / RBAC delete
- Task create (admin-only), inline status update by assignee, RBAC enforcement, filter combinations, assign endpoint

---

## Project layout

```
PMS/
├── README.md                     ← you are here
├── plan.md                       project plan
├── CLAUDE.md                     execution playbook for Claude-driven work
├── docker-compose.yml
├── docs/
│   ├── er-diagram.md
│   └── postman_collection.json
├── backend/
│   ├── app/                      FastAPI app (layered)
│   ├── alembic/                  migrations
│   ├── tests/                    pytest suite
│   ├── pyproject.toml
│   ├── Dockerfile
│   └── .env.example
└── frontend/
    ├── src/                      Next.js app
    ├── package.json
    ├── tailwind.config.ts
    ├── Dockerfile
    └── .env.example
```
