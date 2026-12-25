{{ config(alias='weekly_transactions') }}

{{ pivot_flows(ref('stg_securities_weekly'), ['start_date', 'end_date', 'direction', 'security_type']) }}
order by start_date, direction, security_type
