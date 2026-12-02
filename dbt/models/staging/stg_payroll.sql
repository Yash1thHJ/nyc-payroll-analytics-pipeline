select
    cast(fiscal_year as integer)                         as fiscal_year,
    coalesce(trim(agency_name), 'UNKNOWN')               as agency_name,
    coalesce(upper(trim(work_location_borough)), 'UNKNOWN') as work_location_borough,
    trim(title_description)                              as title_description,
    trim(leave_status_as_of_june_30)                     as leave_status_as_of_june_30,
    upper(trim(pay_basis))                               as pay_basis,
    cast(base_salary as decimal(14, 2))                  as base_salary
from {{ source('raw', 'raw_payroll') }}