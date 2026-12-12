"use client";
import { useState } from "react";
import years from "./share-study.json";

const n = (x: number) =>
  x.toLocaleString("en-US", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const date = (value: string) =>
  new Date(value + "T00:00:00Z").toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    timeZone: "UTC",
  });
const methods = [
  ["Annual filing", "Extend the previous fiscal year’s net change in shares."],
  ["Hold at Q3", "Keep the reported third-quarter balance unchanged."],
  ["Year to date", "Extend this fiscal year’s daily net change through year-end."],
  ["Prior Q4", "Apply last year’s fourth-quarter rate to the same balance."],
];
export default function Forecast() {
  const [index, setIndex] = useState(years.length - 1);
  const current = years[index];
  const [, , , seasonal] = current.errors,
    pace = current.errors[2];
  const winner = seasonal < pace ? 3 : 2;
  const bestMethod = current.errors.indexOf(Math.min(...current.errors));
  const currentWins = years.filter((r) => r.errors[2] < r.errors[3]).length;
  return (
    <>
      <section id="forecast" className="fr-study" aria-labelledby="hero-title">
        <div className="fr-intro">
          <p className="fr-kicker">AAPL &nbsp; / &nbsp; Historical forecast</p>
          <h1 id="hero-title">
            How many shares
            <br className="fr-wbr" /> would Apple have
            <br className="fr-wbr" /> <em>at year-end?</em>
          </h1>
          <p>
            Start from Apple’s third-quarter filing. Would repeating last year’s fourth quarter beat
            carrying forward this year’s pace?
          </p>
          <div className="fr-cta">
            <a href="#filings">Inspect FY{current.year}</a>
            <a href="#replays">Explore 30 replays</a>
          </div>
        </div>
        <figure className="fr-plot">
          <figcaption>
            <b>Forecast error</b>
            <span>Million shares · lower is better</span>
          </figcaption>
          <div className="fr-key">
            <span>This year’s pace</span>
            <span>Prior Q4 pace</span>
          </div>
          <div
            className="fr-bars"
            role="group"
            aria-label="Select a fiscal year to compare absolute forecast errors"
          >
            <div className="fr-axis" aria-hidden="true">
              {[60, 40, 20, 0].map((y) => (
                <span key={y}>{y}</span>
              ))}
            </div>
            {years.map((r, i) => (
              <button
                key={r.year}
                data-year={r.year}
                aria-pressed={i === index}
                onClick={() => setIndex(i)}
                aria-label={
                  "FY" +
                  r.year +
                  ", this year’s pace " +
                  n(r.errors[2]) +
                  ", prior Q4 " +
                  n(r.errors[3]) +
                  " million shares"
                }
              >
                <span className="fr-pair">
                  {r.errors.slice(2).map((v, k) => (
                    <i key={k} style={{ height: (v / 60) * 100 + "%" }} />
                  ))}
                </span>
                <span className="fr-year">{r.year}</span>
              </button>
            ))}
          </div>
          <div className="fr-reading" aria-live="polite">
            <div>
              <span>FY{current.year} · this year’s pace</span>
              <b data-stat="pace">
                {n(pace)}
                <small>m</small>
              </b>
            </div>
            <div>
              <span>Prior Q4 pace</span>
              <b data-stat="season">
                {n(seasonal)}
                <small>m</small>
              </b>
            </div>
          </div>
          <p className="fr-finding">
            In FY{current.year}, {winner === 3 ? "the prior Q4 pace" : "this year’s pace"} came{" "}
            <strong>{n(Math.abs(seasonal - pace))} million</strong> shares closer.
          </p>
        </figure>
      </section>
      <div className="fr-summary">
        <p>
          <b>{currentWins} of 5 years</b> favored the year-to-date pace. The prior Q4 pace won in
          FY2022 and FY2026.
        </p>
        <a href="/studies/seasonality.csv" download>
          Download all five comparisons
        </a>
      </div>
      <section id="filings" className="fr-ledger">
        <div className="fr-heading">
          <div>
            <p className="fr-kicker">Filing trail &nbsp; / &nbsp; Apple Inc.</p>
            <h2>From estimate to close</h2>
          </div>
          <label>
            Fiscal year
            <select
              aria-label="Fiscal year"
              value={index}
              onChange={(e) => setIndex(Number(e.target.value))}
            >
              {years.map((r, i) => (
                <option key={r.year} value={i}>
                  FY{r.year}
                </option>
              ))}
            </select>
          </label>
        </div>
        <div className="fr-timeline">
          {(
            [
              ["Prior annual filing", current.annual],
              ["Third-quarter filing", current.q],
              ["Year-end filing", current.closed],
            ] as const
          ).map(([label, filing]) => (
            <a key={label} href={filing.url} target="_blank" rel="noreferrer">
              <span>{label}</span>
              <strong>{date(filing.filed)}</strong>
              <small>
                SEC {filing === current.q ? "10-Q" : "10-K"} · period ended {date(filing.end)}
              </small>
            </a>
          ))}
        </div>
        <div className="fr-compare">
          <div>
            <p className="fr-kicker">FY{current.year} reported close</p>
            <strong data-stat="actual">
              {n(current.actual)}
              <small> m</small>
            </strong>
            <p>
              Shares outstanding at the fiscal year-end. Each Q3 calculation covers the{" "}
              {current.days} days remaining after the quarter closed.
            </p>
            <p>
              The original annual estimate missed by {n(current.errors[0])} million. Updating the
              balance and pace with Q3 information cut that error by {n(current.errors[0] - pace)}{" "}
              million.
            </p>
          </div>
          <div className="fr-table">
            <div aria-hidden="true">
              <span>Forecast method</span>
              <span>Estimate (m)</span>
              <span>Abs. error (m)</span>
            </div>
            {methods.map(([name, desc], i) => (
              <div key={name} className={bestMethod === i ? "fr-best" : ""}>
                <b>{name}</b>
                <span>{n(current.estimate[i])}</span>
                <span>{n(current.errors[i])}</span>
                <small>{desc}</small>
              </div>
            ))}
          </div>
        </div>
        <details>
          <summary>Check the calculation and source files</summary>
          <p>
            FinReplay allows each SEC filing into the historical record on the day after it was
            filed. Both pace forecasts start from the same Q3 share count. Divide the net share
            change in the reference period by its length in days, multiply by the remaining days and
            add the result to the Q3 count. Compare with the year-end balance disclosed later in the
            equity statement. All values above use millions of shares and round only for display.
          </p>
          <div className="fr-links">
            <a
              data-repo="guide"
              href="https://github.com/limingrui679-design/finreplay-os/tree/main/product"
              target="_blank"
              rel="noopener noreferrer"
            >
              Architecture and checks
            </a>
            <a data-repo="manifest" href="/studies/release.json" download>
              Release checksums
            </a>
            <a href="/studies/forecasts.csv" download>
              Forecast inputs
            </a>
            <a href="/studies/forecast-updates.csv" download>
              Paired revisions
            </a>
            <a href="/studies/filings.json" download>
              SEC filing ledger
            </a>
            <a href="https://github.com/limingrui679-design/finreplay-os/blob/main/comparisons/pace_transfer.py">
              Reproduction code
            </a>
          </div>
        </details>
      </section>
    </>
  );
}
