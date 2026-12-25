{{ config(alias='ten_day_transactions') }}

{{ pivot_flows(ref('stg_securities_ten_day'), ['start_date', 'end_date', 'direction', 'security_type']) }}
order by start_date, direction, security_type
