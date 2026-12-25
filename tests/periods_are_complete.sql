-- 週は 7 日ずつ、旬は 10 日か月の終わりまでで、すき間なく並ぶ
{% for model in ['weekly_transactions', 'ten_day_transactions'] %}
select '{{ model }}' as model, start_date, end_date
from (select distinct start_date, end_date from {{ ref('portfolio_investment_' ~ model) }})
qualify start_date <> lag(end_date) over (order by start_date) + 1 or end_date < start_date
{{ 'union all' if not loop.last }}
{% endfor %}
