-- 旬の合計は月の値と一致する。億円への四捨五入のため、2 までの差がある
select monthly.month, ten_day.direction, ten_day.security_type, sum(ten_day.net_acquisitions) as ten_day_net, any_value(monthly.net_acquisitions) as monthly_net
from {{ ref('portfolio_investment_ten_day_transactions') }} as ten_day
join {{ ref('portfolio_investment_monthly_transactions') }} as monthly
    on date_trunc('month', ten_day.start_date) = monthly.month
    and ten_day.direction = monthly.direction
    and ten_day.security_type = monthly.security_type
group by monthly.month, ten_day.direction, ten_day.security_type
having abs(ten_day_net - monthly_net) > 2
