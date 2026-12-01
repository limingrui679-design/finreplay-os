"""As-filed share bridges, forecast-origin checks and per-share capital-allocation scenarios."""

from __future__ import annotations

import argparse
import calendar
import csv
import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from statistics import mean

from finreplay.contracts import (
    BitemporalInterval,
    BitemporalRecord,
    EvidenceClass,
    LicenseClass,
    SourceReference,
    TemporalCoverage,
)
from finreplay.engines.timevault import TimeVault

HERE = Path(__file__).resolve().parent


def as_date(s):
    return datetime.fromisoformat(s).replace(tzinfo=UTC)


def facts():
    filings = {f["key"]: f for f in json.loads((HERE / "filings.json").read_text())}
    events = []
    with (HERE / "facts.csv").open(newline="") as file:
        for r in csv.DictReader(file):
            f = filings[r["key"]]
            filed = as_date(f["filed"])
            received = datetime.fromisoformat(f["received_utc"])
            time = filed + timedelta(days=1)
            source = SourceReference(
                source_id="sec.apple.filings",
                publisher="Apple Inc. via SEC EDGAR",
                url=f["download"],
                retrieved_at=received,
                source_version=f["accession"],
                sha256=f["sha256"],
                license_class=LicenseClass.DERIVED_ONLY,
                temporal_coverage=TemporalCoverage.IMMUTABLE_EVENT,
                vintage_as_of=time,
                redistribution_note="Numeric extracts with issuer filing page references.",
            )
            events.append(
                BitemporalRecord(
                    record_id=f"AAPL:{r['period']}:{r['metric']}",
                    entity_id="AAPL",
                    source=source,
                    interval=BitemporalInterval(
                        valid_from=as_date(r["period"]),
                        published_at=filed,
                        available_at=time,
                        ingested_at=received,
                        availability_rule="00:00 UTC on the day after the SEC filed date.",
                        availability_confidence=1.0,
                    ),
                    evidence_class=EvidenceClass.EXTRACTED,
                    payload_schema_version="1.0.0",
                    payload={
                        "key": r["key"],
                        "metric": r["metric"],
                        "unit": r["unit"],
                        "value": r["value"],
                        "page": int(r["pdf_page"]),
                    },
                )
            )
    return filings, events


def fiscal_end(y):
    last = date(y, 9, calendar.monthrange(y, 9)[1])
    return last - timedelta(days=(last.weekday() - 5) % 7)


def write(out, name, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(
            [{k: round(v, 8) if isinstance(v, float) else v for k, v in r.items()} for r in rows]
        )


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    spec, records = facts()
    forecasts = []
    bridges = []
    grid = []
    cash = []
    probes = []
    with TimeVault() as vault:
        vault.append(records)
        assert vault.append(records).inserted_records == 0
        for key, s in spec.items():
            cut = as_date(s["filed"]) + timedelta(days=1)
            before = vault.records_as_of(cut - timedelta(microseconds=1))
            seen = vault.records_as_of(cut)
            assert all(r.payload["key"] != key for r in before)
            available = [r.payload for r in seen if r.payload["key"] == key]
            assert len(available) == sum(r.payload["key"] == key for r in records)
            p = {r["metric"]: float(r["value"]) for r in available if r["unit"] != "date"}
            y = s["year"]
            a, b = p["opening"], p["closing"]
            probes.append(
                {
                    "origin": key,
                    "available_from": cut.isoformat(),
                    "visible_facts": len(available),
                    "visible_one_microsecond_before": 0,
                }
            )
            if s["form"] == "10-Q":
                begin = fiscal_end(y - 1)
                now = date.fromisoformat(s["as_of"])
                end = fiscal_end(y)
                fraction = (end - now).days / (now - begin).days
                forecasts.append(
                    {
                        "origin": key,
                        "filed": s["filed"],
                        "horizon": "Q3 to year end",
                        "target": y,
                        "hold": b,
                        "bridge": b + (b - a) * fraction,
                        "days_observed": (now - begin).days,
                        "days_remaining": (end - now).days,
                    }
                )
                continue
            buy = p["repurchased"]
            issue = p["issued_net"]
            assert a - buy + issue == b
            observed_eps = p["net_income"] * 1000 / p["diluted_average"]
            if abs(observed_eps - p["eps"]) > 0.0051:
                raise ValueError(f"EPS mismatch {key}")
            cover_share = p["cover_shares"] / 1000
            program_price = p["program_repurchase"] * 1000 / buy
            bridges.append(
                {
                    "year": y,
                    "opening_k": a,
                    "repurchased_k": buy,
                    "issued_net_k": issue,
                    "closing_k": b,
                    "cover_k": cover_share,
                    "cover_minus_closing_k": cover_share - b,
                    "basic_average_k": p["basic_average"],
                    "diluted_average_k": p["diluted_average"],
                    "incremental_dilutive_k": p["diluted_average"] - p["basic_average"],
                    "issuance_offset_pct": 100 * issue / buy,
                    "net_income_m": p["net_income"],
                    "reported_eps": p["eps"],
                    "recomputed_eps": observed_eps,
                    "cash_paid_m": p["cash_repurchase"],
                    "program_amount_m": p["program_repurchase"],
                    "cash_minus_program_m": p["cash_repurchase"] - p["program_repurchase"],
                    "program_price_proxy": program_price,
                    "free_cash_proxy_m": p["cfo"] - p["capex"],
                    "sbc_m": p["sbc"],
                }
            )
            if y < int(max(f["year"] for f in spec.values())):
                forecasts.append(
                    {
                        "origin": key,
                        "filed": s["filed"],
                        "horizon": "One fiscal year",
                        "target": y + 1,
                        "hold": b,
                        "bridge": b - buy + issue,
                        "days_observed": (fiscal_end(y) - fiscal_end(y - 1)).days,
                        "days_remaining": (fiscal_end(y + 1) - fiscal_end(y)).days,
                    }
                )
            for multiple in (18, 24, 30, 36):
                equity = p["net_income"] * multiple
                before_price = 1000 * equity / a
                # Isolate the repurchase under equal employee issuance assumptions.
                after_price = 1000 * (equity - p["program_repurchase"]) / (a - buy)
                grid.append(
                    {
                        "year": y,
                        "earnings_multiple": multiple,
                        "initial_equity_m": equity,
                        "break_even_buy_price": before_price,
                        "program_price_proxy": program_price,
                        "value_after_buyback": after_price,
                        "per_share_change": after_price - before_price,
                        "fixed_income_eps_change_pct": 100 * (a / (a - buy) - 1),
                        "sign": ("accretive" if after_price > before_price else "dilutive"),
                    }
                )
            fcf = p["cfo"] - p["capex"]
            for yield_value in (0.0325, 0.04, 0.05):
                cash.append(
                    {
                        "year": y,
                        "cash_yield": yield_value,
                        "operating_less_capex_m": fcf,
                        "cash_capitalisation_per_closing_share": fcf * 1000 / yield_value / b,
                        "sbc_adjusted_cash_capitalisation_per_closing_share": (fcf - p["sbc"])
                        * 1000
                        / yield_value
                        / b,
                    }
                )
    targets = {r["year"]: r["closing_k"] for r in bridges}
    for r in forecasts:
        r["actual_k"] = targets[r["target"]]
        for method in ("hold", "bridge"):
            r[method + "_error_k"] = r[method] - r["actual_k"]
    scores = []
    for h in ("One fiscal year", "Q3 to year end"):
        rows = [r for r in forecasts if r["horizon"] == h]
        for method in ("hold", "bridge"):
            err = [r[method + "_error_k"] for r in rows]
            scores.append(
                {
                    "horizon": h,
                    "model": method,
                    "forecasts": len(err),
                    "mae_million_shares": mean(map(abs, err)) / 1000,
                    "bias_million_shares": mean(err) / 1000,
                    "wins": sum(
                        abs(r[method + "_error_k"])
                        < abs(r[("bridge" if method == "hold" else "hold") + "_error_k"])
                        for r in rows
                    ),
                }
            )
    for name, rows in (
        ("share-bridge", bridges),
        ("forecasts", forecasts),
        ("forecast-scores", scores),
        ("value-grid", grid),
        ("cash-yield-grid", cash),
        ("availability", probes),
    ):
        write(out, name, rows)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--out", type=Path, default=HERE / "results")
    run(args.parse_args().out)
