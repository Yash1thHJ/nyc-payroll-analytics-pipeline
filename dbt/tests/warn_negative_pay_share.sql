-- Warns (returns a row) if more than 1% of pay records have negative regular pay
{{ config(severity = 'warn') }}

with share as (
    select
        avg(case when is_negative_regular_pay then 1.0 else 0 end) as negative_share
    from {{ ref('stg_payroll') }}
)

select negative_share
from share
where negative_share > 0.01