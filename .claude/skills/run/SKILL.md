---
name: run
description: How to run this project's dev environment (Docker Compose — Postgres + Django backend, later + Next.js frontend) and the standing practice of keeping docs/BUILD_LOG.md updated in readable form as the build progresses. Use whenever asked to run/launch/start this app, or after landing a build step.
---

# Running this project

Everything backend-related runs via Docker Compose from the start — no host-installed Postgres or Python virtualenv required for day-to-day dev.

## First-time setup

1. Copy `backend/.env.example` to `backend/.env`, and `frontend/.env.example` to `frontend/.env`, adjusting values if needed.
2. `docker compose up --build`
3. In another terminal: `docker compose exec backend python manage.py migrate`
4. `docker compose exec backend python manage.py createsuperuser` — creates a platform admin account, or use the seed command below instead.
5. `docker compose exec backend python manage.py seed_demo_data` — seeds two demo schools with a full set of users per role (school admin, teachers, students, a parent). All seeded accounts use password `password123`. Safe to re-run.

## Day to day

- `docker compose up` — starts Postgres (`db`), Django backend (`backend`), and the Next.js frontend (`frontend`).
- Django admin: http://localhost:8000/admin/
- API root: http://localhost:8000/api/v1/
- Frontend: http://localhost:3000/
- `docker compose exec backend python manage.py <command>` for any manage.py command (migrations, shell, etc.) — don't run Django commands on the host, the project's Python environment lives in the container.
- `docker compose exec frontend pnpm <command>` likewise for any frontend package-manager command.

## Documentation practice — keep this current every time, not just at milestones

Whenever a meaningful build step lands (a model added, a service wired up, a real architectural decision made — not every trivial edit), do both of these in the same commit as the change:

1. Append a short, human-readable entry to `docs/BUILD_LOG.md` — what was built, why, and any decision made along the way (e.g. "switched to Docker-first Postgres instead of a host install because..."). Write it so someone with no memory of this session can follow the story by reading top to bottom. Don't batch this up for later — write it as you go.
2. Check off the relevant box in the current phase checklist (`docs/PHASE0_CHECKLIST.md` for now; a new one per phase after that).
3. If the change adds or changes something an end user (any role) can actually do, update `docs/USER_MANUAL.md`'s relevant section — replace its "coming later" placeholder with real how-to content once the feature is real. Don't write manual content for features that don't exist yet.

This is what keeps the build legible to a future session or the user without having to re-derive it from `git log`.

## Known frontend gotcha

shadcn's `Select` in this project is built on `@base-ui/react`, not Radix — `<SelectValue>` does **not** automatically show a selected item's label, it renders the raw string value. Always give it an explicit render function: `<SelectValue placeholder="...">{(v) => (v ? labelFor(v) : "...")}</SelectValue>`. Found by testing in an actual browser, not from reading the code — verify any new `Select` the same way.
