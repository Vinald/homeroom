# Build Log

Human-readable narrative of the build, in order. See `docs/PHASE0_CHECKLIST.md` (and later phase checklists) for the checkbox-level view — this file is the "why" and "what happened" behind those checkboxes. Maintained per the `run` skill's documentation practice.

## 2026-08-18 — Backend scaffolding, Docker-first

- Initialized `backend/` with `uv`, targeting Python 3.13, and installed Django 6.1 + Django REST Framework + SimpleJWT (auth) + psycopg (Postgres driver) + django-cors-headers + django-environ.
- Created the Django project (`config`) and three Phase 0 apps under `backend/apps/`: `core` (shared tenant-scoping base model and audit mixin, used by every other app), `tenants` (the `School` model), and `accounts` (custom `User` model and role profiles) — matching the app breakdown already laid out in `TECHNICAL_DESIGN.md`.
- Decided to run Postgres and the backend through Docker Compose from the start, rather than the host-installed Postgres that was available — this keeps the dev environment reproducible regardless of what's on the host machine. Added `backend/Dockerfile` (built on `uv`, with the virtualenv placed at `/opt/venv` outside `/app` so bind-mounting the source code during development doesn't shadow the installed dependencies) and a root `docker-compose.yml` with a health-checked `db` service and a `backend` service that depends on it.
- Added `backend/.env.example` documenting the env vars the containers expect (Django secret key/debug/hosts, Postgres name/user/password/host/port).
