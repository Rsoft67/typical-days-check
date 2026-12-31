import sys, duckdb, numpy as np
from typical_days import *
con = duckdb.connect(sys.argv[1], read_only=True)
for z in ("CH", "DE-LU"):
  for y in (2023, 2024, 2025):
    p = np.array([r[0] for r in con.execute("select price from fct_hourly where zone=? and year(hour_utc)=? order by hour_utc", [z, y]).fetchall()], float)
    f = storage_margin(p, 24) / storage_margin(p, 4) - 1
    o = [f"full year +{100*f:.0f} %"]
    for lab, b, k in (("12 days", 24, 12), ("24 days", 24, 24), ("8 weeks", 168, 8)):
        g = [100 * (shortcut_margin(p, 24, b, k, seed=s) / shortcut_margin(p, 4, b, k, seed=s) - 1) for s in range(5)]
        o.append(f"{lab} {min(g):.0f} to {max(g):.0f}")
    print(z, y, "| gain from 4 h to 24 h:", " | ".join(o), flush=True)
