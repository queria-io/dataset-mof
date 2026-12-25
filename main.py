"""財務省のデータパイプライン。

1. 国債金利・為替介入・対外対内証券投資の CSV を取得し、縦長の表にして data/ に書く
2. dbt: dbt ビルド
"""

import logging
from pathlib import Path

from dbt.cli.main import dbtRunner

from pipelines import mof

logging.basicConfig(level=logging.INFO, format="%(message)s")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch():
    mof.fetch_all(Path("data"))


def main():
    fetch()
    dbt_build()


if __name__ == "__main__":
    main()
