# Vxnald — Phase 3 Build Checklist

Grades & report cards, per `PLANNING.md`'s roadmap. Builds on Phase 0–2 (foundations, people & academic structure, attendance).

## Backend

- [x] `assessments` app scaffolded, added to `INSTALLED_APPS`
- [x] `Exam` model (tenant-scoped, unique name per academic year) and `Grade` model (tenant-scoped, unique per exam+student+subject, score cannot exceed max_score)
- [x] `GradePermission` — same shape as attendance's: admins full access; teachers read/write only for subjects they teach; students read-only, own grades only
- [x] `ExamViewSet` uses a new shared `core.SchoolStaffReadOnlyOrAdminWrite` permission — exams are admin-authored but teachers need to read the list to enter grades against one
- [x] `POST /grades/bulk/` — whole-section-subject-on-one-exam entry in one call, upserts per exam+student+subject
- [x] `GET /report-cards/me/` and `GET /report-cards/student/{id}/` — grades grouped by exam plus an attendance summary, computed on demand (confirms the "generate on demand, not cached PDF" open decision from `PLANNING.md`)
- [x] **Refactor**: pulled `teacher_section_ids()` and `section_roster()` out of `attendance` into `apps.academics.services` (assessments needed the exact same logic for its own roster-driven grade entry — two real consumers justified sharing it rather than a second copy). Moved the "my sections" / "section roster" endpoints from `/attendance/...` to shared `/my-sections/` and `/sections/{id}/roster/` in `academics`, backed by a new `SchoolStaffReadOnlyOrAdminWrite`-gated `MySectionsView`/`SectionRosterView`. Attendance and the frontend were both updated to the new URLs; nothing duplicated.
- [x] Migrations created and run
- [x] Verified end-to-end via curl: exam creation (admin-only, teacher correctly gets 403), bulk grade entry, a teacher blocked from grading a subject they don't teach (403), report card (admin/teacher/self all correct), a student blocked from another student's report card (403) and from writing grades (403)

## Frontend

- [x] `/school-admin/exams` — list/create exams (needed before teachers can select one to grade against)
- [x] `/teacher/grades` — pick exam + section + subject, roster pre-fills existing scores/remarks for that exam+subject, per-student score/remarks inputs, bulk save
- [x] `/student/grades` — report card view, grades grouped by exam
- [x] Nav updated for school_admin (Exams), teacher (Grades), student (Report card)
- [~] **Browser verification of the 3-field sequential-select flow was inconclusive** — see "What happened during testing" below. The backend is fully verified; the frontend code follows the exact same patterns as Phase 1/2's already-shipped, working pages (typed API layer, `errorMessage` helper, derived-state Select pattern). Recommend a quick manual smoke test of `/teacher/grades` the next time you're in the app, since automated verification couldn't close this out cleanly this session.

## What happened during testing (worth knowing before revisiting this)

While testing `/teacher/grades` in the browser, sequential Select interactions (Exam → Section → Subject) intermittently appeared to "forget" an earlier selection when a later Select was opened. This was investigated at length:

- Ruled out: `Select`'s `onValueChange` firing with `null`/`""` on dismiss (added a debug log — it never fired during a reset).
- Ruled out: the render-prop pattern on `SelectValue` (replaced it with a plain computed label everywhere in this page — no change).
- Ruled out: JWT expiry (a real bug, fixed anyway — see below — but reproduced even with a freshly-issued token).
- Ruled out: Next.js Fast Refresh remounting components after a file edit (confirmed via console timestamps that some reproductions happened with zero HMR/Fast Refresh activity in the window).
- Most damning data point: by the end of the session, even `/teacher`'s attendance page — shipped and verified working in Phase 2, untouched this session — stopped reliably registering Select clicks too. That points at session/environment degradation (a very long session with heavy concurrent `docker exec`/`curl` load) rather than a defect in either page's code.

Two real, worthwhile fixes came out of this investigation regardless of whether they were "the" cause:

1. **Automatic JWT refresh was missing entirely.** Access tokens expire after 5 minutes and `lib/api-client.ts` had no refresh logic — every request after expiry would 401 with no recovery, and any UI deriving a label from now-empty query data would look like it had "reset." Added transparent refresh-on-401 (single retry, de-duped across concurrent requests) in `lib/api-client.ts`. This was a known gap since Phase 0 (noted in `USER_MANUAL.md` at the time) that never got closed until it caused real confusion here.
2. **`components/ui/select.tsx`** now ignores a `null` value from `onValueChange` (base-ui's own type signature allows it for a dismissed-without-choosing popup) — harmless defensively even though it wasn't the reproducible cause here.

## Notes / simplifications

- Same school-level (not subject-level) teacher scoping simplification as Phase 2 for the report-card lookup: any teacher can look up any student's report within their own school; writing grades is still locked to subjects they actually teach.
- `/grades/bulk/` doesn't validate that a submitted student is enrolled in the target section, mirroring the same simplification already accepted for `/attendance/bulk/`.
