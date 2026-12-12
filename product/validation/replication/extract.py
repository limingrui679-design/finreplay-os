"""Optional rebuild of the Berkshire projection from the issuer's 32 original PDFs."""

import argparse
import csv
import hashlib
import io
import re
import time
from datetime import date
from pathlib import Path
from urllib.request import urlopen

import pymupdf

ROOT = "https://www.berkshirehathaway.com"
FIELDS = (
    "year",
    "quarter",
    "balance_date",
    "document_date",
    "a",
    "b",
    "equivalent",
    "prior_dec",
    "table_page",
    "note_page",
    "url",
    "sha256",
)


def parse(path, url, year, q):
    with pymupdf.open(path) as doc:
        pages = [" ".join(page.get_text().split()) for page in doc]
    stamp = f"September 30, {year}" if q == 3 else f"December 31, {year}"
    note = rf"equivalent Class A.{{0,60}}?(1,\d+,\d+) shares outstanding as of {stamp}"
    hits = [(idx, m) for idx, page in enumerate(pages) if (m := re.search(note, page, re.I))]
    assert len(hits) == 1, path
    n, match = hits[0]
    assert "1,500" in pages[n]
    total = int(match[1].replace(",", ""))
    prior = re.search(
        rf"and (1,\d+,\d+) shares outstanding as of December 31, {year - 1}",
        pages[n][match.end() : match.end() + 120],
        re.I,
    )
    if prior:
        prev = int(prior[1].replace(",", ""))
    else:
        assert pages[n][match.end() :].startswith(f" and December 31, {year - 1}")
        prev = total

    # The stock rollforward sometimes ends on the page preceding the note.
    table = (
        rf"Balances?(?: at)? {stamp}[ .]+"
        r"([\d,]+(?: \([\d,]+\) [\d,]+)? [\d,]+(?: \([\d,]+\) [\d,]+)?)"
    )
    found = [(k, m) for k in (n - 1, n) if (m := re.search(table, pages[k], re.I))]
    assert len(found) == 1, path
    p, row = found[0]
    cells = [int(x.replace(",", "").strip("()")) for x in row[1].split()]
    if len(cells) == 6:
        issued, treasury, a, issued_b, treasury_b, b = cells
        assert issued - treasury == a
        assert issued_b - treasury_b == b
    else:
        a, b = cells
    assert abs(1500 * (a - total) + b) <= 750
    # Signed quarter or audit dates are metadata only. The replay uses December 1.
    stamps = set()
    for page in pages:
        if q == 3 and "HAMBURG" in page.upper():
            pattern = rf"(November) (\d+), {year}"
        elif q == 4 and "Deloitte" in page:
            pattern = rf"(February|March) (\d+), {year + 1}"
            page = page.replace("Februa r ry", "February")
        else:
            continue
        for month, day in re.findall(pattern, page):
            stamps.add(
                date(
                    year + int(q == 4), {"February": 2, "March": 3, "November": 11}[month], int(day)
                )
            )
    assert len(stamps) == 1, (path, stamps)
    return (
        year,
        q,
        date(year, 9, 30) if q == 3 else date(year, 12, 31),
        stamps.pop(),
        a,
        b,
        total,
        prev,
        p + 1,
        n + 1,
        url,
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )


def rebuild(cache, download=False):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(FIELDS)
    for year in range(2010, 2026):
        for q in (3, 4):
            report = f"qtrly/3rdqtr{year % 100}.pdf" if q == 3 else f"{year}ar/{year}ar.pdf"
            url = f"{ROOT}/{report}"
            path = cache / Path(report).name
            if download and not path.exists():
                cache.mkdir(parents=True, exist_ok=True)
                with urlopen(url, timeout=60) as f:
                    data = f.read()
                assert data.startswith(b"%PDF")
                path.write_bytes(data)
                time.sleep(0.5)
            writer.writerow(parse(path, url, year, q))
    return stream.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    actual = rebuild(args.cache, args.download)
    reference = Path(__file__).with_name("berkshire.csv")
    if reference.read_bytes() != actual:
        raise SystemExit("Rebuilt projection differs from the pinned issuer records.")
    print("32 source documents reproduced every share count and source digest.")
