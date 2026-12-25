select
    {{ month_start('"期間"') }} as month,
    "部門" as investor,
    "上の部門" as parent_investor,
    "証券の種類" as security_type,
    "取得処分" as flow,
    {{ amount('"金額"') }} as amount,
    "取得元" as source_url
from {{ ref('raw_securities_by_investor') }}
