# Homeroom

Homeroom is a standalone school management system: one school per deployment, with its own
database and its own public-facing website bundled in. It covers the day-to-day of running a
school — students, classes, attendance, grades/report cards, fees, and parent visibility — plus a
small rule-based "Ask AI" assistant for attendance/fee questions.

It's sold and self-hosted per client (a client runs their own instance via Docker, from versioned
images this repo publishes to GHCR), not rented as multi-tenant SaaS — see
[Self-Hosting](https://github.com/Vinald/homeroom/wiki/Self-Hosting) below.

Solo-built, casual pace, no hard deadline. **Full documentation lives on the
[wiki](https://github.com/Vinald/homeroom/wiki)** — role-by-role guides, architecture,
build history, known limitations, and open questions.

## Stack

- **Backend:** Django + Django REST Framework, PostgreSQL
- **Frontend:** Next.js (TypeScript, App Router), Tailwind + shadcn/ui, TanStack Query
- **Auth:** JWT (access + refresh), role-based (school admin / teacher / student / parent)
- **Dev environment:** Docker Compose (Postgres + Django + Next.js)
- **Production:** gunicorn + Next.js standalone server, published as versioned images to GHCR
  (`ghcr.io/vinald/homeroom-backend`, `ghcr.io/vinald/homeroom-frontend`)

## Running it locally

Requires Docker.

```bash
git clone https://github.com/Vinald/homeroom.git
cd homeroom
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up -d
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_demo_data
```

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API: [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/)
- Django admin: [http://localhost:8000/admin/](http://localhost:8000/admin/)

See the wiki's [Getting Started](https://github.com/Vinald/homeroom/wiki/Getting-Started)
page for demo account logins and a walkthrough of what each role can do.

For a real deployment (not local dev), see the wiki's
[Self-Hosting](https://github.com/Vinald/homeroom/wiki/Self-Hosting) page — it covers
`docker-compose.prod.yml`, pulling versioned GHCR images, and the one-time `setup_school`
command that provisions the school and its first admin.

## Project structure

```
homeroom/
├── backend/     # Django + DRF API
├── frontend/    # Next.js app (dashboard + the school's public site)
├── README.md    # this file
├── docker-compose.yml       # local dev
└── docker-compose.prod.yml  # self-hosted production deployment
```
