-- Fails (returns a row) if the mart's pay_records don't add up to the staging row count
with mart_total as (
    select sum(pay_records) as n from {{ ref('mart_agency_year') }}
),

stg_count as (
    select count(*) as n from {{ ref('stg_payroll') }}
)

select
    mart_total.n as mart_pay_records,
    stg_count.n as stg_rows
from mart_total, stg_count
where mart_total.n <> stg_count.n