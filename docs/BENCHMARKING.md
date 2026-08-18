# Vxnald — Competitive Benchmark

Researched 2026-08-16. Snapshot of the market, not exhaustive — revisit before pricing/launch decisions.

## Competitor table

| Product | Target market | Standout features | Website/CMS bundled with core SIS? |
|---|---|---|---|
| PowerSchool SIS | Large US K-12 districts | Deep SIS depth, compliance/state reporting, district-scale analytics | No |
| Infinite Campus | Large US K-12 districts | State reporting compliance, parent portal | No |
| Gradelink | Small–mid private/charter/faith-based K-12 | All-in-one grading, attendance, admissions, billing, communication; high satisfaction | No |
| Alma | Mid-size K-12, modern UX focus | Clean dashboards, integrates with Google Classroom/Canvas | No |
| ManageBac / Veracross | International/IB schools | Curriculum planning, admissions/advancement | No (Veracross sells site tools via partners) |
| Fedena | Emerging markets (Asia/Africa), modular | Modular add-ons, ERP-style, affordable | Partial, via add-on |
| OpenEduCat | Budget-conscious schools/colleges, open-source | Odoo-based, free/open core, extensible | No |
| Blackbaud School Website System | US private/independent schools | Dedicated CMS specifically for school websites, ties into Blackbaud SIS | Yes, but sold as a **separate** product |
| eSchool SaaS / Mighty School Pro / Exattosoft | Budget multi-branch SaaS (marketplace products, emerging markets) | Multi-branch, website builder/CMS genuinely bundled into the core admin panel | Yes, bundled |

## Pricing norms

- Dominant model: per-student, roughly $2–$15/student/month (some vendors quote per-year instead — terminology is inconsistent across the market, worth being explicit in our own pricing page).
- Small schools: a few hundred dollars/year at the low end. Mid-size schools: commonly $3,000–$20,000/year all-in (license + implementation + training + support).
- Hidden costs called out repeatedly in reviews: data migration, customization, annual price increases.

## Gaps / opportunities relevant to our plan

1. **Bundled website is a real differentiator, not a novelty.** The established "serious" players (PowerSchool, Alma, Gradelink, ManageBac, Veracross) don't bundle a public website — Blackbaud sells it as a separate product. Only budget/marketplace SaaS products bundle it natively. Confirms Phase 5 is a genuine wedge, especially against the premium tier.
2. **Per-student pricing is the top complaint.** Hidden costs and complexity are called out across nearly every pricing-comparison source. A transparent flat/tiered price (already an open decision in `PLANNING.md`) is a real selling point against the norm, particularly for small schools who feel priced out.
3. **Small/single-campus schools are treated as an afterthought** by district-first products. Explicitly targeting small independent schools as the primary market (not enterprise districts) is a clearer wedge than competing head-on with PowerSchool/Infinite Campus.
4. **UX complaints are common**; Alma's "modern UX without enterprise bloat" is specifically called out as its differentiator. Next.js + shadcn/ui gives a real shot at this if the dashboards stay deliberately simple.
5. **Data migration/onboarding friction is a recurring hidden cost.** Phase 6 onboarding should include CSV import for existing student/teacher rosters, not just a signup form — first impression matters for a school switching from spreadsheets or a competitor.
6. **Parent communication/visibility is a headline feature across nearly every competitor** (Gradelink and Alma both lead with family portals), more than our current roadmap weights it — see `USER_SCENARIOS.md` and the note in `PLANNING.md`'s open decisions. Worth reconsidering whether Parent portal should move earlier than Phase 7.

Sources: [Top 15 Best School Management Software 2026](https://www.softwaretestinghelp.com/best-school-management-software/), [15 best school management software 2026](https://www.guideflow.com/blog/school-management-software), [Blackbaud School Website System](https://www.blackbaud.com/products/school-website-cms), [eSchool SaaS](https://codecanyon.net/item/eschool-saas-school-management-system-with-student-parents-teacher-flutter-app-laravel-admin/49307764), [Mighty School Pro](https://codecanyon.net/item/mighty-school-pro-school-management-system-erp-multibranch-saas-all-in-one/57385565), [How Much Does School Management Software Cost in 2026](https://www.classe365.com/blog/how-much-does-school-management-software-cost-in-2026/), [OpenEduCat Buyer's Guide 2026](https://openeducat.org/articles/school-management-software-buyers-guide/), [SchoolCues pricing facts](https://www.schoolcues.com/blog/common-facts-about-school-management-software-pricing/)
