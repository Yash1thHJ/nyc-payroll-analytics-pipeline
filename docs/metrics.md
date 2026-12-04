# Metric Definitions

> Every metric shown in a report must be defined here first (CLAUDE.md, section 8).
> All metrics come from the dbt marts, which are built from `stg_payroll`.

## Grain reminder
`stg_payroll` has **one row per pay record**: a person's earnings under one
agency, title, pay basis and work location in one fiscal year.
One person can have several pay records in the same year.

## Metrics

| Metric | Definition | Source |
|---|---|---|
| **Pay records** | Number of rows (pay records) | `count(*)` |
| **Headcount** | Number of distinct people paid during the fiscal year | `count(distinct person_key)` |
| **Total pay** | Regular gross paid + total overtime paid + total other pay | `sum(total_pay)` |
| **Total regular pay** | Sum of regular gross paid (can include negative adjustments) | `sum(regular_gross_paid)` |
| **Total overtime paid** | Sum of overtime pay | `sum(total_ot_paid)` |
| **Total overtime hours** | Sum of overtime hours worked | `sum(ot_hours)` |
| **Overtime per employee** | Total overtime paid ÷ headcount | `mart_agency_year` |
| **Average total pay per employee** | Total pay ÷ headcount | `mart_pay_basis_year` |

## Rules for using these metrics

1. **Headcount is not additive.** A person with records in two agencies or two pay
   bases is counted once in each group. Never add headcounts across groups; use
   `count(distinct person_key)` on the combined data instead.
   *Example (FY2025): pay-basis headcounts sum to 549,611, but distinct people = 547,371.*
2. **Pay records and money sums are additive** across groups and years.
3. **Headcount = paid during the year**, not "active on June 30". A June 30 snapshot
   would use `leave_status_as_of_june_30 = 'ACTIVE'` and must be labelled as such.
4. **Don't average `base_salary` across pay bases.** It is an annual salary, a daily rate
   or an hourly rate depending on `pay_basis`.
5. **Negative regular pay is kept** (payroll adjustments). It is included in totals and
   flagged by `is_negative_regular_pay`; exclude it from "typical salary" statistics.
6. **Borough metrics start at FY2015.** FY2014 has no borough recorded.
7. **Descriptive only.** These metrics describe what happened; they do not explain why.