---
name: school-mgmt-plan
description: Ground work on this school management system repo in the agreed plan (docs/PLANNING.md) — stack, roles, phased roadmap, and open decisions. Use before scaffolding, adding features, or deciding what to build next.
---

# School management system — project context

This repo builds a **multi-tenant SaaS** school management system (many schools as
customers, data isolated per school), each with a public-facing school website
included, solo-built at a casual pace. The full plan (stack, roles, data model,
phased roadmap, open decisions) lives in `docs/PLANNING.md` — read it before
starting new work.

## Quick reference

- **Stack:** Django + Django REST Framework + PostgreSQL (backend), Next.js (TypeScript, App Router) + Tailwind + shadcn/ui + TanStack Query (frontend), deployed on Vercel (frontend) + a managed Postgres/app host (backend, TBD).
- **Roles:** Platform admin, School admin, Teacher, Student now; Parent portal deferred to Phase 7.
- **Tenancy:** every school-scoped table carries a `school_id`; access control must enforce role permissions AND tenant isolation, centrally (e.g. queryset/permission base classes) — not per-view, not just in the UI.
- **Build order:** Phase 0 (tenancy + auth/foundations) → 1 (students/classes/teachers) → 2 (attendance) → 3 (grades/report cards) → 4 (fees/payments) → 5 (public school website) → 6 (tenant onboarding + platform billing) → 7 (dashboards/notifications/parent portal/exports).
- Each phase should ship something usable end-to-end before moving to the next.

## How to use this

1. Check `docs/PLANNING.md` for the current phase and any updated decisions before proposing new work.
2. Don't jump ahead of the current phase (e.g. don't build fees/payments before attendance exists) unless the user explicitly asks to reorder.
3. If a choice isn't settled yet (see "Open decisions" in the plan), ask rather than assuming.
4. When a phase's scope changes or a decision gets made, update `docs/PLANNING.md` to keep it current.
