{# 期間は「2005 21-31 Jan」 #}

select
    cast(strptime(regexp_replace("期間", '-[0-9]+', ''), '%Y %d %b') as date) as start_date,
    -- 下旬は月の終わりまで。うるう年の 2 月に「21-28」と書かれている年がある
    if(day(start_date) = 21, last_day(start_date), start_date + 9) as end_date,
    "対外対内" as direction,
    "証券の種類" as security_type,
    "取得処分" as flow,
    {{ amount('"金額"') }} as amount,
    "取得元" as source_url
from {{ ref('raw_securities_ten_day') }}
