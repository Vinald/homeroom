# Vxnald — User Scenarios

Informed by `BENCHMARKING.md`. Written as "As a [role], I want to [action], so that [outcome]" — grouped by persona, roughly in the order they'd hit the roadmap phases. This is the input for later schema/UI design, not a spec yet.

## Prospective buyer (school decision-maker, pre-purchase)

- As a principal/administrator shopping for a system, I want clear, upfront pricing (not a hidden per-student model I have to request a quote for), so I can evaluate cost without a sales call.
- As a decision-maker, I want to see a demo or try a trial school, so I can judge the product before committing.
- As a decision-maker switching from spreadsheets or another product, I want to know my existing student/teacher data can be imported, so I don't have to re-enter everything by hand.

## Platform admin (you, the vendor)

- As the platform owner, I want to create a new school (tenant) and its first admin account, so I can onboard a paying customer.
- As the platform owner, I want to see each school's subscription/billing status at a glance, so I know who's paid and who's overdue.
- As the platform owner, I want to suspend a non-paying school's access without deleting their data, so there's a graceful path to reactivation instead of data loss.

## School admin (principal/registrar — primary day-to-day operator)

- As a school admin, I want to import my existing student/teacher/class roster from a spreadsheet, so I don't start from zero on day one.
- As a school admin, I want to set up classes, sections, subjects, and assign teachers for the term, so the school's structure is ready before teachers start using it.
- As a school admin, I want a dashboard summarizing attendance, grades, and fee collection across the whole school, so I can spot problems without digging through individual records.
- As a school admin, I want to edit and publish my school's public website (logo, colors, announcements, admissions info) myself, without needing a developer, so the site stays current.
- As a school admin, I want to define fee structures and see who has and hasn't paid, so I can follow up on outstanding balances.
- As a school admin, I want to know my own subscription is active and see my invoice history, so billing doesn't surprise me.

## Teacher

- As a teacher, I want to take daily attendance for my class quickly (ideally from my phone), so it doesn't eat into class time.
- As a teacher, I want to enter grades for an exam/assessment against my class roster, so report cards generate automatically instead of being compiled by hand.
- As a teacher, I want to see which of my students have poor attendance or falling grades, so I can flag it early.
- As a teacher, I want to post a class announcement, so parents and students see it without me emailing individually.

## Student

- As a student, I want to view my own attendance history, so I know where I stand.
- As a student, I want to view my grades and report card, so I don't have to wait for a printed copy.
- As a student, I want to see my family's fee/payment status, so I know if something's outstanding (visibility here may be parent-only — open decision).

## Parent

*(Benchmarking shows this is a headline feature for competitors, not an optional add-on — worth weighing whether this stays deferred to Phase 7 or moves earlier.)*

- As a parent, I want to see my child's attendance, grades, and fee balance in one place, so I don't have to contact the school for status updates.
- As a parent, I want to be notified when my child is marked absent or a fee becomes due, so I find out immediately, not at the next report card.
- As a parent, I want to see school announcements and news, so I stay informed about school events without relying on paper notices.

## Open questions this raises for `PLANNING.md`

1. Should Parent portal move earlier than Phase 7, given how central it is to competitors' pitch? (see `BENCHMARKING.md` gap #6)
2. Does the student role need fee visibility, or is that parent-only? Affects the finance module's permission design.
3. CSV import for roster data isn't currently scoped in any phase — likely belongs in Phase 1 (academic structure) or Phase 6 (onboarding); needs a home.
4. Notification delivery (absence/fee alerts to parents) touches the existing "notification channel" open decision in `PLANNING.md` — email vs. SMS matters more now given parent alerts are a named scenario, not just a nice-to-have.
