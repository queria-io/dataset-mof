select
    {{ month_start('"期間"') }} as month,
    "対外対内" as direction,
    "証券の種類" as security_type,
    "取得処分" as flow,
    {{ amount('"金額"') }} as amount,
    "取得元" as source_url
from {{ ref('raw_securities_monthly') }}
