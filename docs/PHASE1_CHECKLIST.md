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

- [ ] Not started — school admin still only has the empty dashboard shell from Phase 0. Wiring `/school-admin` up to these endpoints (student/teacher/class management UI) is the next piece of Phase 1.

## Bug caught and fixed during this phase

- `StudentSerializer`/`TeacherSerializer` originally exposed the underlying `User.id` as `id`, but every other model (`Enrollment.student`, `ClassSubjectTeacher.teacher`) references the *profile's* pk (`StudentProfile.id`/`TeacherProfile.id`), not the user's. Fixed before it propagated: `id` is now the profile pk, `user_id` is separate.
- Duplicate email on student/teacher create (or CSV import) wasn't validated at the serializer level, so it hit a raw Postgres `IntegrityError` and returned an unhandled 500. Added `validate_email` (checks `User` uniqueness up front) and wrapped each CSV row's save in its own `transaction.atomic()` savepoint so one bad row can't poison the rest of the batch.
