"""Build data/bigtech-capex-quarterly.csv (and data/bigtech-capex-annual.csv, calendar-year sums) from the SEC XBRL company-concept files in archive/.
    python3 scripts/build.py        (standard library only)

Capital spending (cash paid for property and equipment, from each company's cash flow statement in its
10-Q and 10-K filings) by calendar quarter, in US dollars. Concepts: us-gaap
PaymentsToAcquirePropertyPlantAndEquipment for Alphabet, Microsoft and Meta;
PaymentsToAcquireProductiveAssets for Amazon ("purchases of property and equipment", before proceeds
and incentives). Cash flow statements are mostly year-to-date, so a quarter is taken directly where a
filing reports a three-month figure and otherwise derived as year-to-date minus the previous
year-to-date with the same start (Q4 = full year minus nine months). For each period the most recently
filed value is used, so restatements win. Quarters are labelled by the calendar quarter in which they
end (Microsoft's fiscal year ends in June). The build stops if a quarter cannot be derived or a value
is negative.
"""
import csv, datetime as dt, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
COMPANIES = {"Alphabet": "alphabet", "Amazon": "amazon", "Meta": "meta", "Microsoft": "microsoft"}
START = dt.date(2018, 1, 1)  # Amazon reports this concept with full quarterly coverage from 2018


def fail(msg):
    raise SystemExit(f"build: {msg}")


rows = []
for company, stem in COMPANIES.items():
    d = json.load(open(ROOT / "archive" / f"{stem}.json"))
    facts = {}
    for x in d["units"]["USD"]:
        if "start" not in x or x.get("form") not in ("10-Q", "10-K", "10-Q/A", "10-K/A"):
            continue
        k = (dt.date.fromisoformat(x["start"]), dt.date.fromisoformat(x["end"]))
        if k not in facts or x["filed"] > facts[k][1]:
            facts[k] = (x["val"], x["filed"], x["accn"])
    days = lambda k: (k[1] - k[0]).days
    ends = sorted({e for _, e in facts})
    quarters = {}
    for e in ends:
        three = [k for k in facts if k[1] == e and 80 <= days(k) <= 100]
        if three:
            k = max(three, key=lambda k: facts[k][1])
            quarters[e] = (facts[k][0], "reported", facts[k][2])
            continue
        # year-to-date at e minus year-to-date at the previous quarter end, same start
        for k in sorted((k for k in facts if k[1] == e and days(k) > 100), key=days):
            prev = [p for p in facts if p[0] == k[0] and 80 <= days(k) - days(p) <= 100]
            if prev:
                p = max(prev, key=lambda p: p[1])
                quarters[e] = (facts[k][0] - facts[p][0], "derived", facts[k][2])
                break
    for e, (v, how, accn) in sorted(quarters.items()):
        if e < START:
            continue
        if v < 0:
            fail(f"{company} {e}: negative value {v}")
        q = (e.month - 1) // 3 + 1
        rows.append({"company": company, "quarter": f"{e.year}-Q{q}", "quarter_end": e.isoformat(),
                     "capex_usd": v, "method": how, "accession": accn})

# Every company must have every calendar quarter from 2018-Q1 to its latest.
for company in COMPANIES:
    qs = [r["quarter"] for r in rows if r["company"] == company]
    want = [f"{y}-Q{n}" for y in range(2018, 2100) for n in range(1, 5)]
    want = want[:want.index(qs[-1]) + 1]
    if qs != want:
        missing = sorted(set(want) - set(qs))
        fail(f"{company}: missing quarters {missing[:8]}")
rows.sort(key=lambda r: (r["quarter"], r["company"]))
with open(ROOT / "data" / "bigtech-capex-quarterly.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"data/bigtech-capex-quarterly.csv: {len(rows)} rows, {rows[0]['quarter']} to {rows[-1]['quarter']}")

# Calendar-year totals (sum of the four calendar quarters; the latest year is partial).
annual = {}
for r in rows:
    a = annual.setdefault((r["quarter"][:4], r["company"]), {"year": r["quarter"][:4], "company": r["company"], "capex_usd": 0, "quarters": 0})
    a["capex_usd"] += r["capex_usd"]
    a["quarters"] += 1
with open(ROOT / "data" / "bigtech-capex-annual.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["year", "company", "capex_usd", "quarters"], lineterminator="\n")
    w.writeheader()
    w.writerows(sorted(annual.values(), key=lambda a: (a["year"], a["company"])))
print(f"data/bigtech-capex-annual.csv: {len(annual)} rows")
