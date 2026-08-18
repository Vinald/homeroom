# Vxnald — Phase 6 Build Checklist

Tenant onboarding & platform billing, per `PLANNING.md`'s roadmap. Resolves two of the plan's open decisions: pricing model (flat tiered plans, not per-student — `BENCHMARKING.md` flags per-student pricing as the market's top complaint) and self-serve signup (fully self-serve, no admin-assisted step required).

## Backend

- [x] `billing` app scaffolded, added to `INSTALLED_APPS`
- [x] `Plan` (platform catalog, not tenant-scoped), `Subscription` (1:1 per school), `PlatformInvoice` — matches `TECHNICAL_DESIGN.md`'s model shapes
- [x] Three tiered plans seeded via data migration: Starter ($39/mo, 150 students), Growth ($99/mo, 500 students), Enterprise ($249/mo, unlimited)
- [x] `stripe` SDK added; `apps/billing/stripe_client.py` wraps the v1 namespace (customers, checkout sessions, subscription retrieval, product/price creation, webhook signature verification)
- [x] `STRIPE_SECRET_KEY` / `STRIPE_PUBLISHABLE_KEY` / `STRIPE_WEBHOOK_SECRET` / `FRONTEND_URL` settings, all env-driven, all blank by default
- [x] `POST /api/v1/signup/` — creates `School` + first `school_admin` User + `Subscription` in one transaction; if Stripe is configured *and* the chosen plan has a `stripe_price_id`, creates a Stripe customer + Checkout Session and returns `checkout_url`; otherwise activates the subscription directly (so local dev works with zero Stripe setup)
- [x] `POST /api/v1/billing/webhook/` — verifies the Stripe signature, handles `checkout.session.completed`, `customer.subscription.updated`/`deleted`, `invoice.paid`/`invoice.payment_failed`; syncs `Subscription.status`/`current_period_end` and records `PlatformInvoice` rows
- [x] `manage.py sync_stripe_plans` — one-command bootstrap that creates a Stripe Product+Price per `Plan` missing a `stripe_price_id`, once real keys are set
- [x] `GET /api/v1/plans/` — public, `AllowAny`, active plans only (powers the signup page's pricing table)
- [x] `GET /api/v1/subscription/` (own school) and `GET/PATCH /api/v1/schools/{id}/subscription/` (platform admin, any school — PATCH lets the platform admin manually reassign a plan or override status for comps/manual cancellation)
- [x] `apps/tenants` finally got its API (was a stub since Phase 0): `GET /api/v1/schools/` (list, with subscription status/plan/student count annotated), `GET /api/v1/schools/{id}/`, `POST /api/v1/schools/{id}/suspend|activate/` — all platform-admin-only via a new `IsPlatformAdmin` permission
- [x] Plan `student_limit` actually enforced: `apps/billing/services.enforce_student_limit()` is called from `StudentViewSet.perform_create` (single create) and the CSV import loop (per-row, so a partial import stops adding once the cap is hit rather than failing the whole file); a school with no subscription is left unrestricted rather than locked out
- [x] `seed_demo_data` attaches a real subscription to each demo school (Greenwood → Growth, Riverside → Starter) so the platform-admin dashboard has non-empty data out of the box
- [x] Migrations created and run
- [x] Verified end-to-end via curl + Django shell: plan list, signup with no Stripe keys configured (activates immediately, no checkout redirect), duplicate-subdomain signup correctly rejected, new admin can log in and see their subscription, platform admin can list all schools and suspend/activate one, plan-limit enforcement correctly blocks student creation past the cap and clears once the plan/limit is restored

## Frontend

- [x] `lib/api/billing.ts` (plans, signup, own/school subscription) and `lib/api/schools.ts` (platform-admin school list/detail/suspend/activate)
- [x] `/signup` — public plan picker (fetched from `/plans/`) + school & admin details form; posts to `/signup/`, redirects to Stripe Checkout if a `checkout_url` came back, otherwise straight to `/signup/success`
- [x] `/signup/success` — confirmation screen, links to `/login`
- [x] `/login` now links to `/signup` ("New school? Set up your school")
- [x] `/platform-admin` — replaced the Phase 0 empty shell with a real dashboard: school/active/total-student stat tiles, a table of every school (plan, subscription status, student count, active/suspended) with suspend/activate actions and a link into each school's detail page
- [x] `/platform-admin/schools/[id]` — subscription detail: change plan (dropdown, calls the `PATCH` endpoint immediately) and override status, shows student limit and current period end
- [x] `/school-admin/billing` — read-only view of the school's own plan, status, price, and student limit; added to the school-admin nav
- [x] Nav updated for `platform_admin` (didn't have an entry before this phase) and `school_admin` ("Billing")
- [x] **Verified end-to-end in the browser**: filled out `/signup` picking the Growth plan, landed on the success screen, signed in as the new school admin and confirmed `/school-admin/billing` showed the right plan; signed in as the platform admin and confirmed the new school appeared in `/platform-admin` with correct plan/status/student-count, opened its detail page and changed its plan via the dropdown (confirmed the student limit updated to reflect the new plan), then changed it back

## Notes / simplifications

- **Login isn't gated on subscription status, and `School.is_active` isn't a hard kill switch either.** A school admin can sign in regardless of whether their subscription is `active`, `incomplete`, or `past_due`. The platform admin's suspend/activate toggle sets `School.is_active`, but the only thing currently checked against it is the public website (`/public/{slug}/...` 404s for an inactive school) — a suspended school's users can still log in and use every authenticated endpoint. Treat suspend as a soft flag for now; making it actually block API access (e.g. in `TenantScopedModelViewSet`/`JWTAuthentication`) is the real next step if non-payment needs to lock a school out.
- **Real Stripe integration is code-complete but inert until keys are supplied.** With `STRIPE_SECRET_KEY` unset (the default), signup skips Stripe entirely and activates the subscription directly — this is what local dev exercises. To go live in test mode: set `STRIPE_SECRET_KEY`/`STRIPE_PUBLISHABLE_KEY`/`STRIPE_WEBHOOK_SECRET` in `backend/.env`, run `manage.py sync_stripe_plans` once to create the Stripe Products/Prices, and point a Stripe CLI webhook forward (or a real endpoint) at `/api/v1/billing/webhook/`.
- **No proration or plan-change billing logic.** The platform admin's plan/status override on a school's subscription is a direct DB write — it does not talk to Stripe to prorate or update the live subscription. Fine for comps/manual overrides now; a school-initiated self-serve plan change would need to actually call Stripe's subscription-update API.
- **`PlatformInvoice` is populated only by the webhook**, so it stays empty until a school goes through a real Stripe Checkout and Stripe fires `invoice.paid`. No UI was built to list these yet — add a "billing history" view under `/platform-admin/schools/[id]` when there's real invoice data to show.
