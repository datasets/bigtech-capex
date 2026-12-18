# Fact sheet (for the fact check; excluded from DataHub sync)

```sh
python3 - <<'PY'
import csv, collections
q=list(csv.DictReader(open('data/bigtech-capex-quarterly.csv')))
t=collections.defaultdict(int); y=collections.defaultdict(int); c26=collections.defaultdict(int)
for r in q:
    t[r['quarter']]+=int(r['capex_usd']); y[r['quarter'][:4]]+=int(r['capex_usd'])
    if r['quarter'].startswith('2026'): c26[r['company']]+=int(r['capex_usd'])
print(t['2026-Q3']/1e9, y['2018']/1e9, y['2023']/1e9, y['2025']/1e9, y['2026']/1e9, {k:v/1e9 for k,v in c26.items()})
PY
```

Expected: 2026-Q3 total 201.9; 2018 66.7 (ratio 3.0); 2023 147.2; 2025 376.1; 2026 Q1-Q3 496.7 (3.4 times 2023); 2026 Q1-Q3 by company: Amazon 175.7, Alphabet 132.0, Microsoft 106.0, Meta 83.1.
