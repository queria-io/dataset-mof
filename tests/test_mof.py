import pytest

from pipelines import mof

HEADER = [
    ["", *(["株式 ・投資ファンド持分", "", "", "中 長 期 債", "", "", "小計", "短 期 債", "", "", "合計"] * 2)],
    ["", *(["取得", "処分", "ネット", "取得", "処分", "ネット", "ネット", "取得", "処分", "ネット", "ネット"] * 2)],
]


def test_yields():
    rows = [["国債金利情報", "", ""], ["基準日", "1年", "2年"], ["S49.9.24", "10.327", "-"], ["", "", ""]]
    assert list(mof.yields(rows)) == [
        {"基準日": "S49.9.24", "年限": "1年", "金利": "10.327"},
        {"基準日": "S49.9.24", "年限": "2年", "金利": "-"},
    ]


def test_interventions_fill_year_and_month():
    rows = [
        ["平成3年", "5月", "13日", "1991", "May", "13", "139", "米ドル売り・日本円買い"],
        ["", "6月", "10日", "", "Jun", "10", "211", "米ドル売り・日本円買い"],
        ["", "", "13日", "", "", "13", "213", "米ドル売り・日本円買い"],
        ["平成3年4～6月期計", "", "", "April - June 1991", "", "", "563", ""],
    ]
    assert [(row["年"], row["月"], row["日"]) for row in mof.interventions(rows)] == [
        ("1991", "5月", "13日"), ("1991", "6月", "10日"), ("1991", "6月", "13日"),
    ]  # fmt: skip


def test_weekly_securities():
    rows = [*HEADER, ["2005．1．2～ 1．8", *map(str, range(22))]]
    values = list(mof.securities(mof.week, 1)(rows))
    assert {value["期間"] for value in values} == {"2005.1.2~1.8"}
    assert [value["金額"] for value in values if value["取得処分"] == "ネット"] == ["2", "5", "9", "13", "16", "20"]


def test_changed_header_stops():
    rows = [HEADER[0], ["", *reversed(HEADER[1][1:])], ["2005．1．2～ 1．8", *map(str, range(22))]]
    with pytest.raises(ValueError, match="見出し"):
        list(mof.securities(mof.week, 1)(rows))


def test_monthly_skips_totals():
    header = [["", "", *row] for row in HEADER]
    values = [str(i) for i in range(22)]
    rows = [*header, ["2005", "１月", "Jan", *values], ["(平成17年)", "２月", "Feb", *values], ["2005年(1月～12月） 2005CY", "", "", *values]]
    assert {value["期間"] for value in mof.securities(mof.month, 3)(rows)} == {"2005 Jan", "2005 Feb"}
