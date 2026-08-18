# Vxnald — Phase 3 Build Checklist

Grades & report cards, per `PLANNING.md`'s roadmap. Builds on Phase 0–2 (foundations, people & academic structure, attendance).

## Backend

- [x] `assessments` app scaffolded, added to `INSTALLED_APPS`
- [x] `Exam` model (tenant-scoped, unique name per academic year) and `Grade` model (tenant-scoped, unique per exam+student+subject, score cannot exceed max_score)
- [x] `GradePermission` — same shape as attendance's: admins full access; teachers read/write only for subjects they teach; students read-only, own grades only
- [x] `ExamViewSet` and `SubjectViewSet` use a new shared `core.SchoolStaffReadOnlyOrAdminWrite` permission — both are admin-authored but teachers need read access (to pick an exam/subject when entering grades)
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
- [x] **Verified end-to-end**: exam → section → subject selection, roster pre-fill from existing grades, editing and saving a score, confirmed the new value persisted via a separate curl check. See "What actually went wrong" below for the real bug this surfaced and fixed.

## What actually went wrong (and what didn't)

Initial browser testing of `/teacher/grades` looked like a UI bug — the Subject dropdown appeared to come up empty, and combined with real OS-level automated-click flakiness against this particular popup component, it read like sequential Select interactions were "forgetting" earlier choices. That send a long investigation down the wrong path (JWT expiry, Fast Refresh, an `onValueChange(null)` edge case) before the real cause turned up: **`SubjectViewSet` was still admin-only** (`IsSchoolAdminOrPlatformAdmin`, the `TenantScopedModelViewSet` default) — `GET /api/v1/subjects/` was returning a flat 403 for teachers the entire time, so the Subject dropdown had nothing to show no matter how correctly the frontend clicked through it. `ExamViewSet` had already been given the right admin-write/teacher-read permission; `SubjectViewSet` just got missed.

Fixed by giving `SubjectViewSet` the same `SchoolStaffReadOnlyOrAdminWrite` permission as `ExamViewSet`. Confirmed via curl (teacher: 200 on GET, 403 on POST; admin: both 200; student: 403) and then re-verified the full frontend flow — exam/section/subject selection, roster pre-fill, score edit, save, and an independent curl check confirming the new score actually persisted.

Two things from the detour were real and worth keeping regardless of not being the root cause:

1. **Automatic JWT refresh was missing entirely.** Access tokens expire after 5 minutes and `lib/api-client.ts` had no refresh logic. Added transparent refresh-on-401 (single retry, de-duped across concurrent requests). This was a known gap since Phase 0 that hadn't been closed yet.
2. **`components/ui/select.tsx`** now ignores a `null` value from `onValueChange` (base-ui's own type signature allows it for a dismissed-without-choosing popup) — harmless defensively, and one less edge case to wonder about later.

The lesson for next time: when a UI flow looks broken, check the network tab / actual response codes before chasing state-management theories — a plain 403 on one dependency's data fetch explained the whole thing.

## Notes / simplifications

- Same school-level (not subject-level) teacher scoping simplification as Phase 2 for the report-card lookup: any teacher can look up any student's report within their own school; writing grades is still locked to subjects they actually teach.
- `/grades/bulk/` doesn't validate that a submitted student is enrolled in the target section, mirroring the same simplification already accepted for `/attendance/bulk/`.
