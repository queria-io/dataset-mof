{# 期間は「2005.1.2~1.8」。年をまたぐ週だけ、終わりの日にも年が書かれている #}

select
    cast(strptime(split_part("期間", '~', 1), '%Y.%m.%d') as date) as start_date,
    cast(strptime(
        if(split_part("期間", '~', 2) like '%.%.%', '', split_part("期間", '.', 1) || '.') || split_part("期間", '~', 2),
        '%Y.%m.%d'
    ) as date) as end_date,
    "対外対内" as direction,
    "証券の種類" as security_type,
    "取得処分" as flow,
    {{ amount('"金額"') }} as amount,
    "取得元" as source_url
from {{ ref('raw_securities_weekly') }}
