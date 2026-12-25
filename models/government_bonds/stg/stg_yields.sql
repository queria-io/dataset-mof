{# 前の月までの CSV と当月の CSV に同じ日があるときは、当月の CSV の値を使う #}

select
    make_date(
        case left("基準日", 1) when 'S' then 1925 when 'H' then 1988 when 'R' then 2018 end
        + cast(split_part(substr("基準日", 2), '.', 1) as integer),
        cast(split_part("基準日", '.', 2) as integer),
        cast(split_part("基準日", '.', 3) as integer)
    ) as date,
    cast(rtrim("年限", '年') as integer) as maturity_years,
    cast(nullif("金利", '-') as double) as yield_percent,
    "取得元" as source_url
from {{ ref('raw_yields') }}
where "金利" <> '-'
qualify row_number() over (partition by "基準日", "年限" order by "取得元" like '%/jgbcm.csv' desc) = 1
