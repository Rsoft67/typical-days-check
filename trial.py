import json, sys
import duckdb, numpy as np
from typical_days import *
con = duckdb.connect(sys.argv[1], read_only=True)
out = {}
for zone in ("CH", "DE-LU"):
    for year in (2023, 2024, 2025):
        rows = con.execute("select hour_utc, price from fct_hourly where zone=? and year(hour_utc)=? order by 1", [zone, year]).fetchall()
        p = np.array([r[1] for r in rows], float)
        ts = np.array([r[0].replace(tzinfo=None) for r in rows], "datetime64[h]")
        gaps = int((np.diff(ts).astype(int) != 1).sum())
        res = {"hours": len(p), "gaps": gaps, "mean": float(p.mean())}
        for h in (2, 4, 8, 24, 72, 168):
            full = storage_margin(p, h)
            r = {"full": full, "every day alone": alone_margin(p, h, 24) / full, "every week alone": alone_margin(p, h, 168) / full}
            for k in (4, 12, 24):
                r[f"{k} real days"] = shortcut_margin(p, h, 24, k) / full
                r[f"{k} average days"] = shortcut_margin(p, h, 24, k, real=False) / full
            for k in (4, 8):
                r[f"{k} real weeks"] = shortcut_margin(p, h, 168, k) / full
            res[h] = r
        out[f"{zone} {year}"] = res
        print(zone, year, res["hours"], gaps, flush=True)
        for h in (2, 4, 8, 24, 72, 168):
            print("  ", h, round(res[h]["full"]), {a: round(100 * b) for a, b in res[h].items() if a != "full"}, flush=True)
json.dump(out, open("results.json", "w"), indent=1)
