Alphabet, Amazon, Meta and Microsoft spent $2.2 billion a day on data centres and equipment in the third quarter of 2026. That made $202 billion in three months, three times their spending in all of 2018. What the four spend on data centres, servers and other property and equipment, every quarter since 2018. From the companies' cash flow statements in their SEC filings.

Updated weekly from SEC filings (see Upkeep).

## What stands out

- **One quarter now outspends a whole year.** The four spent $202 billion in the third quarter of 2026, against $67 billion in all of 2018.
- **2026 has already passed 2025.** In the first three quarters of 2026 they spent $497 billion, more than the $376 billion of all 2025 and more than three times the $147 billion of 2023, before the current surge.
- **Amazon spends the most**: $176 billion in the first three quarters of 2026, then Alphabet ($132 billion), Microsoft ($106 billion) and Meta ($83 billion).

## Data

### data/bigtech-capex-quarterly.csv

One row per company and calendar quarter, 2018-Q1 to 2026-Q3 (140 rows): `capex_usd` (cash paid for property and equipment that quarter), whether the figure was `reported` as a three-month amount or `derived` from year-to-date totals, and the SEC `accession` number of the filing.

### data/bigtech-capex-annual.csv

Calendar-year sums by company, with the number of quarters included (the latest year is partial).

Each company's filings give cash flows mostly as year-to-date totals; where there is no three-month figure, a quarter is the year-to-date total minus the previous one (Q4 = full year minus nine months). Where a figure was restated, the most recently filed value is used. Microsoft's fiscal year ends in June, so its quarters are placed by the calendar quarter in which they end.

## Caveats

- **Cash spending only.** These are payments for property and equipment. Data centre capacity taken on finance leases, which Microsoft and others use heavily, is not included, so total investment is higher.
- **Line items differ slightly.** Alphabet, Meta and Microsoft report "purchases of property and equipment" (us-gaap PaymentsToAcquirePropertyPlantAndEquipment); Amazon reports "purchases of property and equipment" before proceeds and incentives (PaymentsToAcquireProductiveAssets).
- **Restated full years land in Q4.** Where a later filing restates only the full-year total, the whole change falls in the fourth quarter (Meta 2020 and 2022, by under $250 million); annual totals are right.
- **Not all of it is AI.** The figures include warehouses, offices and other equipment as well as data centres.

## Source and licence

Source: US Securities and Exchange Commission, EDGAR XBRL company-concept API (https://data.sec.gov/api/xbrl/companyconcept/), from the companies' 10-Q and 10-K filings, retrieved 19 December 2026. `archive/` holds the four JSON files as downloaded and `sources.json` (URLs, sizes, sha256).

Licence: public domain. SEC EDGAR data are US government data, free to reuse. The underlying figures are the companies' own reported financial statements.

## Upkeep

Living: a GitHub Actions workflow (`.github/workflows/update.yml`) re-fetches the four concepts every Monday and rebuilds `data/`. When new filings change the data and it passes the data gate it is committed to main, and an issue asks an agent to update the figures quoted here. The build stops if any quarter cannot be derived. To refresh by hand, run `python3 scripts/fetch.py` and `python3 scripts/build.py`.
