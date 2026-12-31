# Homeroom frontend

The Next.js app for Homeroom: the role dashboards (school admin, teacher, student, parent) and the
school's public website at `/site`. See the [root README](../README.md) for the project overview.

## Stack

Next.js 16 (App Router, TypeScript), React 19, Tailwind CSS + shadcn/ui (built on
`@base-ui/react`), TanStack Query, Recharts, next-themes.

## Layout

```
app/
├── (auth)/login/     # sign-in
├── (dashboard)/      # school-admin, teacher, student, parent dashboards
└── site/             # the school's public website
components/           # shared UI (components/ui is shadcn)
lib/                  # API client, typed API modules, product tour steps
```

## Running

Local development runs in Docker from the repo root (`docker compose up`); the frontend is served
at http://localhost:3000. Package commands run in the container:

```bash
docker compose exec frontend pnpm lint
docker compose exec frontend pnpm build
```

## Configuration

`NEXT_PUBLIC_API_URL` (see `.env.example`) is the backend API base URL the browser calls. Next.js
inlines `NEXT_PUBLIC_*` values at build time, so a production image must be built with the right
value.

The production image (`Dockerfile`, default target) uses Next.js `output: "standalone"` and is
published to `ghcr.io/vinald/homeroom-frontend` by CI.
