select 
fiscal_year,
pay_basis,
count(distinct person_key) as headcount,
count(*) as pay_records,
sum(total_pay) as total_pay,
round(sum(total_pay)/count(distinct(person_key)), 2) as avg_total_pay_per_employee
from {{ ref('stg_payroll') }}
group by fiscal_year, pay_basis 