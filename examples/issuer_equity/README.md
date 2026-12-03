# Apple equity research | What did six years of repurchases buy per share?

Apple retired 296.699 million shares in FY2026 and issued 55.698 million net of employee tax withholding. Net issuance offset **18.77%** of gross repurchases. The ending balance was **14.532259 billion** shares. Its later cover-page count was 77,000 shares lower, while its diluted weighted average for the year was **14.720306 billion**. Using the last of these figures reconciles net income of $132.175 billion to reported diluted EPS of **$8.98**. [FY2026 SEC filing and equity footnote](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm) · [All six share bridges](results/share-bridge.csv)

### A smaller denominator and economic value

The programme note reports about **$85.8 billion** for FY2026 repurchases. The cash-flow statement records **$86.390 billion** paid. The note amount and actual footnote share count imply a period-average price proxy of **$289.18**. The $590 million difference between the disclosures remains visible throughout the analysis. [Source facts and PDF page numbers](facts.csv)

With earnings fixed, removing the repurchased shares raises the illustrative earnings per share by **2.05%**. An investor also gives up the cash spent. At an assumed 24× earnings initial equity value, the break-even price is **$214.73**, and distributing $85.8 billion through repurchases reduces modelled value per remaining share by **$1.53**. At 36×, the break-even price rises to **$322.09** and the same repurchases add **$0.67** per remaining share. These are counterfactual valuations using the same annual earnings and a stated multiple. They isolate the repurchase and leave employee issuance aside in both arms. [24 valuation scenarios](results/value-grid.csv)

An independent cash sensitivity uses operating cash flow less capital expenditure. At a 4% assumed capitalisation yield the FY2026 proxy is **$234.06** per closing share. Treating share-based compensation as an economic expense reduces it to **$210.34**. These figures expose dependence on the cash-flow definition and the chosen yield. [18 cash sensitivities](results/cash-yield-grid.csv)

### Could the analyst forecast shares before seeing the next filing?

| Forecast at filing | Scored origins | Hold current count, MAE | Share bridge, MAE |
|---|---:|---:|---:|
| Next fiscal year-end from the annual filing | 5 | 378.91m shares | 77.76m shares |
| Fiscal year-end from the third-quarter filing | 6 | 107.59m shares | 13.66m shares |

The annual forecast carries forward the most recently disclosed repurchase and issuance volumes. The Q3 forecast scales the net change since fiscal year opening by the actual fraction of the fiscal calendar remaining. Apple slowed its net reduction in FY2026: the FY2025 annual forecast consequently underestimated FY2026 closing shares by **102.525 million**. The FY2026 Q3 forecast overestimated the same count by **21.94 million**. Both comparisons retain their original forecast date and the eventual reported target. [All eleven signed errors](results/forecasts.csv) · [SEC filing-time gates](results/availability.csv)

### What would change the conclusion?

At the next disclosure, reconcile gross shares retired against net issuance, then compare note consideration per share with the break-even value under the analyst's assumptions. Revisit the annual pace forecast if the trailing nine-month net retirement rate changes materially. Revisit per-share valuation when earnings, cash conversion, or employee dilution move enough to cross the break-even price. Each is a testable update to the investment thesis.

### Reproduce

```sh
python -m pip install -e .
python examples/issuer_equity/verify.py
python examples/issuer_equity/study.py --out /tmp/apple-share-bridge
```

FinReplay TimeVault stores 120 public facts with their economic period, filing date, source accession and page. All twelve snapshots use the conservative day-after-filing availability rule. Each forecast checks that the current accession is invisible immediately before its cutoff and present at the cutoff. The [filing manifest](filings.json) includes the official SEC document, EDGAR index, PDF host and content hash. The [extractor](extract.py) can rebuild the facts from the six annual and six Q3 PDFs with `--raw /tmp/apple-filings --fetch`. Only derived facts and references are included here.

[Annual attribution of diluted EPS changes](../../comparisons/eps-attribution.csv). In FY2023, lower earnings contributed −$0.175 per share and the lower diluted share denominator contributed +$0.196. The positive denominator contribution includes all influences on weighted-average diluted shares. The input bridge traces each filing value to its source.
