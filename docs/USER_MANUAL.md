# Vxnald — User Manual

End-user documentation — how to actually use the system, by role. Built up incrementally as features ship; a section only exists here once the feature it describes is real and working. See `docs/BUILD_LOG.md` for the build history and `docs/PLANNING.md` for what's still to come.

## Logging in

All roles (platform admin, school admin, teacher, student, parent) sign in with an **email and password**.

- `POST /api/v1/auth/login/` with `{"email": "...", "password": "..."}` returns an `access` token and a `refresh` token.
- Send the `access` token on later requests as `Authorization: Bearer <access>`.
- `GET /api/v1/auth/me/` returns your own account: id, email, name, role, and which school you belong to (school admins/teachers/students/parents belong to exactly one school; the platform admin belongs to none, since they see across all schools).
- `POST /api/v1/auth/logout/` with `{"refresh": "..."}` invalidates that refresh token.
- Access tokens expire and are renewed via `POST /api/v1/auth/token/refresh/` with the refresh token — this isn't wired into a UI yet since there is no frontend built yet (backend/API only, so far).

A working login page exists at `/login` in the frontend, which redirects to a role-specific dashboard shell (e.g. `/school-admin`) on success.

### Demo accounts

For local development, run `docker compose exec backend python manage.py seed_demo_data` to create two demo schools (Greenwood High School, Riverside Academy) each with a school admin, teachers, students, and a parent linked to that school's students, plus one platform admin. Every seeded account uses the password `password123`. The command is safe to re-run — it skips anything that already exists.

| Role | Example email |
|---|---|
| Platform admin | `admin@example.com` |
| School admin | `admin@greenwood.edu` |
| Teacher | `teacher1@greenwood.edu` |
| Student | `student1@greenwood.edu` |
| Parent | `parent1@greenwood.edu` |

## Platform admin

*(Coming as Phase 0 continues and Phase 6 — school/tenant management is modeled but not yet exposed via an endpoint or UI.)*

## School admin

Log in at `/login` — you land on `/school-admin`, a dashboard showing counts of students/teachers/classes/enrollments, each linking to its management page. Everything shown is scoped to your own school automatically.

- **`/school-admin/students`** — add a student (email, name, admission no.) one at a time, or bulk-import via CSV (columns: `email,first_name,last_name,admission_no,date_of_birth,gender`; a bad row doesn't block the good ones — you'll see which rows failed and why). Adding a student shows a one-time temporary password — copy it and share it with them, it won't be shown again (there's no email delivery yet).
- **`/school-admin/teachers`** — same idea: add a teacher (email, name, phone), get a one-time temporary password.
- **`/school-admin/classes`** — add academic years (e.g. "2026/2027"), add classes within a year (e.g. "Grade 9"), add sections within a class (e.g. "A").
- **`/school-admin/subjects`** — add subjects (name + short code).
- **`/school-admin/enrollments`** — enroll a student into a section for an academic year, and assign a teacher to a section's subject. Also lists everyone currently enrolled.

The same actions are available directly via the API if you'd rather script something (e.g. a larger CSV import) — see `TECHNICAL_DESIGN.md` for the full endpoint list, all under `/api/v1/`.

## Teacher

*(Coming with Phase 2 — attendance isn't built yet.)*

## Student

*(Coming with Phase 2/3 — nothing to view yet.)*

## Parent

*(Coming with Phase 7, or earlier per the open decision in `PLANNING.md`.)*
