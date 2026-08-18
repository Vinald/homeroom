# Vxnald — Phase 0 Build Checklist

Working checklist for the current build session (Phase 0 — Foundations, per `PLANNING.md`). Updated as we go; check items off in place rather than rewriting the file.

Everything backend runs in Docker from the start (Postgres + Django), per your instruction — no host-installed Postgres dependency.

## Backend

- [x] `backend/` initialized with `uv`, Django + DRF + SimpleJWT + psycopg + cors-headers + django-environ installed
- [x] Django project `config` created
- [x] Apps scaffolded: `core`, `tenants`, `accounts`
- [x] `backend/Dockerfile`
- [x] `docker-compose.yml` (db + backend services)
- [x] `.env.example` + `backend/.env` (gitignored) for DB creds/secrets
- [x] Settings split (`config/settings/base.py`, `dev.py`, `prod.py`), env-driven DB config, CORS, DRF + JWT defaults
- [x] `core`: `TenantScopedModel` abstract base + audit mixin
- [x] `tenants`: `School` model
- [x] `accounts`: custom `User` model (role + school FK) + `TeacherProfile`/`StudentProfile`/`ParentProfile`, set as `AUTH_USER_MODEL`
- [x] Migrations created and run inside the `backend` container
- [x] Platform admin superuser created
- [x] `docker compose up` brings up `db` + `backend`; Django admin reachable at `localhost:8000/admin/`
- [x] Auth endpoints verified end-to-end: `POST /auth/login/`, `GET /auth/me/` (login → token → `/me/` tested with curl)

## Frontend

- [x] `frontend/` scaffolded with Next.js (TypeScript, App Router, Tailwind) via `pnpm create next-app`, plus shadcn/ui and TanStack Query
- [x] `frontend/Dockerfile` + `docker-compose.yml` service
- [x] Base route groups: `(auth)` login page, `(dashboard)` empty role-based shells (one per role)
- [x] API client (`lib/api-client.ts`) pointed at the backend container
- [x] `docker compose up` brings up `db` + `backend` + `frontend` together; login page and auth redirect verified in an actual browser

## Extras beyond the original Phase 0 scope

- [x] `seed_demo_data` management command — two demo schools with a full set of users per role, idempotent, password `password123`

## Wrap-up

- [x] Commit incrementally, one-line messages, no co-author trailer (as established)
- [ ] Update `PLANNING.md`'s "Next step" once Phase 0 is fully done (still open: platform-admin school-management endpoints/UI, wiring the frontend to more than auth)
