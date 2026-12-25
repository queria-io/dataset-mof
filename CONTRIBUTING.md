# ビルドと更新

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python -m pytest -q tests
scripts/build.sh   # fdl checkout → python main.py → fdl commit
```

`pipelines/mof.py` が財務省の CSV を取得し、年月と見出しを行ごとに補って `data/` に書きます。日付と数値への変換は dbt の `stg` で行います。CSV の見出しが変わると、取得の段階で止まります。
