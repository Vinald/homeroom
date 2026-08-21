---
name: run
description: How to run this project's dev environment (Docker Compose — Postgres + Django backend, Next.js frontend) and the standing practice of keeping MANUAL.md current as the build progresses. Use whenever asked to run/launch/start this app, or after landing a build step.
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

The project's whole documentation surface is two files: `README.md` (pitch, stack, quickstart) and
`MANUAL.md` (role-by-role guide, architecture, known limitations, build history, open questions).
There's no separate build log or per-phase checklist anymore — those were consolidated into
`MANUAL.md` once the full roadmap was built, to avoid the docs outgrowing what's actually necessary
for using and maintaining a finished product.

Whenever a meaningful change lands (a model added, a real architectural decision made, a new
known-limitation introduced or an old one closed — not every trivial edit), update `MANUAL.md` in
the same commit as the change:

1. If it adds or changes something an end user (any role) can actually do, update the relevant
   role section.
2. If it's a deliberate simplification/gap, add it to "Known limitations" (with the *why*, not just
   the *what* — that's what lets a future session judge whether it's still acceptable).
3. If it's a real architectural or technology choice, add a line to "How it was built."

Don't write documentation for features that don't exist yet, and don't let this turn back into a
sprawling multi-file history — one paragraph per notable decision is enough; `git log` is the
authoritative detailed record if someone needs it.

## Known frontend gotcha

shadcn's `Select` in this project is built on `@base-ui/react`, not Radix — `<SelectValue>` does **not** automatically show a selected item's label, it renders the raw string value. Always give it an explicit render function: `<SelectValue placeholder="...">{(v) => (v ? labelFor(v) : "...")}</SelectValue>`. Found by testing in an actual browser, not from reading the code — verify any new `Select` the same way.
