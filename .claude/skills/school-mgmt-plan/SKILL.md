---
name: school-mgmt-plan
description: Ground work on this school management system repo in its architecture and known limitations (MANUAL.md) — stack, roles, tenancy pattern, and what's deliberately left out. Use before adding features or deciding what to build next.
---

# Vxnald — project context

This repo builds Vxnald, a **multi-tenant SaaS** school management system (many schools as
customers, data isolated per school), each with a public-facing school website included,
solo-built at a casual pace. The full 8-phase roadmap is built and verified end-to-end — this is a
finished, working product, not a work-in-progress. The detailed reference (role-by-role guide,
architecture, build history, known limitations) lives in `MANUAL.md` at the repo root — read it
before starting new work.

## Quick reference

- **Stack:** Django + Django REST Framework + PostgreSQL (backend), Next.js (TypeScript, App Router) + Tailwind + shadcn/ui + TanStack Query (frontend). Dev environment is Docker Compose from the start.
- **Roles:** Platform admin, School admin, Teacher, Student, Parent — all five are fully built (parent portal is not deferred; it shipped in the last phase).
- **Tenancy:** every school-scoped table carries a `school_id`; access control must enforce role permissions AND tenant isolation, centrally (`core.TenantScopedModel` + `TenantScopedModelViewSet`) — not per-view, not just in the UI.
- **Areas built:** tenancy/auth foundations, people & academic structure, attendance, grades/report cards, fees/payments, a per-school public website (branding, hero slider, staff directory, gallery, pages, announcements, contact form), tenant onboarding & Stripe platform billing, admin dashboards, email notifications, parent portal, and PDF/CSV data export.

## How to use this

1. Check `MANUAL.md`'s "Known limitations" and "Open questions / possible future work" sections before proposing new work — most gaps are deliberate simplifications, not oversights, and the reasoning for each is written down there.
2. This isn't phased development anymore — there's no "current phase" to avoid getting ahead of. New work is either closing a documented known limitation, or genuinely new scope the user asks for.
3. If a choice isn't settled yet (see "Open questions" in `MANUAL.md`), ask rather than assuming.
4. When a real architectural decision gets made, update `MANUAL.md` to keep it current.
