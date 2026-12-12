# Does the Apple share forecast transfer to Microsoft?

Microsoft disclosed its share count in whole millions. Across 11 third-quarter releases for FY2016–26, extrapolating the current pace of share issuance and repurchases beat holding the reported balance in ten years, with one tie. When every count can vary by half a reporting unit, **seven wins remain clear**. Four comparisons are unresolved at that precision.

| Quarter used | Years | Hold MAE | Current pace MAE | Prior season MAE | Clear pace wins over hold |
| --- | --- | ---: | ---: | ---: | ---: |
| Microsoft Q1 | 2016–26 | 47.73 | 26.37 | 26.81 | 6/11 |
| Microsoft Q2 | 2016–26 | 30.00 | 16.23 | 22.86 | 6/11 |
| Microsoft Q3 | 2016–26 | 15.82 | 5.99 | 10.73 | 7/11 |
| Microsoft Q3 | 2022–26 | 5.40 | 2.40 | 5.40 | 2/5 |
| Apple Q3 | 2022–26 | 103.08 | 14.44 | 22.48 | 5/5 |

MAE is the mean absolute error in millions of shares. The matched fiscal years are a subset of the Microsoft history. The two issuers have different fiscal calendars. For cross-company comparisons, the JSON also divides each absolute error by that quarter's closing balance, then averages in basis points. Multiple horizons share the same annual target. There are 16 distinct issuer-year targets in the 38 forecast origins.

## Reproduce

From the directory containing this file, run the first command with Python 3.11 or later. It uses the standard library. The second command also checks the 48 published Microsoft pages online.

```sh
python study.py --root /path/to/finreplay-os --check
python study.py --root /path/to/finreplay-os --check --refetch
```

Omit `--check` to regenerate [results.json](results.json). Each array uses the order hold, pace, seasonal. Inputs are the 12 original Apple filings represented in `examples/issuer_equity/facts.csv` and [48 Microsoft releases](microsoft.csv) from FY2015–26. Each record links to the issuer page and gives the SHA-256 of the HTML captured on 12 December 2026. An online recheck compares the dated balance-sheet facts because navigation and tracking markup change. See the [Microsoft FY2025 Q3 release](https://www.microsoft.com/en-us/investor/earnings/FY-2025-Q3/press-release-webcast) and [FY2025 Q4 release](https://www.microsoft.com/en-us/investor/earnings/FY-2025-Q4/press-release-webcast).

## What the forecast sees

The origin is the day after the dated earnings release for Microsoft or SEC filing date for Apple. The script passes only visible records to the forecast. It checks the previous June comparative in each Microsoft release against that earlier year-end release where available. It uses shares outstanding on the balance sheet, excluding weighted averages and later cover-page counts. The close first enters the calculation during scoring. Microsoft's fiscal year ends in June. Apple's Q3 forecast assumes 91 days remaining and checks that assumption against the later closing date.

Let B be the latest balance, A the prior closing balance and r the ratio of remaining to elapsed fiscal days. Holding predicts B. Current pace predicts B + r(B − A). Seasonal adds the change from last year's corresponding quarter to last year's close, scaled by the remaining-day ratio across years.

For target T and pace P, the squared error difference against holding is (P − B)(P + B − 2T). With unit u, moving A, B and T independently by at most u/2 changes the two factors by at most ru and (2 + r)u. A clear winner requires both signs to survive those perturbations. This conservative check covers reported precision only. It provides no statistical confidence level. The archive reconstructs dated disclosures retrospectively. It cannot establish the exact intraday record a market participant saw or support an investment return claim.

### Inspect the published figures

[Open the interactive study](https://finreplay-evidence.limingrui2.chatgpt.site/?study=rounding). The target control changes the decision threshold on a fixed comparison. The values in the table and downloaded chart use the same rows. From this directory, run `python3 figures.py --check` to compare computed results with the published panels. Run `node cover.mjs preview.png` with Chrome installed after installing the product’s pinned Playwright dependency to render the social preview. The readout uses the same numeric data as the study. The main experiment retains its own settings when the study closes.
