select 
fiscal_year,
agency_name,
count(distinct person_key) as headcount,
count(*) as pay_records,
sum(total_pay) as total_pay,
sum(regular_gross_paid) as total_regular_pay,
sum(total_ot_paid) as total_ot_paid,
sum(ot_hours) as total_ot_hours,
round(sum(total_ot_paid)/count(distinct(person_key)), 2) as ot_per_employee
from {{ ref('stg_payroll') }}
group by fiscal_year, agency_name