# Build Log

Human-readable narrative of the build, in order. See `docs/PHASE0_CHECKLIST.md` (and later phase checklists) for the checkbox-level view — this file is the "why" and "what happened" behind those checkboxes. Maintained per the `run` skill's documentation practice.

## 2026-08-18 — Backend scaffolding, Docker-first

- Initialized `backend/` with `uv`, targeting Python 3.13, and installed Django 6.1 + Django REST Framework + SimpleJWT (auth) + psycopg (Postgres driver) + django-cors-headers + django-environ.
- Created the Django project (`config`) and three Phase 0 apps under `backend/apps/`: `core` (shared tenant-scoping base model and audit mixin, used by every other app), `tenants` (the `School` model), and `accounts` (custom `User` model and role profiles) — matching the app breakdown already laid out in `TECHNICAL_DESIGN.md`.
- Decided to run Postgres and the backend through Docker Compose from the start, rather than the host-installed Postgres that was available — this keeps the dev environment reproducible regardless of what's on the host machine. Added `backend/Dockerfile` (built on `uv`, with the virtualenv placed at `/opt/venv` outside `/app` so bind-mounting the source code during development doesn't shadow the installed dependencies) and a root `docker-compose.yml` with a health-checked `db` service and a `backend` service that depends on it.
- Added `backend/.env.example` documenting the env vars the containers expect (Django secret key/debug/hosts, Postgres name/user/password/host/port).

## 2026-08-18 — Tenancy, custom user, and working auth

- Split settings into `config/settings/{base,dev,prod}.py`, all env-driven via `django-environ`; `manage.py`/`wsgi.py`/`asgi.py` default to `config.settings.dev`.
- Added `core.TenantScopedModel` — the abstract base every school-scoped model will inherit (adds a `school` FK plus created/updated timestamps), so tenant isolation and audit fields live in one place instead of being repeated per app.
- Added `tenants.School` — the tenant itself (name, subdomain, custom domain, logo, theme colors, active flag). Adding a logo `ImageField` pulled in Pillow as a dependency.
- Added a custom `accounts.User` (email-based login, not Django's default username) with a `role` choice field (platform_admin/school_admin/teacher/student/parent) and a nullable `school` FK — null only for platform_admin, who isn't scoped to one school. `TeacherProfile`/`StudentProfile`/`ParentProfile` extend `TenantScopedModel` directly (not reached through `user.school`) so they can be queried and constrained per-school on their own — this is what let `StudentProfile.admission_no` be uniquely constrained per school rather than globally.
- Wired up JWT auth under `/api/v1/auth/`: `login/` (SimpleJWT token pair), `logout/` (blacklists the refresh token — added `rest_framework_simplejwt.token_blacklist` to do this), `token/refresh/`, and `me/` (returns the authenticated user's own role/school).
- Generated and ran the initial migrations inside the `backend` container, created a platform-admin superuser, and verified the whole path end-to-end with curl: login returns an access/refresh pair, and `GET /auth/me/` with that access token correctly returns the platform admin's profile with `school_id: null`.
- Hit and fixed two real startup errors along the way: a missing Pillow dependency (Django's system check caught it before the server would even start), and a stale migration-graph error from Django's autoreloader that cleared on a container restart once migrations existed — worth knowing that error can look scarier than it is.
