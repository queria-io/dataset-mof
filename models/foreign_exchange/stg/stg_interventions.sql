select
    make_date(
        cast("年" as integer),
        cast(regexp_extract(nfc_normalize("月"), '[0-9]+') as integer),
        cast(regexp_extract("日", '[0-9]+') as integer)
    ) as date,
    regexp_extract("売買通貨", '([^・]+)買い', 1) as currency_bought,
    regexp_extract("売買通貨", '([^・]+)売り', 1) as currency_sold,
    {{ amount('"金額"') }} as amount,
    "取得元" as source_url
from {{ ref('raw_interventions') }}
