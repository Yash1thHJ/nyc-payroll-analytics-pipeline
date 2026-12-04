-- Fails (returns a row) if staging lost or added rows compared to raw
with raw_count as (
    select count(*) as n from {{ source('raw', 'raw_payroll') }}
),

stg_count as (
    select count(*) as n from {{ ref('stg_payroll') }}
)

select
    raw_count.n as raw_rows,
    stg_count.n as stg_rows
from raw_count, stg_count
where raw_count.n <> stg_count.n