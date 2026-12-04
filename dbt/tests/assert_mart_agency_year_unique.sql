-- Fails (returns rows) if any fiscal_year + agency_name pair appears more than once
select
    fiscal_year,
    agency_name,
    count(*) as row_count
from {{ ref('mart_agency_year') }}
group by fiscal_year, agency_name
having count(*) > 1