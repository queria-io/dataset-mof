select *
from {{ ref('foreign_exchange_interventions') }}
where date is null or amount is null or currency_bought = '' or currency_sold = ''
