---
name: run
description: How to run this project's dev environment (Docker Compose — Postgres + Django backend, Next.js frontend) and the standing practice of keeping the GitHub wiki current as the build progresses. Use whenever asked to run/launch/start this app, or after landing a build step.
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

`README.md` stays a simple pitch/stack/quickstart pointer. Everything detailed — role-by-role
guides, architecture, known limitations, build log, open questions — lives on the
[GitHub wiki](https://github.com/Vinald/school-magament-system/wiki), which is its own git repo
(`https://github.com/Vinald/school-magament-system.wiki.git`), not a folder in this one. To edit it:

```bash
git clone https://github.com/Vinald/school-magament-system.wiki.git /tmp/vxnald-wiki
# edit the relevant .md file(s) in /tmp/vxnald-wiki
cd /tmp/vxnald-wiki && git add -A && git commit -m "..." && git push
```

(If the wiki has never had a page created, GitHub won't expose the clone URL until someone creates
the first page through the web UI — a one-time, user-only step.)

Whenever a meaningful change lands (a model added, a real architectural decision made, a new
known-limitation introduced or an old one closed — not every trivial edit), update the relevant
wiki page(s) in the same work session as the change:

1. If it adds or changes something an end user (any role) can actually do, update the relevant
   role-guide page.
2. If it's a deliberate simplification/gap, add it to `Known-Limitations.md` (with the *why*, not
   just the *what* — that's what lets a future session judge whether it's still acceptable).
3. If it's a real architectural or technology choice, add a line to `Architecture.md` or
   `How-It-Was-Built.md`.
4. Link new pages from `Home.md` and `_Sidebar.md` so they're actually reachable.

Don't write documentation for features that don't exist yet, and don't let this sprawl beyond what's
useful — one paragraph per notable decision is enough; `git log` is the authoritative detailed
record if someone needs it.

## Known frontend gotcha

shadcn's `Select` in this project is built on `@base-ui/react`, not Radix — `<SelectValue>` does **not** automatically show a selected item's label, it renders the raw string value. Always give it an explicit render function: `<SelectValue placeholder="...">{(v) => (v ? labelFor(v) : "...")}</SelectValue>`. Found by testing in an actual browser, not from reading the code — verify any new `Select` the same way.
