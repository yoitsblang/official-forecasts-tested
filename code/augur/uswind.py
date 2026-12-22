"""Part AZ: tomorrow's wind and solar power in the United States, from the grid operators' own public pages (research/LESSONS_PLAN.md; Claude, 2026-12-22).

python -m augur.uswind fetch | load | run | report        Southwest Power Pool (wind and solar, one to three days ahead), New York (rooftop solar, 11 zones, tomorrow). Engine: eurogrid.panel and walk, unchanged."""
from __future__ import annotations
import io, json, sys, time, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from . import eurogrid as E
from .referee import blocks

D = DATA / "misses/uswind"; OUT = Path(__file__).resolve().parent.parent / "research/uswind.json"; H = {"User-Agent": "ResearchClient/1.0"}; B = "https://portal.spp.org/file-browser-api/download/"; NYU = "http://mis.nyiso.com/public/csv/"; DAYS = pd.date_range("2015-01-01", "2026-12-31"); HS = (1, 2, 3)
ZN = {"CAPITL": "NY Capital", "CENTRL": "NY Central", "DUNWOD": "NY Dunwoodie", "GENESE": "NY Genesee", "HUD VL": "NY Hudson Valley", "LONGIL": "NY Long Island", "MHK VL": "NY Mohawk Valley", "MILLWD": "NY Millwood", "N.Y.C.": "New York City", "NORTH": "NY North", "WEST": "NY West"}


def fetch():
    """One request at a time; what is already here is kept."""
    import requests
    D.mkdir(parents=True, exist_ok=True); S = requests.Session(); S.headers.update(H); bad = []
    def get(u, p, **k):
        if p.exists() and p.stat().st_size > 0: return
        for i in range(3):
            try:
                r = S.get(u, timeout=300, **k)
                if r.status_code == 200: p.write_bytes(r.content); time.sleep(.3); return
                if r.status_code in (403, 429): raise SystemExit(f"{u} answered {r.status_code}: stopped")
                break
            except requests.RequestException: time.sleep(5 * (i + 1))
        bad.append(p.name)
    today = pd.Timestamp.now().normalize()
    for y in range(2015, 2025): get(B + "midterm-resource-forecast", D / f"mtrf_{y}.zip", params=dict(path=f"/{y}/{y}.zip"))
    for y in range(2015, 2025): get(B + "ver-curtailments", D / f"cut_{y}.zip", params=dict(path=f"/{y}/{y}.zip"))
    for y in range(2015, 2026): get(B + "generation-mix-historical", D / f"mix_{y}.csv", params=dict(path=f"/GenMix_{y}.csv"))
    get(B + "generation-mix-historical", D / f"mix_2026.csv", params=dict(path="/SPP/GenMixYTD_SPP.csv"))
    for m in pd.date_range("2020-11-01", today, freq="MS"): get(NYU + f"btmdaforecast/{m:%Y%m%d}btmdaforecast_csv.zip", D / f"nyf_{m:%Y%m}.zip"); get(NYU + f"btmactualforecast/{m:%Y%m%d}BTMEstimatedActual_csv.zip", D / f"nya_{m:%Y%m}.zip")
    for d in pd.date_range("2025-01-01", today - pd.Timedelta(days=1)): get(B + "midterm-resource-forecast", D / f"mtrf_{d:%Y%m%d}.csv", params=dict(path=f"/{d:%Y/%m/%d}/OP-MTRF-{d:%Y%m%d}0700.csv")); get(B + "ver-curtailments", D / f"cut_{d:%Y%m%d}.csv", params=dict(path=f"/{d:%Y/%m}/VER-Curtailments-{d:%Y%m%d}.csv"))
    print("done; missing", len(bad), bad[:30])


def files(tag, want):
    """Every stored csv of one kind: (name, bytes)."""
    for p in sorted(D.glob(f"{tag}_*.zip")):
        z = zipfile.ZipFile(p)
        for n in z.namelist():
            if n.lower().endswith(".csv") and want(n): yield n, z.read(n), z.getinfo(n).date_time
    for p in sorted(D.glob(f"{tag}_*.csv")): yield p.name, p.read_bytes(), None


def load():
    F, A, C = [], [], []; num = lambda v: pd.to_numeric(v, errors="coerce"); hour = lambda t: dict(d=t.dt.normalize(), hr=t.dt.hour)
    for n, b, _ in files("mtrf", lambda n: n[-8:-4] == "0700"):
        iss = pd.Timestamp(n[-16:-8]) if "OP-" in n else pd.Timestamp(n[5:13]); x = pd.read_csv(io.BytesIO(b)); x.columns = [c.strip() for c in x.columns]
        if "BAA" in x: x = x[x.BAA.astype(str).str.strip() == "SPP"]
        t = pd.to_datetime(x["Interval"], format="mixed") - pd.Timedelta(hours=1); h = (t.dt.normalize() - iss).dt.days
        for k, u in (("Wind Forecast MW", "wind"), ("Solar Forecast MW", "sun")): c = k if k in x else "Forecast MW" if u == "wind" else None; F += [pd.DataFrame(dict(u="Southwest Power Pool " + u, h=h, v=num(x[c]), **hour(t)))] if c else []      # one unnamed column until July 2017: wind
    for p in sorted(D.glob("mix_*.csv")):
        x = pd.read_csv(p, low_memory=False); x.columns = [c.strip() for c in x.columns]
        if "BAA" in x: x = x[x.BAA.astype(str).str.strip() == "SPP"]
        t = pd.to_datetime(x[x.columns[0]], format="mixed", utc=True).dt.tz_convert("America/Chicago").dt.tz_localize(None)      # intervals are named by their start
        for k, u in (("Wind", "wind"), ("Solar", "sun")): c = [q for q in x.columns if q.startswith(k) and ("Market" in q or "Self" in q or q == k)]; v = sum(num(x[q]).fillna(0) for q in c).where(x[c].notna().any(axis=1)); A.append(pd.DataFrame(dict(u="Southwest Power Pool " + u, v=v, **hour(t))).groupby(["u", "d", "hr"]).v.agg(["mean", "size"]).reset_index())
        print(p.name, len(x), c, flush=True)
    for n, b, _ in files("cut", lambda n: True):
        x = pd.read_csv(io.BytesIO(b)); x.columns = [c.strip() for c in x.columns]
        if "BAA" in x: x = x[x.BAA.astype(str).str.strip() == "SPP"]
        t = pd.to_datetime(x[x.columns[0]], format="mixed") - pd.Timedelta(minutes=5)
        for k, u in (("Wind", "wind"), ("Solar", "sun")):
            c = [q for q in x.columns if q.startswith(k) and q.endswith("Curtailments")]      # "CurtailedForEnergy" is a part of the redispatch figure in every hour, not an extra
            if c: C.append(pd.DataFrame(dict(u="Southwest Power Pool " + u, cut=sum(num(x[q]).fillna(0) for q in c), **hour(t))).groupby(["u", "d", "hr"]).cut.mean().reset_index())
    A = pd.concat(A).groupby(["u", "d", "hr"]).agg(net=("mean", "mean"), size=("size", "sum")).reset_index(); A = A[A["size"] >= 10].drop(columns="size"); C = pd.concat(C).groupby(["u", "d", "hr"]).cut.mean().reset_index(); A = A.merge(C, how="left"); A["v"] = A.net + A.cut.fillna(0); A["known_cut"] = A.cut.notna()
    for n, b, dt in files("nyf", lambda n: True):
        x = pd.read_csv(io.BytesIO(b)); t = pd.to_datetime(x["Time Stamp"], format="mixed"); d0 = pd.Timestamp(Path(n).name[:8])
        if dt and pd.Timestamp(*dt) > d0: continue      # posted after the day began: not a forecast
        F.append(pd.DataFrame(dict(u=x["Zone Name"].str.strip().map(ZN), h=1, v=num(x["MW Value"]), **hour(t))))
    N = []
    for n, b, _ in files("nya", lambda n: True): x = pd.read_csv(io.BytesIO(b)); t = pd.to_datetime(x["Time Stamp"], format="mixed"); N.append(pd.DataFrame(dict(u=x["Zone Name"].str.strip().map(ZN), v=num(x["MW Value"]), **hour(t))))
    A = pd.concat([A, pd.concat(N).dropna(subset=["u"]).groupby(["u", "d", "hr"]).v.mean().reset_index()]); F = pd.concat(F).dropna(subset=["u"]); F = F[F.h.isin(HS)].groupby(["u", "h", "d", "hr"]).v.mean().reset_index(); F.to_parquet(D / "f.parquet"); A.to_parquet(D / "a.parquet"); print(F.groupby(["u", "h"]).d.agg(["min", "max", "nunique"]).to_string()); print(A.groupby("u").agg(first=("d", "min"), last=("d", "max"), days=("d", "nunique")).to_string())


def grid(x): return x.pivot_table(index="d", columns="hr", values="v").reindex(index=DAYS, columns=range(24)).values.astype("float64")


def table(kind, h, col="v", late=0):
    """kind wind or sun. New York's estimate of what its roofs made comes a day later, so everything there is one day older still."""
    F, A = pd.read_parquet(D / "f.parquet"), pd.read_parquet(D / "a.parquet"); A = A.assign(v=A[col].fillna(A.v) if col != "v" else A.v); us = [u for u in sorted(A.u.unique()) if (u.endswith("wind") if kind == "wind" else not u.endswith("wind")) and (h == 1 or u.startswith("South"))]; V = {}
    for u in us: V[u] = [grid(A[A.u == u]), grid(F[(F.u == u) & (F.h == h)])]
    return E.panel(V, DAYS, hold=h - 1 + (kind == "sun" and h == 1) + late)


def run():
    for kind in ("sun", "wind"):
        for h in HS:
            if (D / f"scored_{kind}_{h}.parquet").exists(): continue
            T = table(kind, h); print(kind, h, len(T), T.groupby("c").d.min().to_dict(), flush=True); s = "2017-01-01" if kind == "wind" and h < 3 else "2018-07-01" if kind == "wind" else "2022-01-01"; Q = E.walk(T, pd.date_range(s, "2026-07-01", freq="6MS"), cap=600_000, drop=12); Q["dh"] = h; Q.to_parquet(D / f"scored_{kind}_{h}.parquet"); print(one(Q), flush=True)
    report()


def attack(kind="sun", h=1, late=7):
    """Try to break it: output and misses arrive a week later still."""
    B = pd.read_parquet(D / f"scored_{kind}_{h}.parquet"); Q = E.walk(table(kind, int(h), late=int(late)), pd.date_range("2022-01-01", "2026-07-01", freq="6MS"), cap=600_000, drop=12).merge(B[["c", "d", "h", "lean"]].rename(columns=dict(lean="lean0")), on=["c", "d", "h"]); Q["lean"] = Q.lean0; r = one(Q); OUT.with_name("uswind_attack.json").write_text(json.dumps({f"{kind}_{h}_late_{late}": r}, indent=1)); print({k: r[k] for k in ("n", "vs_official", "vs_lean", "official_pct", "our_pct")}, {c: v["vs_official"][0] for c, v in r["units"].items()})


def one(Q):
    Q = Q.reset_index(drop=True); e = {k: ((Q[k] - Q.a).abs() / Q.groupby("c").a.transform("mean")).values for k in ("mid", "f", "lean")}; wk = ((Q.d - pd.Timestamp("2015-01-05")).dt.days // 7).values
    b = lambda i: dict(n=int(i.sum()), days=int(Q.d[i].nunique()), vs_official=blocks(e["mid"][i], e["f"][i], wk[i]), vs_lean=blocks(e["mid"][i], e["lean"][i], wk[i]), official_pct=round(float(e["f"][i].mean() * 100), 2), our_pct=round(float(e["mid"][i].mean() * 100), 2)); r = b(np.ones(len(Q), bool)); r["by_year"] = {int(y): b((Q.d.dt.year == y).values) for y in sorted(Q.d.dt.year.unique())}; r["units"] = {c: b((Q.c == c).values) for c in sorted(Q.c.unique())}
    a = pd.read_parquet(D / "a.parquet"); a = a[a.u.str.startswith("South")][["u", "d", "hr", "net", "known_cut"]].rename(columns=dict(u="c", hr="h")); q = Q.merge(a, on=["c", "d", "h"], how="left"); i = q.net.notna().values
    if i.any(): z = Q.groupby("c").a.transform("mean").values; n = {k: (np.abs(q[k] - q.net) / z).values for k in ("mid", "f", "lean")}; r["against_what_was_let_through"] = [blocks(n["mid"][i], n["f"][i], wk[i]), blocks(n["mid"][i], n["lean"][i], wk[i])]; r["curtailed_share"] = round(float(1 - q.net[i].sum() / Q.a[i].sum()), 4)
    r["inside"] = round(float(((Q.a >= np.minimum(Q.lo, Q.hi)) & (Q.a <= np.maximum(Q.lo, Q.hi))).mean()), 4); r["pass"] = bool(r["vs_official"][1] > 0 and r["vs_lean"][1] > 0); return r


def report():
    R = {f"{k}_{h}": one(pd.read_parquet(p)) for k in ("wind", "sun") for h in HS if (p := D / f"scored_{k}_{h}.parquet").exists()}; OUT.write_text(json.dumps(R, indent=1))
    for k, v in R.items(): print(k, {q: v.get(q) for q in ("n", "days", "vs_official", "vs_lean", "official_pct", "our_pct", "inside", "against_what_was_let_through", "curtailed_share", "pass")}, "\n   years", {y: x["vs_official"][0] for y, x in v["by_year"].items()}, "\n   places", {c: x["vs_official"] for c, x in v["units"].items()})


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
