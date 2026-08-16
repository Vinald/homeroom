---
name: school-mgmt-plan
description: Ground work on this school management system repo in the agreed plan (docs/PLANNING.md) — stack, roles, phased roadmap, and open decisions. Use before scaffolding, adding features, or deciding what to build next.
---

# School management system — project context

This repo builds a **single-school** management system, solo-built at a casual pace.
The full plan (stack, roles, data model, phased roadmap, open decisions) lives in
`docs/PLANNING.md` — read it before starting new work.

## Quick reference

- **Stack:** Next.js (App Router, TypeScript) + Supabase (Postgres, Auth, Storage), Tailwind + shadcn/ui, deployed on Vercel.
- **Roles:** Admin, Teacher, Student now; Parent portal deferred to Phase 5.
- **Access control:** enforce role-based access with Postgres Row-Level Security, not just UI checks.
- **Build order:** Phase 0 (auth/foundations) → 1 (students/classes/teachers) → 2 (attendance) → 3 (grades/report cards) → 4 (fees/payments) → 5 (dashboards/notifications/parent portal/exports).
- Each phase should ship something usable end-to-end before moving to the next.

## How to use this

1. Check `docs/PLANNING.md` for the current phase and any updated decisions before proposing new work.
2. Don't jump ahead of the current phase (e.g. don't build fees/payments before attendance exists) unless the user explicitly asks to reorder.
3. If a choice isn't settled yet (see "Open decisions" in the plan), ask rather than assuming.
4. When a phase's scope changes or a decision gets made, update `docs/PLANNING.md` to keep it current.
