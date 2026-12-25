-- 億円への四捨五入のため差がある。部門の合計は四捨五入した内訳から作られていて、差は 4 まで
{% for model in ['weekly_transactions', 'ten_day_transactions', 'monthly_transactions', 'monthly_transactions_by_investor'] %}
select '{{ model }}' as model, security_type, acquisitions, dispositions, net_acquisitions
from {{ ref('portfolio_investment_' ~ model) }}
where abs(acquisitions - dispositions - net_acquisitions) > {{ 4 if model.endswith("investor") else 1 }} or net_acquisitions is null
{{ 'union all' if not loop.last }}
{% endfor %}
