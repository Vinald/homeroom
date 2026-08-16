# School Management System — Project Plan

## 1. Overview

- **Scope:** Single school (not multi-tenant SaaS).
- **Builder:** Solo, casual pace — no hard deadline.
- **MVP goal:** Students, classes & attendance + grades/report cards + fees/payments, all in v1.
- **Recommended stack:** Next.js (App Router, TypeScript) + Supabase (Postgres, Auth, Storage), Tailwind + shadcn/ui, deployed on Vercel.
  - Why: single codebase for frontend + backend, Postgres row-level security maps naturally onto role-based access (admin/teacher/student/parent), managed auth avoids building your own, and it's fast for a solo builder to iterate on.

## 2. Roles & access

| Role | Can do |
|---|---|
| Admin | Full CRUD on students, teachers, classes, fees; view all records/reports |
| Teacher | Manage attendance & grades for their assigned classes; view their students |
| Student | View own attendance, grades, report card, fee status |
| Parent *(phase 2, optional)* | View their child's attendance, grades, fee status |

Enforce this with Postgres Row-Level Security (RLS) policies per role rather than only in application code.

## 3. Core domain model (conceptual, not schema yet)

- **People:** users (auth identity), profiles (admin/teacher/student/parent), students, teachers
- **Academic structure:** academic_years, classes (e.g. "Grade 9"), sections (e.g. "9-A"), subjects, class_subject_teacher assignments
- **Enrollment:** which student is in which class/section for which academic year
- **Attendance:** daily attendance records per student per class session
- **Assessment:** exams/assessments, grade entries per student per subject per exam, computed report cards
- **Finance:** fee_structures (per class/term), invoices per student, payments against invoices

## 4. Roadmap (phased milestones)

### Phase 0 — Foundations
- Set up Next.js project, Supabase project, repo structure, env config
- Auth: admin/teacher/student login (email/password to start)
- Base layout, role-based routing/dashboards (empty shells)

### Phase 1 — People & academic structure
- Admin CRUD: students, teachers, classes, sections, subjects
- Enrollment: assign students to class/section per academic year
- Assign teachers to subjects/classes

### Phase 2 — Attendance
- Teacher: take daily attendance for their class
- Student: view own attendance history
- Admin: view/edit attendance, basic attendance reports (e.g. % present)

### Phase 3 — Grades & report cards
- Define exams/assessments per term
- Teacher: enter grades per student/subject/exam
- Generate report card view per student (and printable/exportable version)

### Phase 4 — Fees & payments
- Define fee structures per class/term
- Generate invoices per student
- Record payments, track outstanding balance
- Admin: fee collection reports

### Phase 5 — Polish & extras
- Dashboards with real summaries (attendance %, fee collection, grade averages)
- Notifications (e.g. absence alerts, fee due reminders) — email to start
- Parent portal (read-only view of their child's data)
- Data export (CSV/PDF report cards, fee receipts)

Each phase should end with something usable end-to-end (not just backend) — e.g. after Phase 2 you can actually run attendance for a real class, not just have the tables for it.

## 5. Non-functional considerations

- **Data integrity:** one academic year/class/section per student per term — avoid double-enrollment
- **Auditability:** who edited attendance/grades and when (simple updated_by/updated_at is enough for v1)
- **Backups:** rely on Supabase's managed Postgres backups; note the plan tier's retention
- **Privacy:** student data is sensitive — restrict admin-only fields (e.g. contact info) via RLS, not just UI hiding

## 6. Open decisions to revisit later

- Multiple academic years/history retention — how far back do we need old records visible?
- Parent portal: build in Phase 5 or skip entirely for v1?
- Notification channel: email only, or SMS too (adds cost/complexity)?
- Report card format/template — school-specific grading scale (letter grades vs percentages vs GPA)?

## 7. Next step

Once this plan is confirmed, the next session should scaffold Phase 0 (project setup + auth) — no schema or code changes should happen before that's explicitly kicked off.
