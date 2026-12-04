with cleaned as (select  
    md5(concat_ws('|', coalesce(payroll_number, ''), coalesce(last_name, ''), coalesce(first_name, ''), coalesce(mid_init, ''), coalesce(agency_start_date, ''))) as person_key,
    cast(fiscal_year as integer) as fiscal_year,
    coalesce(trim(agency_name), 'UNKNOWN') as agency_name,
    coalesce(upper(trim(work_location_borough)), 'UNKNOWN') as work_location_borough,
    coalesce(trim(title_description), 'UNKNOWN') as title_description,
    trim(leave_status_as_of_june_30) as leave_status_as_of_june_30,
    upper(trim(pay_basis)) as pay_basis,
    cast(base_salary as decimal(14, 2)) as base_salary,
    cast(payroll_number as integer) as payroll_number,
    cast(regular_hours as decimal(10, 2)) as regular_hours,
    cast(ot_hours  as decimal(10, 2)) as ot_hours,
    cast(regular_gross_paid as decimal(14, 2)) as regular_gross_paid,
    cast(total_ot_paid as decimal(14, 2)) as total_ot_paid,
    cast(total_other_pay as decimal(14, 2)) as total_other_pay,
    cast(agency_start_date as timestamp)::date as agency_start_date
from {{ source('raw', 'raw_payroll') }}
)

select *,
(regular_gross_paid + total_ot_paid + total_other_pay) as total_pay,
case when regular_gross_paid< 0 then True else False end as is_negative_regular_pay
from cleaned 