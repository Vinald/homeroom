# Vxnald

Vxnald is a multi-tenant school management SaaS — one platform serving many schools, each with its
own isolated data and its own public-facing website bundled in. It covers the day-to-day of running
a school (students, classes, attendance, grades/report cards, fees, parent visibility) alongside the
SaaS side of running the *platform* (self-serve school signup, subscription plans, Stripe billing).

Solo-built, casual pace, no hard deadline. The full 8-phase roadmap (see
[`docs/PLANNING.md`](docs/PLANNING.md)) is built and verified end-to-end — see
[`docs/BUILD_LOG.md`](docs/BUILD_LOG.md) for a narrative of how it got built, phase by phase, and
the `docs/PHASE*_CHECKLIST.md` files for the itemized, checkbox-level record of each phase.

## Stack

- **Backend:** Django + Django REST Framework, PostgreSQL
- **Frontend:** Next.js (TypeScript, App Router), Tailwind + shadcn/ui, TanStack Query
- **Auth:** JWT (access + refresh), role-based (platform admin / school admin / teacher / student / parent)
- **Payments:** Stripe (test mode), for platform subscription billing
- **Dev environment:** Docker Compose (Postgres + Django + Next.js)

## Features

| Area | What it does |
|---|---|
| Tenancy | Every school-scoped table carries a `school_id`; access control enforces role permissions *and* tenant isolation centrally, not per-view |
| People & academics | Students, teachers, classes, sections, subjects, enrollment — with CSV roster import |
| Attendance | Daily attendance by section, student self-view, admin reporting |
| Grades & report cards | Exams, per-student/subject grade entry, computed report cards |
| Fees & payments | Fee structures, generated invoices, payment recording, collection reports |
| Public school website | Per-school site settings, pages, announcements — live at `/site/<subdomain>`, no login needed |
| Tenant onboarding & billing | Self-serve signup (`/signup`) with tiered plans, Stripe checkout, platform-admin school management |
| Parent portal | Read-only access to a parent's own children's attendance, grades, and fees, plus school announcements |
| Dashboards | Real school-wide summaries (attendance %, grade average, fee collection %) on the school-admin overview |
| Notifications | Email alerts to parents on absence and fee-due/overdue invoices (console-logged in dev, real SMTP optional) |
| Data export | PDF report cards and fee receipts, CSV attendance/fee-collection reports |

## Running it locally

Requires Docker.

```bash
git clone https://github.com/Vinald/school-magament-system.git
cd school-magament-system
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up -d
```

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API: [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/)
- Django admin: [http://localhost:8000/admin/](http://localhost:8000/admin/)

Seed some demo data (two schools, one user per role, a full academic setup):

```bash
docker compose exec backend python manage.py seed_demo_data
```

Every seeded account uses the password `password123` — see
[`docs/USER_MANUAL.md`](docs/USER_MANUAL.md) for the full list of demo logins and a walkthrough of
what each role can do. Stripe billing works out of the box without any keys (signup just activates
the subscription directly); see the same doc and [`docs/PHASE6_CHECKLIST.md`](docs/PHASE6_CHECKLIST.md)
for wiring up real Stripe test-mode keys.

## Project structure

```
school-magament-system/
├── backend/     # Django + DRF API
├── frontend/    # Next.js app (dashboards, public marketing/signup, per-school public sites)
├── docs/        # Planning, build log, per-phase checklists, user manual
└── docker-compose.yml
```

See [`docs/USER_MANUAL.md`](docs/USER_MANUAL.md) for what each role can do and the endpoints behind
it, and the `docs/PHASE*_CHECKLIST.md` files for what's verified working at each stage of the build.
