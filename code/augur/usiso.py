"""Part AU: US power demand one to five days ahead, from the grid operators' own public pages (research/LESSONS_PLAN.md; Claude, 2026-12-22).

python -m augur.usiso load | run H | report        New York (11 zones), Southwest Power Pool, Midcontinent (6 zones). Engine: eurogrid.panel and walk, unchanged.
A forecast made in the morning of day X-1 for day X is one day ahead (h=1); meters are known to the end of day X-2, for every h."""
from __future__ import annotations
import io, json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from . import eurogrid as E
from .referee import blocks

D = DATA / "misses/usiso"; OUT = Path(__file__).resolve().parent.parent / "research/usiso.json"; DAYS = pd.date_range("2016-01-01", "2026-12-31"); HS = (1, 2, 3, 4, 5)
NYN = {"Capitl": "NY Capital", "Centrl": "NY Central", "Dunwod": "NY Dunwoodie", "Genese": "NY Genesee", "Hud Vl": "NY Hudson Valley", "Longil": "NY Long Island", "Mhk Vl": "NY Mohawk Valley", "Millwd": "NY Millwood", "N.Y.C.": "New York City", "North": "NY North", "West": "NY West"}
MIN = {"LRZ1": "Minnesota and Dakotas", "LRZ2_7": "Wisconsin and Michigan", "LRZ3_5": "Iowa and Missouri", "LRZ4": "Illinois (downstate)", "LRZ6": "Indiana and Kentucky", "LRZ8_9_10": "Arkansas, Louisiana, Mississippi, E. Texas"}


def ny(F, A):
    for p in sorted(D.glob("ny_isolf_*.zip")):
        z = zipfile.ZipFile(p)
        for i in z.infolist():
            x = pd.read_csv(io.BytesIO(z.read(i))); d0 = pd.Timestamp(i.filename[:8]); t = pd.to_datetime(x["Time Stamp"], format="mixed"); x["h"] = (t.dt.normalize() - d0).dt.days + 1; x["d"], x["hr"] = t.dt.normalize(), t.dt.hour
            if pd.Timestamp(*i.date_time) > d0: continue      # posted after the day began: not a forecast
            for k, n in NYN.items(): F.append(pd.DataFrame(dict(u=n, h=x.h, d=x.d, hr=x.hr, v=pd.to_numeric(x[k], errors="coerce"))))
    for p in sorted(D.glob("ny_palIntegrated_*.zip")):
        z = zipfile.ZipFile(p); m = {k.upper(): v for k, v in NYN.items()}
        for i in z.namelist(): x = pd.read_csv(io.BytesIO(z.read(i))); t = pd.to_datetime(x["Time Stamp"], format="mixed"); A.append(pd.DataFrame(dict(u=x.Name.str.upper().map(m), d=t.dt.normalize(), hr=t.dt.hour, v=x["Integrated Load"])))


def miso(F, A):
    for p in sorted((D / "miso").glob("*.xls")):
        try: x = pd.read_excel(p, header=None)
        except Exception as e: print(p.name, repr(e)[:80]); continue
        pub = pd.Timestamp(p.stem); r = x.index[x[1].astype(str).str.replace(" ", "") == "HourEnding"]
        if not len(r): continue
        c = [str(v) for v in x.loc[r[0]]]; y = x[pd.to_numeric(x[1], errors="coerce").between(1, 24)].copy(); y["d"] = pd.to_datetime(y[0], errors="coerce"); y = y[y.d.notna()]; y["hr"] = pd.to_numeric(y[1]).astype(int) - 1; h = (y.d - pub).dt.days
        for k, n in MIN.items():
            f, a = c.index(f"{k} MTLF (MWh)"), c.index(f"{k} ActualLoad (MWh)"); F.append(pd.DataFrame(dict(u=n, h=h, d=y.d, hr=y.hr, v=pd.to_numeric(y[f], errors="coerce")))); q = h == -1; A.append(pd.DataFrame(dict(u=n, d=y.d[q], hr=y.hr[q], v=pd.to_numeric(y[a][q], errors="coerce"))))


def spp(F, A):
    """One file a day: the one issued at 7 in the morning; its actuals are the 24 hours before that, so the hours to 7 belong to the issue day (they enter as readings, never on that day's row)."""
    for p in sorted(D.glob("spp_*.zip")) + sorted((D / "spp").glob("*.csv")):
        if p.suffix == ".zip": z = zipfile.ZipFile(p); L = [(n, lambda n=n, z=z: z.read(n)) for n in z.namelist() if n.lower().endswith(".csv") and n[-8:-4] == "0700"]
        else: L = [(p.name, p.read_bytes)]
        for n, g in L:
            try: x = pd.read_csv(io.BytesIO(g()))
            except Exception as e: print(n, repr(e)[:60]); continue
            x.columns = [c.strip() for c in x.columns]; iss = pd.Timestamp(n[-16:-8])
            if "BAA" in x: x = x[x.BAA.str.strip() == "SPP"]
            t = pd.to_datetime(x["Interval"], format="mixed") - pd.Timedelta(hours=1); h = (t.dt.normalize() - iss).dt.days; F.append(pd.DataFrame(dict(u="Southwest Power Pool", h=h, d=t.dt.normalize(), hr=t.dt.hour, v=x.MTLF))); a = x["Averaged Actual"]; A.append(pd.DataFrame(dict(u="Southwest Power Pool", d=t.dt.normalize(), hr=t.dt.hour, v=a))[(h <= 0).values & a.notna().values])


def load():
    F, A = [], []; ny(F, A); print("NY", len(F), len(A), flush=True); miso(F, A); print("MISO", len(F), len(A), flush=True); spp(F, A); F, A = pd.concat(F), pd.concat(A); F = F[F.h.isin(HS)].groupby(["u", "h", "d", "hr"]).v.mean().reset_index(); A = A.groupby(["u", "d", "hr"]).v.mean().reset_index(); F.to_parquet(D / "f.parquet"); A.to_parquet(D / "a.parquet"); print(F.groupby(["u", "h"]).d.agg(["min", "max", "nunique"]).query("h in (1, 5)").to_string()); print(A.groupby("u").d.agg(["min", "max", "nunique"]).to_string())


def grid(x): return x.pivot_table(index="d", columns="hr", values="v").reindex(index=DAYS, columns=range(24)).interpolate(axis=1, limit=1).values.astype("float64")


def table(h, F=None, A=None, late=0):
    F = pd.read_parquet(D / "f.parquet") if F is None else F; A = pd.read_parquet(D / "a.parquet") if A is None else A; V = {}
    for u in sorted(A.u.unique()):
        if h == 5 and u in MIN.values(): continue      # Midcontinent's fifth day is one number for all 24 hours, not an hourly forecast
        a, f = grid(A[A.u == u]), grid(F[(F.u == u) & (F.h == h)]); med = pd.DataFrame(a.mean(1)).rolling(28, min_periods=5).median().shift(h + 1).values; bad = ~((a > med / 4) & (a < med * 4)) & np.isfinite(med); a = np.where(bad, np.nan, a); V[u] = [a, f]
    return E.panel(V, DAYS, hold=h - 1 + late)


def run(h):
    h = int(h); p = D / f"scored_{h}.parquet"
    if p.exists() and p.stat().st_mtime > (D / "f.parquet").stat().st_mtime: print("already scored", h); return
    T = table(h); print("rows", len(T), T.groupby("c").d.min().to_dict(), flush=True); Q = E.walk(T, pd.date_range("2019-07-01", "2026-07-01", freq="6MS"), cap=600_000); first = Q.groupby("c").d.transform("min"); Q = Q[(Q.c.str.startswith(("NY ", "New York"))) | (Q.d >= T.groupby("c").d.min().reindex(Q.c).values + pd.Timedelta(days=365))]; Q["dh"] = h; Q.to_parquet(D / f"scored_{h}.parquet"); print(one(Q))


def attack(h, late=7):
    """Try to break the win: every reading of demand and every past miss arrives this many days later still."""
    h, late = int(h), int(late); T = table(h, late=late); B = pd.read_parquet(D / f"scored_{h}.parquet"); Q = E.walk(T, pd.date_range("2019-07-01", "2026-07-01", freq="6MS"), cap=600_000).merge(B[["c", "d", "h", "lean"]].rename(columns=dict(lean="lean0")), on=["c", "d", "h"]); Q["lean"] = Q.lean0; r = one(Q); q = OUT.with_name("usiso_attack.json"); J = json.loads(q.read_text()) if q.exists() else {}; J[f"day_{h}_late_{late}"] = r; q.write_text(json.dumps(J, indent=1)); print(h, late, {k: r[k] for k in ("n", "vs_official", "vs_lean", "official_pct", "our_pct", "better_in", "clearly")})


def one(Q):
    e = {k: ((Q[k] - Q.a).abs() / Q.groupby("c").a.transform("mean")).values for k in ("mid", "f", "lean")}; wk = ((Q.d - pd.Timestamp("2016-01-04")).dt.days // 7).values; b = lambda i: dict(n=int(i.sum()), days=int(Q.d[i].nunique()), vs_official=blocks(e["mid"][i], e["f"][i], wk[i]), vs_lean=blocks(e["mid"][i], e["lean"][i], wk[i]), official_pct=round(float(e["f"][i].mean() * 100), 2), our_pct=round(float(e["mid"][i].mean() * 100), 2)); al = np.ones(len(Q), bool)
    r = b(al); r["recent_2025_26"] = b((Q.d >= "2025-01-01").values); r["by_operator"] = {n: b(Q.c.str.contains(p).values) for n, p in dict(new_york="^NY |^New York", spp="Southwest", miso="^(?!NY |New York|Southwest)").items() if Q.c.str.contains(p).any()}; r["units"] = {c: b((Q.c == c).values) for c in sorted(Q.c.unique())}; r["better_in"] = sum(v["vs_official"][0] > 0 for v in r["units"].values()); r["clearly"] = sum(v["vs_official"][1] > 0 for v in r["units"].values()); r["inside"] = round(float(((Q.a >= np.minimum(Q.lo, Q.hi)) & (Q.a <= np.maximum(Q.lo, Q.hi))).mean()), 4); dm = pd.Series(e["f"]).groupby([Q.c.values, Q.d.values]).transform("mean").values; hard = dm >= np.quantile(dm, .95); r["hardest_days"] = b(hard); r["pass"] = bool(r["vs_official"][1] > 0 and r["vs_lean"][1] > 0); return r


def report():
    R = {f"day_{h}": one(pd.read_parquet(D / f"scored_{h}.parquet")) for h in HS if (D / f"scored_{h}.parquet").exists()}; OUT.write_text(json.dumps(R, indent=1))
    for k, v in R.items(): print(k, {q: v[q] for q in ("n", "days", "vs_official", "vs_lean", "official_pct", "our_pct", "better_in", "clearly", "inside", "pass")}, "2025-26", v["recent_2025_26"]["vs_official"], {o: x["vs_official"] for o, x in v["by_operator"].items()}, "hard", v["hardest_days"]["vs_official"])


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
