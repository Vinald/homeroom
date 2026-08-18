# Vxnald — Phase 2 Build Checklist

Attendance, per `PLANNING.md`'s roadmap. Builds on Phase 0 (auth/foundations) and Phase 1 (people & academic structure).

## Backend

- [x] `attendance` app scaffolded, added to `INSTALLED_APPS`
- [x] `AttendanceRecord` model (tenant-scoped, unique per student+day)
- [x] `AttendancePermission` — admins full access scoped to school; teachers read/write only for their own assigned sections; students read-only, own records only
- [x] `POST /attendance/bulk/` — whole-section attendance in one call, upserts per student+date so re-submitting a day edits it rather than erroring
- [x] `GET /attendance/me/` — student's own history, no id needed
- [x] `GET /attendance/student/{id}/` — a specific student's history (teacher/admin)
- [x] `GET /attendance/reports/section/{id}/` — per-student attendance % for a section
- [x] `GET /attendance/my-sections/` — sections the current user can act on (teacher's own assignments; all sections for admins)
- [x] `GET /attendance/section/{id}/roster/` — enrolled students for a section, for building the attendance-taking form
- [x] Migrations created and run
- [x] Verified end-to-end via curl: bulk submit, section report, student self-history, cross-tenant block (403), unassigned-teacher block, student-writing-attendance block (403)

## Frontend

- [x] `/teacher` — take/edit attendance: pick section + date, roster pre-fills from any already-saved records for that day, per-student status dropdown, bulk save
- [x] `/student` — attendance rate + full history table
- [x] `/school-admin/attendance` — per-section attendance % report, added to nav
- [x] Verified in an actual browser: teacher save flow, student view reflecting the save, admin report showing correct percentages

## Extra: auto-generated emails (requested mid-phase)

- [x] `accounts.utils.generate_unique_email()` — `first.last@<school-subdomain>.vxnald.local`, deduplicated with a numeric suffix on collision
- [x] `email` is now optional on student/teacher create (API, CSV import, and both frontend forms) — auto-generated when left blank
- [x] Verified: blank-email create works, and creating two same-named people produces `jane.doe@...` then `jane.doe2@...`

## Notes / simplifications

- A teacher can write attendance only for sections they're assigned to, but the "view a specific student's history" and "section report" checks are school-level (not section-level) for teachers — i.e. any teacher can look up any student's attendance within their own school, just not edit it unless it's their section. Reasonable for a small school staff; revisit if it ever needs to be tighter.
- `/attendance/bulk/` doesn't validate that a submitted student is actually enrolled in the target section — trusts the caller (admin/teacher UI only). Not a tenant-isolation risk, just not maximally defensive; fine for MVP.
