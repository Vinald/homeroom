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
- No frontend UI yet for `MediaItem` (the photo gallery model/API exists and was verified via curl, but there's no upload form or gallery display built). Small, self-contained gap — add when a school actually wants a gallery, rather than building it speculatively now.
- Site settings and page/announcement forms use plain text fields for content (no rich text editor). Fine for MVP; revisit if schools want real formatting.
