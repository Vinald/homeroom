# Homeroom

Homeroom is a multi-tenant school management SaaS — one platform serving many schools, each with its
own isolated data and its own public-facing website bundled in. It covers the day-to-day of running
a school (students, classes, attendance, grades/report cards, fees, parent visibility) alongside the
SaaS side of running the *platform* (self-serve school signup, subscription plans, Stripe billing).

Solo-built, casual pace, no hard deadline. The full 8-phase roadmap is built and verified
end-to-end. **Full documentation lives on the
[wiki](https://github.com/Vinald/homeroom/wiki)** — role-by-role guides, architecture,
build history, known limitations, and open questions.

## Stack

- **Backend:** Django + Django REST Framework, PostgreSQL
- **Frontend:** Next.js (TypeScript, App Router), Tailwind + shadcn/ui, TanStack Query
- **Auth:** JWT (access + refresh), role-based (platform admin / school admin / teacher / student / parent)
- **Payments:** Stripe (test mode), for platform subscription billing
- **Dev environment:** Docker Compose (Postgres + Django + Next.js)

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

Homeroom is sold and deployed as a standalone, self-hosted instance per school client (not
rented multi-tenant SaaS). See the wiki's [Self-Hosting](https://github.com/Vinald/homeroom/wiki/Self-Hosting)
page for production deployment via Docker Compose and versioned GHCR images.

## Project structure

```
homeroom/
├── backend/     # Django + DRF API
├── frontend/    # Next.js app (dashboards, public marketing/signup, per-school public sites)
├── README.md    # this file
└── docker-compose.yml
```
