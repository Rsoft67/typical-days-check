# typical-days-check

Long-term planning models rarely solve every hour of the year. They keep a few "typical days", each with a weight, and
solve those. This is fast, but a day solved alone cannot carry energy to the next one. **How much does storage lose in
this shortcut, on real Swiss and German prices?**

The effect itself is well known in the literature on time series aggregation. What this project adds is only its size on
recent prices, and a small script to measure it before trusting a result about storage.

## Method

- 1 MW of storage buys and sells on known hourly day-ahead prices. Durations from 2 hours to one week, 85 % round trip.
- Reference: the whole year (8,760 hours) in one linear programme, solved with HiGHS through SciPy.
- Shortcut: k-means on the 24 hourly prices of each day, the real day nearest to each centre is kept, solved alone (it
  ends as full as it began) and multiplied by the size of its group. Same thing with whole weeks.
- Every shortcut is run with 5 random starts of the k-means.

## Result: what going from 4 to 24 hours of storage seems to bring

| Yearly margin, 24 h against 4 h | Full year | 12 typical days | 24 typical days | 8 typical weeks |
|---|---|---|---|---|
| Switzerland 2023 | **+57 %** | +18 to 19 % | +15 to 18 % | +47 to 55 % |
| Switzerland 2024 | **+57 %** | +20 to 22 % | +18 to 23 % | +44 to 63 % |
| Switzerland 2025 | **+42 %** | +24 to 28 % | +27 to 30 % | +39 to 46 % |
| Germany-Luxembourg 2023 | **+62 %** | +16 to 21 % | +17 to 20 % | +45 to 56 % |
| Germany-Luxembourg 2024 | **+56 %** | +23 to 26 % | +25 to 27 % | +49 to 54 % |
| Germany-Luxembourg 2025 | **+50 %** | +26 to 34 % | +27 to 29 % | +39 to 45 % |

- With typical days, longer storage always looks less useful than it is. Taking 24 days instead of 12 does not repair
  this: the missing part is the link between days, not the number of days.
- Typical weeks give the right order for 24 hours. They still lose 10 to 24 % at one week of storage in Switzerland,
  even when all 52 weeks are kept, because the link between weeks is cut.
- Solving every day alone can give slightly more than the full year (up to 4 %): each day may start half full, and
  nobody paid for that energy.

## Limits

Prices are known in advance and do not react to the storage. One asset, no grid, no investment cost, no ageing. A real
planning model has many technologies, so the size of the error will differ. Days are cut in UTC.

## Run

    pip install numpy scipy duckdb pytest
    python -m pytest -q
    python trial.py path/to/power.duckdb     # built by github.com/Rsoft67/european-power-prices
    python seeds.py path/to/power.duckdb

Prices: Bundesnetzagentur | SMARD.de through [energy-charts.info](https://energy-charts.info), CC BY 4.0, averaged to
hours when the market moved to quarter hours.
