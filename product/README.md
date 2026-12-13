# Apple share forecasts

[**Live Demo**](https://finreplay-evidence.limingrui2.chatgpt.site/) · [Desktop](screens/desktop.png) · [Mobile](screens/mobile.png) · [Verification workflow](../.github/workflows/product.yml)

### How much did the new filing help?

1. Select **FY2026**. The reported Q3 balance is the common starting point for the two daily rates. Repeating last year's Q4 pace misses the final balance by **6.758 million shares**. Using the current year’s pace misses by **21.938 million**.
2. Switch to **FY2024**. The current pace misses by **3.794 million**, compared with **7.666 million** for prior Q4. The current pace wins three years out of five. See the [five paired results](../showcase/decision-audit.csv).
3. Open a filing on the timeline. Compare the date of the evidence with the reporting period. The closing filing supplies the outcome. Each annual and Q3 forecast uses the information at its own origin.
4. Expand the replay catalogue, search for `SVB` and open a case to inspect its evidence and download a ReplayPack.

The ledger highlights the smallest absolute error across **all four methods**. The chart at the top isolates the two forecasts that hold the Q3 balance and forecast horizon fixed. Each daily rate is multiplied by days left in the target fiscal year. Net reductions in shares carry a negative sign.

## Sensitivity to the evaluation period

Use **Test another year** to omit one fiscal year at a time. Both methods always use the same remaining targets. The average absolute error favors the year-to-date rate over five years, but the ordering reverses without FY2023. Each omission is a sensitivity check on a small historical sample. The original forecasts and filing cutoffs stay fixed.

## From evidence to the screen

```mermaid
flowchart TD
    A["SEC filings and balance histories"] --> B["Annual and Q3 forecasts"]
    B --> C["Year-end holdout and paired errors"]
    C --> D["Five-year filing timeline"]
    D --> E["Ledger, comparisons and SEC links"]
    F["30 source scenarios"] --> G["Replay search and downloads"]
```

[Dated filings](../examples/issuer_equity/filings.json) · [Pace comparison](../comparisons/pace_transfer.py) · [Forecast controls](../web/app/forecast.tsx)

The numerical check reconciles 20 errors and 15 dated references with the original filing ledger. The browser changes all five years, checks 20 displayed estimates and errors, resolves all 30 case pages plus Docs and Capabilities, and tests the search and replay flow. The dated source snapshot remains available for reproducing the older engine run.

## Reproduce the public build

Run from the repository root with Python 3.12, Node.js 22, Bash and Google Chrome. The research checks use the committed public data and run offline.

```sh
python3 -B product/rebuild.py
python3 -B product/manifest.py
npm ci --prefix product --ignore-scripts
npm ci --prefix web
npm --prefix web run build
bash product/check.sh
```

The browser runs at 320, 390, 768, 1024 and 1440 pixels. The mobile and desktop runs exercise every decision control in the main study. Screenshots and the JSON report stay under `product/.artifacts/`.

Compare an existing release with the current checkout using `PRODUCT_URL=https://finreplay-evidence.limingrui2.chatgpt.site node product/browser.mjs`. The test fetches each public file and compares its bytes against the local copy. The [release manifest](https://finreplay-evidence.limingrui2.chatgpt.site/studies/release.json) identifies the study revision and gives SHA-256 digests for the runtime inputs and public data. The manifest excludes itself.

After an intentional study refresh, run `python3 product/rebuild.py --write`, review the changes, refresh digests with `python3 product/manifest.py --record` and repeat the checks. The default commands leave published inputs untouched.

<details>
<summary>Desktop and phone previews</summary>

[![Forecast error for Apple at the end of five fiscal years](screens/desktop.png)](https://finreplay-evidence.limingrui2.chatgpt.site/)

<img src="screens/mobile.png" alt="Apple share forecasts on a phone" width="310">

</details>

## Would the same rule work for Microsoft?

At the third quarter, projecting the current pace beats holding the balance in all five Apple years. For Microsoft in the same fiscal years, only two wins survive uncertainty from rounded disclosures.

[Open the comparison](https://finreplay-evidence.limingrui2.chatgpt.site/?study=rounding) · [Data and method](validation/README.md) · [Recomputed results](validation/results.json)

## Does the best share forecast also win in a typical year?

Across 15 Berkshire Hathaway year-ends, continuing the current pace cut mean absolute error from 30.88 to 13.19 basis points versus holding Q3 shares fixed. Median error went the other way, from 4.28 to 4.96.

We reconstructed both share classes from 32 issuer reports. Each year from 2011 to 2025, we used only reports dated before December 1 to predict year-end shares. Current pace extends the net change since last December. Fitted pace uses only prior forecast errors to scale that change. Lower is better.

These retrospective forecasts cover one issuer. Report dates establish document order. Public release times may differ. This study does not predict returns.

[Compare the results](https://finreplay-evidence.limingrui2.chatgpt.site/?replica=0.0) · [Reproduce the check](validation/replication/README.md) · [Aggregate results](validation/replication/results.json)

## How much does waiting for the Q3 filing change the replay?

By November 5, 6 of 14 Berkshire filings were pending. Mean pace error was 94.15 bp versus 95.13 for carry, compared with 13.54 versus 32.93 by November 10.

We matched 30 SEC records to Berkshire share counts and tested five fixed 4 pm Eastern cutoffs in 2012 to 2025. The replay uses EDGAR acceptance time and filing date. Each rule carries the prior December balance until Q3 enters the two-report series. A second run adds a 24-hour delay.

EDGAR timestamps describe one filing channel. An issuer may release figures earlier. The replay omits Q1 and Q2 and makes no investment recommendation.

[Explore all 11 comparisons](https://finreplay-evidence.limingrui2.chatgpt.site/?test=0.0) · [Run the experiment](validation/extension/README.md) · [Inspect the results](validation/extension/results.json)

Run `python3 product/validation/extension/views.py --check` from the repository root with Python 3.11+ to compare every chart with the checked results. Omit `--check` to rebuild the views.
