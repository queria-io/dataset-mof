"""財務省の時系列の CSV を取得し、1 行が 1 つの値の表にする。

どの CSV も Shift_JIS で、見出しが何段にも分かれ、年や月は変わった行にだけ書かれている。ここでは
年月と見出しを行ごとに補い、値は文字列のままにする。日付と数値への変換は dbt の stg で行う。
年と年度の合計の行は読まない。
"""

import csv
import io
import re
import time
import unicodedata
from collections.abc import Callable, Iterator
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from shared.fetch import fetch, replacing

SITE = "https://www.mof.go.jp/"
SECURITIES = f"{SITE}policy/international_policy/reference/itn_transactions_in_securities/"
USER_AGENT = "queria-dataset-mof (+https://queria.io/)"
# 続けて取得するときの間隔（秒）
INTERVAL = 1

Rows = list[list[str]]

FLOWS = ["取得", "処分", "ネット"]
SECURITY_TYPES = ["株式・投資ファンド持分", "中長期債", "短期債"]
# 対外（または対内）の 11 列。小計と合計はほかの列から計算できるので使わない
SECURITY_COLUMNS = [
    *((SECURITY_TYPES[0], flow) for flow in FLOWS),
    *((SECURITY_TYPES[1], flow) for flow in FLOWS),
    None,
    *((SECURITY_TYPES[2], flow) for flow in FLOWS),
    None,
]
DIRECTIONS = ["対外証券投資", "対内証券投資"]

# 投資家部門（上の区分、名前）。CSV の列の順で、それぞれに取得・処分・ネットの 3 列がある
INVESTORS = [
    (None, "各部門計"),
    ("各部門計", "公的部門"),
    ("公的部門", "中央銀行"),
    ("公的部門", "一般政府"),
    ("各部門計", "預金取扱機関"),
    ("預金取扱機関", "銀行等（銀行勘定）"),
    ("預金取扱機関", "信託銀行（銀行勘定）"),
    ("各部門計", "その他部門"),
    ("その他部門", "その他金融機関"),
    ("その他金融機関", "銀行等及び信託銀行（信託勘定）"),
    ("銀行等及び信託銀行（信託勘定）", "銀行等（信託勘定）"),
    ("銀行等及び信託銀行（信託勘定）", "信託銀行（信託勘定）"),
    ("その他金融機関", "金融商品取引業者"),
    ("その他金融機関", "生命保険会社"),
    ("その他金融機関", "損害保険会社"),
    ("その他金融機関", "投資信託委託会社等"),
    ("その他部門", "その他"),
]


def normalize(text: str) -> str:
    return re.sub(r"\s", "", unicodedata.normalize("NFKC", text))


def read_rows(content: bytes) -> Rows:
    return list(csv.reader(io.StringIO(content.decode("cp932"), newline="")))


def is_value(text: str) -> bool:
    return re.fullmatch(r"-?[\d,]+(\.\d+)?", text.strip()) is not None


def expect_labels(rows: Rows, labels: list[str | None], first: int) -> None:
    """値の行より上に、列ごとの見出しが想定の位置にあることを確かめる。"""
    header = rows[: next(i for i, row in enumerate(rows) if is_value(row[first]))]
    found = [{normalize(row[first + i]) for row in header if first + i < len(row)} for i in range(len(labels))]
    missing = [label for label, texts in zip(labels, found, strict=True) if label and normalize(label) not in texts]
    if missing:
        raise ValueError(f"見出しが想定と違う: {missing}")


def yields(rows: Rows) -> Iterator[dict]:
    """国債金利。1 列目が和暦の基準日、残りの列が年限。"""
    header = next(row for row in rows if row[0] == "基準日")
    for row in rows:
        if re.fullmatch(r"[SHR]\d+\.\d+\.\d+", row[0]):
            yield from ({"基準日": row[0], "年限": term, "金利": value} for term, value in zip(header[1:], row[1:], strict=True))


def interventions(rows: Rows) -> Iterator[dict]:
    """外国為替平衡操作。年と月は変わった行にだけ書かれている。四半期の合計の行には日が無い。"""
    year = month = ""
    for row in rows:
        era, new_month, day, western, *_ = (cell.strip() for cell in row)
        if "期計" in era or not re.fullmatch(r"\d+日", normalize(day)):
            continue
        year, month = western or year, new_month or month
        yield {"年": year, "月": month, "日": day, "金額": row[6], "売買通貨": row[7]}


def _security_values(row: list[str], first: int, starts: list[int]) -> Iterator[dict]:
    for direction, start in zip(DIRECTIONS, starts, strict=True):
        for i, column in enumerate(SECURITY_COLUMNS):
            if column:
                yield {"対外対内": direction, "証券の種類": column[0], "取得処分": column[1], "金額": row[first + start + i]}


def securities(label: Callable[[list[str], str], str | None], first: int) -> Callable[[Rows], Iterator[dict]]:
    """対外及び対内証券売買契約等の状況。label は行と年から期間の名前を作る。合計の行では None。"""

    def parse(rows: Rows) -> Iterator[dict]:
        expect_labels(rows, [column and column[1] for column in SECURITY_COLUMNS] * 2, first)
        types = [SECURITY_TYPES[0], None, None, SECURITY_TYPES[1], None, None, None, SECURITY_TYPES[2], None, None, None]
        expect_labels(rows, types * 2, first)
        year = ""
        for row in rows:
            if not is_value(row[first]):
                continue
            year = next(iter(re.findall(r"^\d{4}", normalize(row[0]))), year)
            if period := label(row, year):
                yield from ({"期間": period} | value for value in _security_values(row, first, [0, len(SECURITY_COLUMNS)]))

    return parse


def week(row: list[str], year: str) -> str:
    return normalize(row[0])


def ten_days(row: list[str], year: str) -> str | None:
    return f"{year} {row[2].strip()}" if row[1].strip() else None


def month(row: list[str], year: str) -> str | None:
    return f"{year} {row[2].strip()}" if row[1].strip() else None


def investors(rows: Rows) -> Iterator[dict]:
    """投資家部門別対外証券投資。"""
    first = 3
    expect_labels(rows, [name if i == 0 else None for _, name in INVESTORS for i in range(3)], first)
    expect_labels(rows, FLOWS * len(INVESTORS), first)
    year = ""
    for row in rows:
        year = next(iter(re.findall(r"^\d{4}", normalize(row[0]))), year) if is_value(row[first]) else year
        if not is_value(row[first]) or not row[1].strip():
            continue
        for i, (parent, name) in enumerate(INVESTORS):
            for j, flow in enumerate(FLOWS):
                yield {"期間": f"{year} {row[2].strip()}", "上の部門": parent, "部門": name, "取得処分": flow, "金額": row[first + 3 * i + j]}


# 出力の名前 → [(URL, 解析する関数, 行に加える列)]
SOURCES = {
    "yields": [
        (f"{SITE}jgbs/reference/interest_rate/data/jgbcm_all.csv", yields, {}),
        (f"{SITE}jgbs/reference/interest_rate/jgbcm.csv", yields, {}),
    ],
    "interventions": [
        (f"{SITE}policy/international_policy/reference/feio/foreign_exchange_intervention_operations.csv", interventions, {}),
    ],
    "securities_weekly": [(f"{SECURITIES}week.csv", securities(week, 1), {})],
    "securities_ten_day": [(f"{SECURITIES}montha2.csv", securities(ten_days, 3), {})],
    "securities_monthly": [(f"{SECURITIES}montha1.csv", securities(month, 3), {})],
    "securities_by_investor": [
        (f"{SECURITIES}monthb{number}.csv", investors, {"証券の種類": name})
        for number, name in enumerate(SECURITY_TYPES, start=2)
    ],
}


def download(url: str) -> bytes:
    time.sleep(INTERVAL)
    return fetch(url, user_agent=USER_AGENT)


def parse_source(url: str, parse: Callable[[Rows], Iterator[dict]], extra: dict) -> list[dict]:
    rows = [row | extra | {"取得元": url} for row in parse(read_rows(download(url)))]
    if not rows:
        raise ValueError(f"行が無い: {url}")
    return rows


def fetch_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, sources in SOURCES.items():
        rows = [row for source in sources for row in parse_source(*source)]
        with replacing(folder / f"{name}.parquet") as path:
            pq.write_table(pa.Table.from_pylist(rows), path, compression="zstd")
