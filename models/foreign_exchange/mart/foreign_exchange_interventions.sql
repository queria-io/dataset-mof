{{ config(alias='interventions') }}

select * from {{ ref('stg_interventions') }}
order by date, currency_bought, currency_sold
