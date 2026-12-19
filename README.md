# FinReplay OS

Reconstruct what a financial analyst knew when a filing arrived. FinReplay keeps the reporting period and the public release date separately, then rebuilds a decision from the records available at that date.

[**Live Demo**](https://finreplay-evidence.limingrui2.chatgpt.site/) · [Architecture and checks](product/) · [Mobile view](product/screens/mobile.png) · [Replay Apple’s forecasts](https://limingrui679-design.github.io/finreplay-os/) · [Three-minute offline demo](HANDBOOK.md#three-minute-offline-demo)

**Apple share forecasts.** Replay FY2026 and FY2024. The two pace forecasts reverse order when the filing changes.

[![Forecast error for Apple at the end of five fiscal years](product/screens/desktop.png)](https://finreplay-evidence.limingrui2.chatgpt.site/)

![Absolute errors of three Apple closing-share forecasts at the same fiscal year ends](showcase/comparison.png)

## Did the Q3 filing improve the forecast?

Five paired fiscal-year targets put the earlier annual forecast, the share count actually reported at Q3, and a Q3 forecast of remaining issuance and repurchases on the same scale. The Q3 bridge reduced absolute error against the annual forecast in all five historical comparisons. Holding the newly reported Q3 balance alone increased error in three of the five.

For FY2025, the annual forecast missed by 89.75 million shares. Holding the Q3 balance reduced the error to 83.46 million. Incorporating the new activity pace reduced it to 3.23 million. Every comparison uses the same subsequently filed year-end balance.

[Five paired revisions](comparisons/forecast-updates.csv) · [As-filed inputs and original forecasts](examples/issuer_equity/README.md) · [Share valuation assumptions](https://limingrui679-design.github.io/finreplay-os/previous/) · [PDF-to-XBRL reconciliation](comparisons/README.md)

## Does the current pace beat last year's fourth quarter?

A season-matched Q4 pace beat the current year-to-date share pace in FY2022 and FY2026. In FY2026 their errors were 6.758 and 21.938 million shares, respectively. Current pace was more accurate in the other three years; both use the same balance and forecast horizon. [Inspect the comparison](https://limingrui679-design.github.io/finreplay-os/#decision-audit) · [Reproduce](comparisons/pace_transfer.py)

## Reproduce

```sh
python examples/issuer_equity/verify.py
python -m comparisons.forecast_updates
```

The offline SVB replay ships as a source-linked ReplayPack. The [user handbook](HANDBOOK.md) covers all ten capability paths, the CLI and Python API, the validation protocols and the release evidence.

## What is implemented

| Surface | Current machine evidence |
|---|---|
| Seven connected engines | One deterministic SVB boundary flow executes all seven engines over seven locked facts and passes cross-engine assertions |
| Official-source validation | 30 live-validated formal adapters, each with a temporal-coverage label and receipt |
| Scenario runners | 30/30 internally replay-proven bounded scenarios with installable input locks |
| Scale path | 244 continuous SEC EDGAR daily partitions with 1,014,736,394 exact physical CSV rows in the committed scale manifest |
| [Recorded quality gate](verification/evidence/internal-quality-gates.json) | 2,237/2,237 tests passed with 90.353375% branch-aware combined coverage on commit `928e2dcedea0` |
| Public demo and external review | Public demo achieved; independent review pending |

The [acceptance matrix](docs/verification/acceptance-matrix.md) defines each completion rule. The
[public claim registry](verification/claims/public-claims.json) binds headline counts to committed
machine evidence and scans public text for a bounded set of inflated claims.

<details>
<summary>Interpret the replay evidence</summary>

Public-data cases are not clients; historical replays are not live trading. Simulated P&L is not investment performance. Tests and hashes prove internal behavior, not source authenticity or real-world impact.

</details>
