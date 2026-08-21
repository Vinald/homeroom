# Vxnald — Project Plan

The competitive research and persona scenarios that fed the roadmap and open decisions below used to live in separate `BENCHMARKING.md`/`USER_SCENARIOS.md` files; both are folded in as appendices (§9, §10) now that the decisions they informed are resolved, so there's one less pair of files to keep in sync. The pre-implementation `TECHNICAL_DESIGN.md` (project structure/schema/endpoints as originally planned before Phase 0) was removed outright once it drifted out of sync with the real, built system — the actual code plus `BUILD_LOG.md` and the `PHASE*_CHECKLIST.md` files are the authoritative record of what got built.

## 1. Overview

- **Name:** Vxnald.
- **Scope:** Multi-tenant SaaS — one platform serving many schools as customers, each school's data isolated from the others. Each school also gets a public-facing school website as part of the package.
- **Builder:** Solo, casual pace — no hard deadline.
- **MVP goal:** Students, classes & attendance + grades/report cards + fees/payments, all in v1, scoped per-school.
- **Stack:**
  - **Backend:** Django + Django REST Framework, PostgreSQL.
    - Why: this is CRUD/admin-heavy work (student records, grades, fees) — Django's built-in admin, ORM, and auth save a lot of hand-rolled plumbing, and it's proven at production scale. Chosen over FastAPI (less batteries-included for auth/admin) and Spring Boot (slower dev velocity for a solo builder), given prior experience with Django.
  - **Frontend:** Next.js (TypeScript, App Router), Tailwind + shadcn/ui, TanStack Query for data fetching against the Django API.
    - Why: role-based portals (admin/teacher/student/parent) via routing, and it can also host each school's public marketing/website pages — one framework for both the app and the public site.
  - **Deployment:** Vercel (frontend), a managed Postgres + app host for the Django backend (e.g. Railway/Render — decide when we get there).

## 2. Project structure (planned)

Monorepo — one repo holding both backend and frontend, since this is a solo effort and they evolve together. Nothing here is scaffolded yet; this is the intended layout for when Phase 0 starts.

```
school-magament-system/
├── backend/                     # Django + DRF
│   ├── config/                  # settings, root urls, wsgi/asgi
│   ├── apps/
│   │   ├── tenants/              # school (tenant) model, tenant-scoping middleware/mixins
│   │   ├── accounts/             # users, auth, roles/permissions
│   │   ├── academics/            # classes, sections, subjects, enrollment
│   │   ├── attendance/
│   │   ├── assessments/          # exams, grades, report cards
│   │   ├── finance/               # school-internal fee structures, invoices, payments
│   │   ├── website/                # per-school public site content (pages, announcements, media)
│   │   └── billing/                 # platform-level subscriptions/billing
│   ├── manage.py
│   └── pyproject.toml (or requirements/)
├── frontend/                     # Next.js
│   ├── app/
│   │   ├── (marketing)/           # public marketing/pricing pages for the SaaS product itself
│   │   ├── (school-site)/          # each school's public website, resolved by subdomain
│   │   ├── (dashboard)/
│   │   │   ├── admin/               # school admin portal
│   │   │   ├── teacher/
│   │   │   └── student/
│   │   └── (auth)/                 # login/signup
│   ├── components/
│   ├── lib/                        # API client, auth helpers, hooks
│   └── package.json
├── docs/
│   └── PLANNING.md
└── .claude/
    └── skills/school-mgmt-plan/
```

Notes:
- `apps/tenants` is the foundation everything else depends on — every other Django app's models get a `school` FK, and a shared base queryset/permission class enforces tenant scoping so individual views can't forget it.
- `(marketing)`, `(school-site)`, `(dashboard)`, `(auth)` are Next.js route groups — they share one deployable app but keep concerns visually separated in the codebase.
- Backend and frontend stay decoupled (REST API boundary) so either could later be redeployed or swapped independently if needed.

## 3. Roles & access

| Role | Can do |
|---|---|
| Platform admin *(you)* | Manage tenant (school) accounts, subscriptions, platform-wide settings |
| School admin | Full CRUD on students, teachers, classes, fees, website content — scoped to their school |
| Teacher | Manage attendance & grades for their assigned classes; view their students |
| Student | View own attendance, grades, report card, fee status |
| Parent *(later phase, optional)* | View their child's attendance, grades, fee status |

Every school-scoped model carries a `school_id` (tenant) foreign key, and access control must enforce **both** role permissions **and** tenant isolation — a school admin or teacher must never be able to see another school's data, enforced at the query layer (not just hidden in the UI).

## 4. Core domain model (conceptual, not schema yet)

- **Tenancy:** schools (tenant), subscription/plan info per school
- **People:** users (auth identity), profiles (platform admin/school admin/teacher/student/parent), students, teachers — all scoped to a school except platform admin
- **Academic structure:** academic_years, classes (e.g. "Grade 9"), sections (e.g. "9-A"), subjects, class_subject_teacher assignments
- **Enrollment:** which student is in which class/section for which academic year
- **Attendance:** daily attendance records per student per class session
- **Assessment:** exams/assessments, grade entries per student per subject per exam, computed report cards
- **Finance (school-internal):** fee_structures (per class/term), invoices per student, payments against invoices
- **School website:** per-school site settings (name, logo, theme/colors, domain/subdomain), pages (home/about/admissions/contact), announcements/news posts, media/gallery
- **Billing (platform-level):** subscription plans, per-school billing status — separate from the school-internal fees module above

## 5. Roadmap (phased milestones)

Sizes are rough relative effort (S/M/L), not calendar time — useful for pacing a solo, no-deadline build.

### Phase 0 — Foundations `L`
- Django + DRF backend scaffold, Next.js frontend scaffold, repo structure, env config
- Core tenancy model: school as a first-class entity, every school-scoped table carries `school_id`
- Auth: platform admin / school admin / teacher / student login
- Base layout, role-based routing/dashboards (empty shells)

### Phase 1 — People & academic structure `M`
- School admin CRUD: students, teachers, classes, sections, subjects
- Enrollment: assign students to class/section per academic year
- Assign teachers to subjects/classes

### Phase 2 — Attendance `S`
- Teacher: take daily attendance for their class
- Student: view own attendance history
- School admin: view/edit attendance, basic attendance reports (e.g. % present)

### Phase 3 — Grades & report cards `M`
- Define exams/assessments per term
- Teacher: enter grades per student/subject/exam
- Generate report card view per student (and printable/exportable version)

### Phase 4 — Fees & payments `M`
- Define fee structures per class/term
- Generate invoices per student
- Record payments, track outstanding balance
- School admin: fee collection reports

### Phase 5 — Public school website `M`
- Per-school site settings: name, logo, theme colors, subdomain (e.g. `schoolname.yourapp.com`)
- Editable pages: home, about, admissions/contact
- Announcements/news feed, media/photo gallery
- This is a sales differentiator — revisit whether to pull it earlier once Phase 0's tenancy model exists

### Phase 6 — Tenant onboarding & platform billing `M`
- Self-serve (or admin-assisted) school signup flow
- Subscription plans, payment integration (e.g. Stripe) for platform billing — distinct from the school's own fee-collection module in Phase 4
- Plan limits/tiers if applicable (e.g. student count caps per tier)

### Phase 7 — Polish & extras `L`
- Dashboards with real summaries (attendance %, fee collection, grade averages)
- Notifications (e.g. absence alerts, fee due reminders) — email to start
- Parent portal (read-only view of their child's data)
- Data export (CSV/PDF report cards, fee receipts)

Each phase should end with something usable end-to-end (not just backend) — e.g. after Phase 2 you can actually run attendance for a real class, not just have the tables for it. Dependency order: 0 → 1 → 2/3/4 (can interleave once 1 is done) → 5 → 6 → 7. Phase 5 (website) only needs Phase 0's tenancy model, so it's the one phase most reasonable to pull earlier if you want a sellable demo sooner.

## 6. Non-functional considerations

- **Tenant isolation:** every query scoped to `school_id`; consider a shared-DB-with-tenant-column approach for MVP (see open decisions) but enforce isolation centrally (e.g. DRF permission/queryset base classes), not per-view
- **Data integrity:** one academic year/class/section per student per term — avoid double-enrollment
- **Auditability:** who edited attendance/grades and when (simple updated_by/updated_at is enough for v1)
- **Backups:** managed Postgres backups; confirm retention on whatever host is chosen
- **Privacy:** student data is sensitive — restrict admin-only fields (e.g. contact info) at the API/query layer, not just UI hiding

## 7. Open decisions to revisit later

- **Multi-tenancy approach:** shared database with a `school_id` column on every table (simpler, cheaper, recommended for MVP) vs. schema-per-tenant or database-per-tenant (stronger isolation, more ops overhead) — start shared, revisit if a customer needs stronger isolation guarantees.
- **Domains:** partially resolved in Phase 5 — the public website API is already subdomain-agnostic (resolves by `school_slug` regardless of how the request arrives), but the frontend currently serves it path-based (`/site/{slug}`) rather than via a real subdomain, since `schoolname.vxnald.com` routing needs a reverse proxy/wildcard DNS at deploy time. Switching later is a routing change only, not a rebuild. Custom domain support (`www.actualschool.com`) still a later/premium feature.
- **Website customization depth:** fixed template with configurable content/branding shipped in Phase 5 (logo/colors come from `School`, tagline/contact/social from `SiteSettings`, content from `Page`) — a full drag-and-drop site builder remains out of scope, as recommended here originally.
- ~~**Pricing model**~~ — resolved in Phase 6: tiered flat plans (Starter/Growth/Enterprise, each a flat monthly price with a student-count cap), not per-student pricing — matches the differentiator flagged in `BENCHMARKING.md` (per-student pricing is the market's top complaint).
- Multiple academic years/history retention — how far back do we need old records visible?
- ~~**Notification channel**~~ — resolved in Phase 7 for now: email only (`apps.core.notifications`, console backend in dev, real SMTP via env vars). SMS remains a possible later addition if a customer needs it, but wasn't built — no cost/complexity taken on for a channel nothing has asked for yet.
- Report card format/template — school-specific grading scale (letter grades vs percentages vs GPA)?
- ~~**Parent portal timing**~~ — resolved: stayed in Phase 7 rather than pulling earlier (built in normal roadmap order once Phases 1–4 gave it real student data to attach to) — see `PHASE7_CHECKLIST.md`.
- ~~**CSV roster import**~~ — resolved: landed in Phase 1 as `POST /api/v1/students/import/` (see `BUILD_LOG.md`, `USER_MANUAL.md`).
- ~~**Student fee visibility**~~ — resolved in Phase 4: students see their own invoices read-only (`GET /invoices/me/`, `/student/fees`), same pattern as attendance/grades.

## 8. Next step

Phases 0–7 (foundations, people & academic structure, attendance, grades & report cards, fees & payments, public school website, tenant onboarding & platform billing, and dashboards/notifications/parent portal/exports) are all built and verified end-to-end — see `PHASE0_CHECKLIST.md` through `PHASE7_CHECKLIST.md`. That's the full roadmap in section 5 — remaining work is refinement/polish (e.g. closing the known gaps noted in each phase's checklist) rather than a new phase, unless new scope gets added to the roadmap.

## 9. Appendix A — Competitive benchmark

*(Formerly `BENCHMARKING.md`. Researched 2026-08-16 — a snapshot of the market, not exhaustive; revisit before any future pricing/launch decisions.)*

### Competitor table

| Product | Target market | Standout features | Website/CMS bundled with core SIS? |
|---|---|---|---|
| PowerSchool SIS | Large US K-12 districts | Deep SIS depth, compliance/state reporting, district-scale analytics | No |
| Infinite Campus | Large US K-12 districts | State reporting compliance, parent portal | No |
| Gradelink | Small–mid private/charter/faith-based K-12 | All-in-one grading, attendance, admissions, billing, communication; high satisfaction | No |
| Alma | Mid-size K-12, modern UX focus | Clean dashboards, integrates with Google Classroom/Canvas | No |
| ManageBac / Veracross | International/IB schools | Curriculum planning, admissions/advancement | No (Veracross sells site tools via partners) |
| Fedena | Emerging markets (Asia/Africa), modular | Modular add-ons, ERP-style, affordable | Partial, via add-on |
| OpenEduCat | Budget-conscious schools/colleges, open-source | Odoo-based, free/open core, extensible | No |
| Blackbaud School Website System | US private/independent schools | Dedicated CMS specifically for school websites, ties into Blackbaud SIS | Yes, but sold as a **separate** product |
| eSchool SaaS / Mighty School Pro / Exattosoft | Budget multi-branch SaaS (marketplace products, emerging markets) | Multi-branch, website builder/CMS genuinely bundled into the core admin panel | Yes, bundled |

### Pricing norms

- Dominant model: per-student, roughly $2–$15/student/month (some vendors quote per-year instead — terminology is inconsistent across the market, worth being explicit in our own pricing page).
- Small schools: a few hundred dollars/year at the low end. Mid-size schools: commonly $3,000–$20,000/year all-in (license + implementation + training + support).
- Hidden costs called out repeatedly in reviews: data migration, customization, annual price increases.

### Gaps / opportunities relevant to our plan

1. **Bundled website is a real differentiator, not a novelty.** The established "serious" players (PowerSchool, Alma, Gradelink, ManageBac, Veracross) don't bundle a public website — Blackbaud sells it as a separate product. Only budget/marketplace SaaS products bundle it natively. Confirms Phase 5 was a genuine wedge, especially against the premium tier.
2. **Per-student pricing is the top complaint.** Hidden costs and complexity are called out across nearly every pricing-comparison source. A transparent flat/tiered price (§7's now-resolved pricing decision) is a real selling point against the norm, particularly for small schools who feel priced out.
3. **Small/single-campus schools are treated as an afterthought** by district-first products. Explicitly targeting small independent schools as the primary market (not enterprise districts) is a clearer wedge than competing head-on with PowerSchool/Infinite Campus.
4. **UX complaints are common**; Alma's "modern UX without enterprise bloat" is specifically called out as its differentiator. Next.js + shadcn/ui gave a real shot at this by keeping the dashboards deliberately simple.
5. **Data migration/onboarding friction is a recurring hidden cost.** Phase 6 onboarding needed CSV import for existing student/teacher rosters, not just a signup form — first impression matters for a school switching from spreadsheets or a competitor. (Landed in Phase 1 instead, once it became clear roster import was needed before onboarding even started.)
6. **Parent communication/visibility is a headline feature across nearly every competitor** (Gradelink and Alma both lead with family portals), more than the roadmap originally weighted it — see Appendix B below. Prompted reconsidering whether Parent portal should move earlier than Phase 7 (it stayed in Phase 7 — see §7's resolved note).

Sources: [Top 15 Best School Management Software 2026](https://www.softwaretestinghelp.com/best-school-management-software/), [15 best school management software 2026](https://www.guideflow.com/blog/school-management-software), [Blackbaud School Website System](https://www.blackbaud.com/products/school-website-cms), [eSchool SaaS](https://codecanyon.net/item/eschool-saas-school-management-system-with-student-parents-teacher-flutter-app-laravel-admin/49307764), [Mighty School Pro](https://codecanyon.net/item/mighty-school-pro-school-management-system-erp-multibranch-saas-all-in-one/57385565), [How Much Does School Management Software Cost in 2026](https://www.classe365.com/blog/how-much-does-school-management-software-cost-in-2026/), [OpenEduCat Buyer's Guide 2026](https://openeducat.org/articles/school-management-software-buyers-guide/), [SchoolCues pricing facts](https://www.schoolcues.com/blog/common-facts-about-school-management-software-pricing/)

## 10. Appendix B — User scenarios

*(Formerly `USER_SCENARIOS.md`. Informed by Appendix A above. Written as "As a [role], I want to [action], so that [outcome]" — grouped by persona, roughly in the order they hit the roadmap phases. This was the input for schema/UI design, not a spec.)*

### Prospective buyer (school decision-maker, pre-purchase)

- As a principal/administrator shopping for a system, I want clear, upfront pricing (not a hidden per-student model I have to request a quote for), so I can evaluate cost without a sales call.
- As a decision-maker, I want to see a demo or try a trial school, so I can judge the product before committing.
- As a decision-maker switching from spreadsheets or another product, I want to know my existing student/teacher data can be imported, so I don't have to re-enter everything by hand.

### Platform admin (the vendor)

- As the platform owner, I want to create a new school (tenant) and its first admin account, so I can onboard a paying customer.
- As the platform owner, I want to see each school's subscription/billing status at a glance, so I know who's paid and who's overdue.
- As the platform owner, I want to suspend a non-paying school's access without deleting their data, so there's a graceful path to reactivation instead of data loss.

### School admin (principal/registrar — primary day-to-day operator)

- As a school admin, I want to import my existing student/teacher/class roster from a spreadsheet, so I don't start from zero on day one.
- As a school admin, I want to set up classes, sections, subjects, and assign teachers for the term, so the school's structure is ready before teachers start using it.
- As a school admin, I want a dashboard summarizing attendance, grades, and fee collection across the whole school, so I can spot problems without digging through individual records.
- As a school admin, I want to edit and publish my school's public website (logo, colors, announcements, admissions info) myself, without needing a developer, so the site stays current.
- As a school admin, I want to define fee structures and see who has and hasn't paid, so I can follow up on outstanding balances.
- As a school admin, I want to know my own subscription is active and see my invoice history, so billing doesn't surprise me.

### Teacher

- As a teacher, I want to take daily attendance for my class quickly (ideally from my phone), so it doesn't eat into class time.
- As a teacher, I want to enter grades for an exam/assessment against my class roster, so report cards generate automatically instead of being compiled by hand.
- As a teacher, I want to see which of my students have poor attendance or falling grades, so I can flag it early.
- As a teacher, I want to post a class announcement, so parents and students see it without me emailing individually.

### Student

- As a student, I want to view my own attendance history, so I know where I stand.
- As a student, I want to view my grades and report card, so I don't have to wait for a printed copy.
- As a student, I want to see my family's fee/payment status, so I know if something's outstanding.

### Parent

- As a parent, I want to see my child's attendance, grades, and fee balance in one place, so I don't have to contact the school for status updates.
- As a parent, I want to be notified when my child is marked absent or a fee becomes due, so I find out immediately, not at the next report card.
- As a parent, I want to see school announcements and news, so I stay informed about school events without relying on paper notices.

### Open questions these scenarios raised

All four are resolved now — see the corresponding entries in §7 (parent portal timing, student fee visibility, CSV roster import, notification channel) for how each was actually settled.
