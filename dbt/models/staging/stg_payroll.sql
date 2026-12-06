with agency_lookup as (
    select
        payroll_number,
        arg_max(trim(agency_name), cast(fiscal_year as integer)) as latest_agency_name
    from {{ source('raw', 'raw_payroll') }}
    where agency_name is not null
    group by payroll_number
),

cleaned as (
    select
        md5(concat_ws('|', coalesce(raw.payroll_number, ''), 
        coalesce(raw.last_name, ''), 
        coalesce(raw.first_name, ''), 
        coalesce(raw.mid_init, ''), 
        coalesce(raw.agency_start_date, ''))) as person_key,
        cast(raw.fiscal_year as integer) as fiscal_year,
        coalesce(agency_lookup.latest_agency_name, trim(raw.agency_name), 'UNKNOWN') as agency_name, 
        trim(raw.agency_name) as agency_name_reported,  -- NEW
        raw.agency_name is null as is_agency_name_inferred,  -- NEW
        coalesce(upper(trim(raw.work_location_borough)), 'UNKNOWN') as work_location_borough,
        coalesce(trim(raw.title_description), 'UNKNOWN') as title_description,
        trim(raw.leave_status_as_of_june_30) as leave_status_as_of_june_30,
        upper(trim(raw.pay_basis)) as pay_basis,
        cast(raw.base_salary as decimal(14, 2)) as base_salary,
        cast(raw.payroll_number as integer) as payroll_number,
        cast(raw.regular_hours as decimal(10, 2)) as regular_hours,
        cast(raw.ot_hours as decimal(10, 2)) as ot_hours,
        cast(raw.regular_gross_paid as decimal(14, 2)) as regular_gross_paid,
        cast(raw.total_ot_paid as decimal(14, 2)) as total_ot_paid,
        cast(raw.total_other_pay as decimal(14, 2)) as total_other_pay,
        cast(raw.agency_start_date as timestamp)::date as agency_start_date
    from {{ source('raw', 'raw_payroll') }} as raw
    left join agency_lookup  -- NEW
        on raw.payroll_number = agency_lookup.payroll_number
)

select
    *,
    regular_gross_paid + total_ot_paid + total_other_pay as total_pay,
    regular_gross_paid < 0 as is_negative_regular_pay
from cleaned