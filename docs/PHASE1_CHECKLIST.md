# Vxnald — Phase 1 Build Checklist

People & academic structure, per `PLANNING.md`'s roadmap. Builds on Phase 0 (see `PHASE0_CHECKLIST.md`, done).

## Backend

- [x] `academics` app scaffolded and added to `INSTALLED_APPS`
- [x] Models: `AcademicYear`, `SchoolClass`, `Section`, `Subject`, `ClassSubjectTeacher`, `Enrollment` — all tenant-scoped via `TenantScopedModel`
- [x] Shared tenant-scoping plumbing added to `core`: `IsSchoolAdminOrPlatformAdmin` permission + `TenantScopedModelViewSet` base (auto-filters by school, auto-sets school on create) — every future school-scoped app's viewsets should build on this rather than reimplementing scoping
- [x] `accounts.StudentSerializer`/`TeacherSerializer` (+ shared `_PersonSerializer` base) — create a `User` + profile pair together, return a one-time `temporary_password` on creation
- [x] Endpoints: `students/`, `teachers/`, `academic-years/`, `classes/`, `classes/{id}/sections/`, `sections/`, `sections/{id}/assign-teacher/`, `subjects/`, `enrollments/`, `class-subject-teachers/` — all under `/api/v1/`
- [x] `students/import/` CSV bulk import, per-row validation errors, doesn't fail the whole batch on one bad row
- [x] Migrations created and run
- [x] Verified end-to-end via curl: create academic year → class → section (nested) → subject → assign-teacher → enrollment; duplicate enrollment correctly rejected (409/400 via unique constraint); CSV import handles both success and duplicate-email rows
- [x] Verified tenant isolation: a school admin from one school gets an empty list (not another school's data) and a 404 (not a leak) when directly requesting another school's record by id
- [x] `seed_demo_data` extended to seed a full academic setup (academic year, class, section, subjects, teacher assignments, enrollments) for both demo schools

## Frontend

- [x] `lib/api/{types,students,teachers,academics}.ts` — typed API layer over the Phase 1 endpoints, plus an `errorMessage()` helper to render DRF validation errors
- [x] `/school-admin` — real dashboard: student/teacher/class/enrollment counts, linking to each management page
- [x] `/school-admin/students` — list, create (shows one-time temp password), CSV bulk import with per-row results
- [x] `/school-admin/teachers` — list, create (shows one-time temp password)
- [x] `/school-admin/classes` — academic years (list/create), classes (list/create), sections nested per class (list/create)
- [x] `/school-admin/subjects` — list, create
- [x] `/school-admin/enrollments` — enroll a student into a section/academic year; assign a teacher to a section's subject; list of current enrollments with names resolved
- [x] Role-aware nav added to the dashboard layout (school_admin sees links to all of the above)
- [x] Verified in an actual browser (not just curl): dashboard counts render, student create flow works end-to-end including the temp-password display, Select dropdowns populate and submit correctly

## Bugs caught and fixed during this phase

- `StudentSerializer`/`TeacherSerializer` originally exposed the underlying `User.id` as `id`, but every other model (`Enrollment.student`, `ClassSubjectTeacher.teacher`) references the *profile's* pk (`StudentProfile.id`/`TeacherProfile.id`), not the user's. Fixed before it propagated: `id` is now the profile pk, `user_id` is separate.
- Duplicate email on student/teacher create (or CSV import) wasn't validated at the serializer level, so it hit a raw Postgres `IntegrityError` and returned an unhandled 500. Added `validate_email` (checks `User` uniqueness up front) and wrapped each CSV row's save in its own `transaction.atomic()` savepoint so one bad row can't poison the rest of the batch.
- shadcn's `Select` (built on `@base-ui/react`, not Radix in this version) doesn't automatically show a selected item's label — `<SelectValue>` renders the raw string value unless given an explicit render function. Found this in the browser (the student picker showed "1" instead of the student's name), not from reading the code. Fixed by passing `<SelectValue>{(v) => labelFor(v)}</SelectValue>` everywhere a `Select` is used; worth remembering for every future `Select` in this codebase.
