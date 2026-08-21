# Vxnald — User Manual

End-user documentation — how to actually use the system, by role. Built up incrementally as features ship; a section only exists here once the feature it describes is real and working. See `docs/BUILD_LOG.md` for the build history and `docs/PLANNING.md` for what's still to come.

## Logging in

All roles (platform admin, school admin, teacher, student, parent) sign in with an **email and password**.

- `POST /api/v1/auth/login/` with `{"email": "...", "password": "..."}` returns an `access` token and a `refresh` token.
- Send the `access` token on later requests as `Authorization: Bearer <access>`.
- `GET /api/v1/auth/me/` returns your own account: id, email, name, role, and which school you belong to (school admins/teachers/students/parents belong to exactly one school; the platform admin belongs to none, since they see across all schools).
- `POST /api/v1/auth/logout/` with `{"refresh": "..."}` invalidates that refresh token.
- Access tokens expire after 5 minutes; the frontend renews them automatically and transparently (via `POST /api/v1/auth/token/refresh/`) the moment a request 401s, so you shouldn't notice this happening during normal use.

A working login page exists at `/login` in the frontend, which redirects to a role-specific dashboard shell (e.g. `/school-admin`) on success.

### Signing up a new school

No account yet? Click **Set up your school** on `/login` (or go straight to `/signup`). Pick a plan (Starter/Growth/Enterprise — each a flat monthly price with a student-count cap, shown on the page), fill in your school's name/subdomain and your own name/email/password, and submit. This creates the school and your school_admin account together — you're immediately redirected to sign in (or, once real Stripe keys are configured on the backend, to a Stripe Checkout page first). See `POST /api/v1/signup/` if you'd rather script it.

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

Log in at `/login` — you land on `/platform-admin`, showing school/active/total-student stat tiles and a table of every school on the platform (plan, subscription status, student count, active/suspended).

- Click a school's name to open its detail page, where you can **manually reassign its plan** or **override its subscription status** (e.g. to comp an account or force-cancel one) — this is a direct database change, not a Stripe call, so it doesn't touch billing or proration.
- **Suspend**/**Activate** on the schools table toggles a school's `is_active` flag. Today this only hides the school's public website (`is_active=True` is required for `/site/<subdomain>` to resolve) — it does not yet block that school's users from logging in or using the app, so treat it as a soft flag rather than a hard kill switch until that gap is closed.

## School admin

Log in at `/login` — you land on `/school-admin`, a dashboard showing counts of students/teachers/classes/enrollments, plus overall attendance %, grade average, and fee collection % for the current academic year (or all-time if no year is marked current), each linking to its management page. Everything shown is scoped to your own school automatically.

- **`/school-admin/students`** — add a student (name, admission no.; email is optional) one at a time, or bulk-import via CSV (columns: `email,first_name,last_name,admission_no,date_of_birth,gender`; a bad row doesn't block the good ones — you'll see which rows failed and why). Leave the email blank and one is generated from the name automatically (e.g. `jane.doe@<your-school>.vxnald.local`, with a number appended if that name's already taken — `jane.doe2@...`). Adding a student shows a one-time temporary password — copy it and share it with them, it won't be shown again (there's no email delivery yet for account creation).
- **`/school-admin/teachers`** — same idea: add a teacher (name, phone; email optional/auto-generated the same way), get a one-time temporary password.
- **`/school-admin/classes`** — add academic years (e.g. "2026/2027"), add classes within a year (e.g. "Grade 9"), add sections within a class (e.g. "A").
- **`/school-admin/subjects`** — add subjects (name + short code).
- **`/school-admin/enrollments`** — enroll a student into a section for an academic year, and assign a teacher to a section's subject. Also lists everyone currently enrolled.
- **`/school-admin/attendance`** — pick a section, see each enrolled student's present-day count, total days, and attendance %. **Export CSV** downloads that table.
- **`/school-admin/exams`** — add an exam (academic year, name, term, start/end date). Do this before teachers try to enter grades for it — the exam has to exist first.
- **`/school-admin/fees`** — add a fee structure (academic year, amount, due date; leave class blank for a school-wide fee), then click **Generate invoices** on it to create one invoice per actively-enrolled student it applies to (safe to click again later — it only creates invoices for students who don't already have one). Below that, pick a fee structure to see who's paid, who hasn't, and record a payment right in the table for anyone not fully paid yet. **Export CSV** downloads the collection report; each paid/partially-paid student gets a **Download** button for their PDF receipt.
- **`/school-admin/website`** — edit your public school website: **Branding** (upload your school logo, pick a primary/secondary brand color — the primary color shows up as an accent on your site's header and buttons); site settings (tagline, contact email/phone, address, Facebook/Instagram links, a banner image); pages (About, Admissions, etc.); announcements; hero slides (photo + title + description, shown as a rotating banner on your homepage); staff (photo + name + title, shown as a directory grid); a photo gallery (image + caption + category). Pages/announcements/hero slides/staff/gallery each have a **Publish**/**Unpublish** toggle — nothing is visible to the public until you publish it — and every row (including branding-adjacent content) has a **Delete** button once you no longer need it. A **Messages** table shows every submission from your public site's contact form, each with its own **Delete** (replies happen over email, using the sender's address). Click **Preview public site** at the top to see it live.
- **`/school-admin/billing`** — read-only: your current plan, subscription status, price, student limit, and when the current billing period ends. To change plans, contact the platform admin for now (there's no self-serve upgrade/downgrade flow yet).

The same actions are available directly via the API if you'd rather script something (e.g. a larger CSV import) — all endpoints are under `/api/v1/`; the exact paths are called out throughout this manual and `BUILD_LOG.md`.

## Your school's public website

Every school gets a public website automatically — visible to anyone, no login needed. For now it's served at `/site/<your-school's-subdomain>` (e.g. `/site/greenwood`); moving this to a real subdomain like `greenwood.vxnald.com` is a deployment-time step, not something you configure per school. The homepage shows your school's name/logo/tagline, a rotating hero banner if you've published any hero slides (otherwise a plain tagline banner), a nav built from your published pages plus fixed **Gallery**/**Contact** links, your latest announcements, a staff directory grid if you've published any staff, and a footer with your contact info and social links. `/site/<slug>/gallery` shows your published photos; `/site/<slug>/contact` is a real contact form — a visitor's message is both emailed to your site's contact address and saved, so it always shows up in **Messages** on `/school-admin/website` even if the email itself doesn't land. Everything here is editable from `/school-admin/website` above.

## Teacher

Log in at `/login` — you land on `/teacher`, the attendance-taking page. **Grades** is the other tab in the nav.

**Attendance** (`/teacher`):
1. Pick one of your sections (only sections you're assigned to as homeroom or subject teacher show up) and a date.
2. The roster loads with everyone's status — pre-filled from that day's saved record if you (or another teacher for that section) already took attendance, otherwise defaulted to Present.
3. Change anyone's status via the dropdown (Present/Absent/Late/Excused), then **Save attendance**. Re-saving the same day edits it rather than creating a duplicate.

**Grades** (`/teacher/grades`):
1. Pick an exam, one of your sections, and a subject you teach for that section (you'll get an error if you pick a subject you don't actually teach there).
2. The roster loads with a score and remarks field per student, pre-filled if you've already entered grades for that exam+subject.
3. Enter scores (against the max score you set, 100 by default), optional remarks, then **Save grades**. Re-saving edits rather than duplicating.

## Student

Log in at `/login` — you land on `/student` (attendance rate + day-by-day history). **Report card** (`/student/grades`) shows your grades grouped by exam, each subject's score out of its max, with a **Download PDF** button. **Fees** (`/student/fees`) shows your invoices — amount due, amount paid, status, due date — with a **Download** button for a PDF receipt on any invoice you've made at least one payment against.

## Parent

Log in at `/login` — you land on `/parent` (your child's attendance rate + day-by-day history). If you have more than one child linked to your account, a **Child** dropdown appears at the top right of every tab — pick who you're looking at; it defaults to your first child on each page. **Report card** (`/parent/grades`, with a **Download PDF** button) and **Fees** (`/parent/fees`, with a per-invoice **Download** receipt button) work the same as the student versions above, but for whichever child is selected. **Announcements** (`/parent/announcements`) shows your school's published news. Everything is read-only and scoped to your own children — you can't see or affect another family's records. If your account isn't showing the children you expect, contact your school admin — linking a parent to a student isn't self-serve yet, it's done from the backend.

You'll also get an email whenever your child is marked absent (sent to every parent linked to that student), and a reminder email when a fee becomes due or is overdue. In local development with no real mail server configured, these land in the backend's console log rather than an inbox — see **Notifications** below.

## Notifications

Two kinds of email exist so far, both sent from the backend, addressed to every parent linked to a student:

- **Absence alerts** — sent automatically the moment a teacher (or admin) marks a student absent, whether through the single-record endpoint or a bulk attendance save. Re-saving the same day's record as absent again re-sends the email (there's no "already notified" tracking yet).
- **Fee-due reminders** — not automatic yet, since nothing "happens" when an invoice's due date approaches. Run `docker compose exec backend python manage.py send_fee_due_reminders` (add `--days-ahead 14` etc. to change the lookahead window, default 7) to email every parent with an unpaid or partially-paid invoice due soon or already overdue. Run it by hand, or point an external cron at it — there's no built-in scheduler yet.

By default (no `EMAIL_HOST` set in `backend/.env`), mail isn't actually delivered anywhere — it's printed to the backend container's log (`docker compose logs backend`), which is enough to verify these features locally without a real mailbox. To send real email, set `EMAIL_HOST`/`EMAIL_PORT`/`EMAIL_HOST_USER`/`EMAIL_HOST_PASSWORD`/`EMAIL_USE_TLS`/`DEFAULT_FROM_EMAIL` in `backend/.env` — see `.env.example`.
