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

*(Coming with Phase 1 — student/teacher/class management isn't built yet.)*

## Teacher

*(Coming with Phase 2 — attendance isn't built yet.)*

## Student

*(Coming with Phase 2/3 — nothing to view yet.)*

## Parent

*(Coming with Phase 7, or earlier per the open decision in `PLANNING.md`.)*
