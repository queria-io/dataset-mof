-- 部門別の「各部門計」は、月次の対外証券投資と一致する
select month, security_type, by_investor.net_acquisitions, monthly.net_acquisitions as monthly_net
from {{ ref('portfolio_investment_monthly_transactions_by_investor') }} as by_investor
full join (
    select * from {{ ref('portfolio_investment_monthly_transactions') }} where direction = '対外証券投資'
) as monthly using (month, security_type)
where coalesce(by_investor.investor, '各部門計') = '各部門計'
    and by_investor.net_acquisitions is distinct from monthly.net_acquisitions
