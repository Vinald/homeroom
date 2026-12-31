---
name: school-mgmt-plan
description: Ground work on this school management system repo in its architecture and known limitations (the GitHub wiki): stack, roles, access-control pattern, and what's deliberately left out. Use before adding features or deciding what to build next.
---

# Homeroom: project context

This repo builds Homeroom, a **self-hosted, single-school** school management system: one school
per deployment, with its own database and its own public website built in. Schools license it and
run their own instance from versioned GHCR images (`docker-compose.prod.yml`); it is not a shared
multi-tenant SaaS. Multi-tenancy, Stripe billing, and the platform admin role were removed on
purpose. Solo-built at a casual pace; the core product is built and working. The detailed reference (role-by-role guides,
architecture, build log, known limitations) lives on the
[GitHub wiki](https://github.com/Vinald/homeroom/wiki); read it before starting new
work. The wiki is its own separate git repo; see the `run` skill's "Documentation practice" section
for how to clone and edit it.

## Quick reference

- **Stack:** Django + Django REST Framework + PostgreSQL (backend), Next.js (TypeScript, App Router) + Tailwind + shadcn/ui + TanStack Query (frontend). Dev environment is Docker Compose from the start.
- **Roles:** School admin, Teacher, Student, Parent (`accounts.User.Role`). There is no platform admin.
- **Access control:** there is no tenant scoping; everything belongs to the one school. Role checks live in DRF permission classes (`core.permissions`, plus per-app ones like `assessments.permissions.GradePermission`), and row scoping for students and parents happens in each view's `get_queryset` (students see only their own records, parents only their children's). Enforce both on the backend, never just in the UI.
- **School identity:** `website.SiteSettings` is a singleton holding the school's name and branding. A new deployment is provisioned with `manage.py setup_school`; `seed_demo_data` creates the Aquila International School demo.
- **Areas built:** auth, people & academic structure, attendance, grades/report cards (PDF), fees/payments (PDF receipts, CSV reports), the school's public website (branding, hero slider, staff directory, gallery, pages, announcements, contact form with admin inbox), admin dashboards, email notifications, parent portal, the rule-based "Ask AI" assistant, and the production self-hosting setup.

## How to use this

1. Check the wiki's `Known-Limitations` and `Open-Questions` pages before proposing new work: most gaps are deliberate simplifications, not oversights, and the reasoning for each is written down there.
2. This isn't phased development anymore; there's no "current phase" to avoid getting ahead of. New work is either closing a documented known limitation, or genuinely new scope the user asks for.
3. If a choice isn't settled yet (see `Open-Questions` on the wiki), ask rather than assuming.
4. When a real architectural decision gets made, update the relevant wiki page(s) to keep it current.
