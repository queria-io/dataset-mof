{{ config(alias='monthly_transactions_by_investor') }}

{{ pivot_flows(ref('stg_securities_by_investor'), ['month', 'investor', 'parent_investor', 'security_type']) }}
order by month, investor, security_type
