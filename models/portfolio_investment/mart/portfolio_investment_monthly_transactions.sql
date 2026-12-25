{{ config(alias='monthly_transactions') }}

{{ pivot_flows(ref('stg_securities_monthly'), ['month', 'direction', 'security_type']) }}
order by month, direction, security_type
