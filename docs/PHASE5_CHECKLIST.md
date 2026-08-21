# Vxnald — Phase 5 Build Checklist

Public school website, per `PLANNING.md`'s roadmap — the sales differentiator phase (see `BENCHMARKING.md` gap #1: bundling this with the core SIS is genuinely rare among serious competitors). Builds on Phase 0's tenancy model only, so it was always the phase most portable to pull earlier — landed here in normal roadmap order since Phases 0–4 turned it into a real product to pair it with.

## Backend

- [x] `website` app scaffolded, added to `INSTALLED_APPS`
- [x] `SiteSettings` (one per school, unique-constrained), `Page` (unique slug per school), `Announcement`, `MediaItem` — all tenant-scoped
- [x] `MEDIA_URL`/`MEDIA_ROOT` configured and served in dev (`DEBUG`-gated `static()` in `config/urls.py`) — this was actually a gap since Phase 0 (`School.logo` has used `ImageField` since Phase 0 but nothing ever served the files); surfaced now that `SiteSettings.banner_image`/`MediaItem.image` make uploads load-bearing for the first time
- [x] Authenticated management endpoints (`/website/settings/`, `/website/pages/`, `/website/announcements/`, `/website/media/`) — admin-only, same `IsSchoolAdminOrPlatformAdmin` pattern as classes/subjects; no teacher/student scenario needs to manage the site
- [x] `GET /website/settings/` auto-creates the row via `get_or_create` on first access — no separate "initialize my site" step for the admin
- [x] Public endpoints (`/public/{school_slug}/site|pages|pages/{slug}|announcements|media/`) — `AllowAny`, resolved by `School.subdomain`, 404 for an unknown/inactive school, unpublished pages/announcements correctly excluded
- [x] Migrations created and run
- [x] Verified end-to-end via curl: site settings get-or-create and patch, page/announcement creation, public site payload correct with no auth header at all, public pages list only shows published ones, requesting an unpublished page directly 404s, unknown subdomain 404s, teacher blocked (403) from the authenticated management endpoints, cross-tenant isolation on the admin endpoints (another school's admin sees an empty page list)

## Frontend

- [x] `/school-admin/website` — site settings form (tagline, contact info, address, two social links), pages (create + publish/unpublish toggle), announcements (create + publish/unpublish toggle), a "Preview public site" link built from the admin's own `school_subdomain` (added to `/auth/me/` — didn't exist before, needed for this to link correctly rather than to a hardcoded slug)
- [x] `/site/[slug]` — the actual public homepage: school name/logo/tagline, nav built from published pages, latest announcements, footer with contact info and social links
- [x] `/site/[slug]/[pageSlug]` — a published page's content
- [x] Nav updated for school_admin ("Website")
- [x] **Verified end-to-end in the browser** (JS-driven interactions, per the Phase 3 lesson): loaded the admin settings page and confirmed it showed data created via curl, published the "Admissions" page via the toggle button and confirmed the table updated, then loaded the actual public site at `/site/greenwood` and confirmed the nav, tagline, announcement, and footer all rendered correctly, and that clicking through to "About Us" loaded that page's real content.

## Notes / simplifications

- **Path-based public site for now, not real subdomains.** `schoolname.vxnald.com` routing needs a reverse proxy / wildcard DNS / possibly wildcard TLS at deploy time — genuinely a deployment concern, not an application one. The public API (`/public/{school_slug}/...`) is already subdomain-agnostic, so switching the frontend from `/site/{slug}` to actual subdomains later is a routing change only, not a rebuild. Tracked as the "Domains" open decision in `PLANNING.md`, now partially resolved: MVP ships path-based, subdomain routing is explicitly deferred to deployment.
- Site settings and page/announcement forms use plain text fields for content (no rich text editor). Fine for MVP; revisit if schools want real formatting.

## Post-Phase-5 enrichment (2026-08-21)

The gallery gap noted above, plus hero slides/staff directory/a working contact form, were added later — a separate reference site (a standalone single-school marketing site, not part of this repo) was used to gauge what a "full" school website offers, then reimplemented as per-school admin-configurable content rather than hardcoded, matching this app's existing CMS pattern:

- [x] `MediaItem` gained `is_published` (default `False`) — it had **no** publish gate before this; `PublicMediaView` returned every uploaded image immediately, unlike every other content type here. Fixed as a real bug, not just a missing feature.
- [x] New `HeroSlide` (image/title/description/order/publish) and `StaffMember` (name/title/photo/order/publish) models, admin CRUD (`/website/hero-slides/`, `/website/staff/`), and public read endpoints — same `TenantScopedModelViewSet`/`IsSchoolAdminOrPlatformAdmin`/`AllowAny` shapes as `Page`/`Announcement`.
- [x] New `ContactMessage` model — a public website visitor's submission is both **persisted** (so the school has a real inbox, unlike the reference site which only emails and loses the message if delivery fails) and emailed to the school's `contact_email` via `apps.core.notifications.notify_contact_message()`, following the exact `send_mail(..., fail_silently=True)` shape `notify_absence`/`notify_fee_due` already established in Phase 7. Admin inbox is read-only (`GET`/`DELETE` only — messages only ever arrive via the public endpoint).
- [x] `/school-admin/website` gained four more sections (Hero slides, Staff, Gallery, Messages) with image uploads via `FormData`, following the exact pattern the CSV student-import already used.
- [x] `/site/[slug]` now renders a real hero slider (`components/hero-slider.tsx` — plain `setInterval` crossfade, no carousel library) when published slides exist, falling back to the old static hero otherwise, plus a staff grid (photo or initials-fallback circle). New `/site/[slug]/gallery` (image grid) and `/site/[slug]/contact` (working form) pages, both linked from the nav.
- [x] Verified via curl: drafts correctly invisible on public endpoints until published, cross-tenant isolation on the new admin endpoints, contact-form validation (400 on bad input), and the notification email landing in the console log addressed to the right school.
- [x] Verified in the browser end-to-end: uploaded a hero slide/staff photo/gallery image through the real admin UI, published each, confirmed they rendered on the live public site, and submitted the real contact form — confirmed the success message, the email in `docker compose logs backend`, and the message appearing in the admin inbox.
- Deliberately did **not** port the reference site's hardcoded Vision/Mission/Core-Values/Annual-Theme section, enrollment stat counters, admissions subjects/requirements lists, or Google Maps embed — those are one-off content decisions the existing generic `Page` model already covers per school (a school admin writes them into an "About"/"Admissions" page). Not needing a dedicated model for content that varies per school is this app's actual advantage over a hardcoded reference site, not a gap to close.
- [x] **Follow-up fix**: the sub-page/gallery/contact pages each had their own minimal header (just a link home) instead of the homepage's full nav — a visitor who clicked into a page lost the ability to reach Gallery/Contact/other pages without going back home first. Extracted a shared `components/site-header.tsx`, now used by all four public site pages.
- [x] **Follow-up**: `seed_demo_data` never touched `apps.website` — added a `_seed_website()` step giving both demo schools site settings, pages, announcements, 4 hero slides, 6 staff members, and a 6-image gallery (placeholder JPEGs generated with Pillow), matching the reference site's own demo-content volume.
