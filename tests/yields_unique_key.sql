select date, maturity_years
from {{ ref('government_bonds_yields') }}
group by all
having count(*) > 1 or date is null
