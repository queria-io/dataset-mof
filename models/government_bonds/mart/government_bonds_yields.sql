{{ config(alias='yields') }}

select * from {{ ref('stg_yields') }}
order by date, maturity_years
