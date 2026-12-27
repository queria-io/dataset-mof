# 財務省（国債金利・為替介入・証券投資）

財務省が公表する金融の時系列データを収録した Queria のデータセット（`queria/mof`）です。平日に毎日取り直します。

| テーブル | 内容 |
| --- | --- |
| `government_bonds.yields` | 国債の年限別の金利（1974 年から、営業日ごと） |
| `foreign_exchange.interventions` | 為替介入の実施日・通貨・金額（1991 年から） |
| `portfolio_investment.weekly_transactions` | 対外・対内証券投資の週ごとの値（2005 年から） |
| `portfolio_investment.ten_day_transactions` | 同じく上旬・中旬・下旬ごとの値 |
| `portfolio_investment.monthly_transactions` | 同じく月ごとの値 |
| `portfolio_investment.monthly_transactions_by_investor` | 対外証券投資の、投資家部門（生命保険会社・銀行など）ごとの月の値 |

```sql
-- 海外の投資家が日本の株式を買い越した額（億円）と、月の終わりの 10 年国債の金利
SELECT t.month, t.net_acquisitions, arg_max(y.yield_percent, y.date) AS yield_10y
FROM mof.portfolio_investment.monthly_transactions AS t
JOIN mof.government_bonds.yields AS y ON date_trunc('month', y.date) = t.month AND y.maturity_years = 10
WHERE t.direction = '対内証券投資' AND t.security_type = '株式・投資ファンド持分'
GROUP BY ALL
ORDER BY t.month DESC
LIMIT 12
```

- 金額の単位は億円です
- 年と年度の合計は入っていません。月の値を合計してください

## 出典と利用条件

[国債金利情報](https://www.mof.go.jp/jgbs/reference/interest_rate/index.htm)、[外国為替平衡操作の実施状況](https://www.mof.go.jp/policy/international_policy/reference/feio/data/index.html)、[対外及び対内証券売買契約等の状況](https://www.mof.go.jp/policy/international_policy/reference/itn_transactions_in_securities/data.htm)（財務省）を加工して作成しています。財務省のウェブサイトの[利用条件](https://www.mof.go.jp/about_mof/notice/index.html)は公共データ利用規約（第 1.0 版）です。使うときは出典と加工したことを書いてください。

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
