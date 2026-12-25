{# 取得・処分・ネットの行を、1 行の 3 つの列にまとめる。値の無い（-）行は落とす #}
{% macro pivot_flows(relation, keys) -%}
select
    {{ keys | join(', ') }},
    max(amount) filter (flow = '取得') as acquisitions,
    max(amount) filter (flow = '処分') as dispositions,
    max(amount) filter (flow = 'ネット') as net_acquisitions,
    source_url
from {{ relation }}
where amount is not null
group by {{ keys | join(', ') }}, source_url
{%- endmacro %}

{# 桁区切りのある数。値が無いことを表す - は NULL #}
{% macro amount(column) -%}
cast(replace(nullif(trim({{ column }}), '-'), ',', '') as bigint)
{%- endmacro %}

{# 「2005 Jan」の形の年月を、月の初日にする #}
{% macro month_start(column) -%}
cast(strptime({{ column }}, '%Y %b') as date)
{%- endmacro %}
