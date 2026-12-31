# Homeroom

Homeroom is a self-hosted school management system. Each deployment runs one school, with its own
database and its own public website built in. It covers the day-to-day of running a school:
students, classes, attendance, grades and report cards, fees, and a portal for parents.

Schools buy a license and run their own instance with Docker, using versioned images published to
GHCR. It is not a shared multi-tenant SaaS. See
[Self-Hosting](https://github.com/Vinald/homeroom/wiki/Self-Hosting).

**Full documentation lives on the [wiki](https://github.com/Vinald/homeroom/wiki):** role guides,
architecture, build history, known limitations, and open questions.

## Features

- **School admin:** students and teachers (including CSV bulk import), academic years, terms,
  classes and sections, subjects, enrollments, exams, attendance reports, and a dashboard with
  school-wide attendance, grades, and fee collection.
- **Teachers:** take attendance per section and enter exam grades.
- **Students:** view their own grades and report cards (PDF download) and their fees.
- **Parents:** view their children's attendance, grades, fees, and school announcements.
- **Fees:** fee structures, invoices, payments, PDF receipts, collection reports (CSV export), and
  fee-due reminder emails.
- **Public website:** the school's own site, managed from the admin dashboard: branding, hero
  slider, pages, announcements, staff directory, photo gallery, and a contact form with an admin
  inbox.
- **Ask AI:** a small rule-based assistant that answers attendance and fee questions from the
  school's own data. It is deterministic and read-only, with no external AI service.
- **Accounts:** email sign-in with JWT, rate-limited login, and self-service password reset by
  email (one-time links, expire after 24 hours, sign the user out everywhere).
- **Notifications:** absence and fee-due emails. With no SMTP configured, mail is printed to the
  backend logs.
- Light and dark mode, plus a guided product tour for first-time users.

## Stack

- **Backend:** Django 6 + Django REST Framework, PostgreSQL 17, ReportLab for PDFs
- **Frontend:** Next.js 16 (TypeScript, App Router), React 19, Tailwind + shadcn/ui, TanStack Query,
  Recharts
- **Auth:** JWT (access + refresh) with four roles: school admin, teacher, student, parent
- **Dev environment:** Docker Compose (Postgres + Django + Next.js)
- **Production:** gunicorn + Next.js standalone server behind Caddy (automatic HTTPS), published
  to GHCR on every merge to `main` (`ghcr.io/vinald/homeroom-backend`,
  `ghcr.io/vinald/homeroom-frontend`)
- **CI:** GitHub Actions runs the backend tests, a migrations check, and frontend lint and build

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
- Public school site: [http://localhost:3000/site](http://localhost:3000/site)
- Backend API: [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/)
- Django admin: [http://localhost:8000/admin/](http://localhost:8000/admin/)

`seed_demo_data` creates a demo school (Aquila International School) with one account per role.
Every account uses the password `password123`, for example `admin@aquila.edu`. See
[Getting Started](https://github.com/Vinald/homeroom/wiki/Getting-Started) for the full list of
logins and a walkthrough of each role.

Run the backend tests with:

```bash
docker compose exec backend python manage.py test
```

## Deploying

A deployment needs only `docker-compose.prod.yml`, a `.env` next to it (from
`prod.env.example`: the school's domain and image version), and `backend/.env`. Caddy is the only
service exposed: it gets a Let's Encrypt certificate for the domain and serves the app, the API
(`/api`), Django admin, and uploaded images from one origin, so the same images work for every
school.

```bash
docker compose -f docker-compose.prod.yml up -d
docker compose -f docker-compose.prod.yml exec backend python manage.py migrate
docker compose -f docker-compose.prod.yml exec backend python manage.py setup_school
```

See [Self-Hosting](https://github.com/Vinald/homeroom/wiki/Self-Hosting) for the full guide,
including environment variables, updates, and backups.

## Project structure

```
homeroom/
├── backend/                 # Django + DRF API
│   ├── apps/                # accounts, academics, attendance, assessments, finance,
│   │                        # website, assistant, core
│   └── config/              # settings (dev/prod), URLs
├── frontend/                # Next.js app: role dashboards + the school's public site
├── .github/workflows/       # CI: tests, then build and push images to GHCR
├── docker-compose.yml       # local dev
├── docker-compose.prod.yml  # self-hosted production deployment (with Caddy)
├── prod.env.example         # compose settings for a deployment: domain, version
└── LICENSE                  # proprietary, all rights reserved
```

## License

Proprietary. Copyright (c) 2026 Okiror Samuel Vinald. All Rights Reserved. Homeroom may only be
used under a written license agreement with the copyright owner. See [LICENSE](LICENSE). For
licensing inquiries, contact okiror1vinald@gmail.com.
