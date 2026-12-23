"""Homes without power, county by county: Oak Ridge's EAGLE-I records boiled down to one row a county and day (Claude, 2026-12-22).

python -m augur.outagedata get              the authors' own open copy (figshare 24237376, 2014 to 2025), checked against its published fingerprints
python -m augur.outagedata grid 2018 ...    a table of counties by 15-minute steps (UTC): customers out, -1 no row, -2 a row without a number"""
from __future__ import annotations
import hashlib, json, sys, time, urllib.request as U
from pathlib import Path
from .paths import DATA

D = DATA / "outage"; H = {"User-Agent": "ResearchClient/1.0"}; API = "https://api.figshare.com/v2/articles/24237376"


def get(*years):
    """One file at a time, each in its own folder, kept only if the published md5 matches."""
    fs = json.loads(U.urlopen(U.Request(API, headers=H), timeout=60).read())["files"]
    want = ["MCC.csv", "DQI.csv", "coverage_history.csv"] + [f"eaglei_outages_{y}.csv" for y in years or range(2025, 2013, -1)]
    for n in want:
        f = next(x for x in fs if x["name"] == n); to = D / "eaglei" / Path(n).stem / n; to.parent.mkdir(parents=True, exist_ok=True)
        if to.exists(): continue
        for k in range(5):
            try:
                t = time.time(); h = hashlib.md5(); part = to.with_suffix(".part")
                with U.urlopen(U.Request(f["download_url"], headers=H), timeout=120) as r, open(part, "wb") as o:
                    while b := r.read(1 << 20): o.write(b); h.update(b)
                if h.hexdigest() != f["computed_md5"]: raise IOError("fingerprint differs")
                part.replace(to); print(n, f["size"] >> 20, "MB", f"{time.time() - t:.0f}s", flush=True); break
            except Exception as e: print("retry", n, e, flush=True); time.sleep(20 * (k + 1))


def fips():
    """Lower 48 states and DC, 2020 borders (Connecticut's old counties, as in the outage files)."""
    import pandas as pd
    C = pd.read_csv(D / "geo/CenPop2020_Mean_CO.txt", encoding="utf-8-sig"); C["fips"] = C.STATEFP * 1000 + C.COUNTYFP; C = C[~C.STATEFP.isin([2, 15, 72])]; C = C.rename(columns=dict(COUNAME="county", STNAME="state", POPULATION="pop", LATITUDE="lat", LONGITUDE="lon")); return C[["fips", "county", "state", "pop", "lat", "lon"]].sort_values("fips").reset_index(drop=True)


def zone(F):
    """Hours behind UTC, standard time. States by their main clock, the split ones by longitude (good to a county or two at the edge)."""
    import numpy as np
    st = F.fips.values // 1000; lo = F.lon.values; la = F.lat.values; Z = np.full(len(F), 6); Z[np.isin(st, [9, 10, 11, 13, 23, 24, 25, 33, 34, 36, 37, 39, 42, 44, 45, 50, 51, 54, 26, 18])] = 5; Z[np.isin(st, [4, 8, 30, 35, 49, 56, 16])] = 7; Z[np.isin(st, [6, 32, 41, 53])] = 8; cut = lambda s, x, a, b: np.where(st == s, np.where(lo > x, a, b), Z)
    for s, x, a, b in ((12, -85.1, 5, 6), (21, -86.0, 5, 6), (47, -85.3, 5, 6), (31, -101.0, 6, 7), (20, -101.4, 6, 7), (46, -100.7, 6, 7), (38, -101.8, 6, 7), (48, -104.9, 6, 7)): Z = cut(s, x, a, b)
    Z[np.isin(F.fips.values, [18089, 18127, 18091, 18111, 18073, 18163, 18129, 18051, 18173, 18147, 18123, 26043, 26053, 26071, 26109])] = 6; Z[(st == 16) & (la > 45.5)] = 8; Z[F.fips.values == 41045] = 7; return Z


def grid(y):
    import numpy as np, pyarrow as pa, pyarrow.csv as pc
    F = fips().fips.values; n = 96 * (366 if y % 4 == 0 else 365); t0 = np.datetime64(f"{y}-01-01", "s").astype("int64"); G = np.full((len(F), n), -1, "int32"); out = [0, 0, 0]; odd = set()
    names = ["fips", "county", "state", "n", "t"] + (["tot"] if y == 2024 else [])
    R = pc.open_csv(D / f"eaglei/eaglei_outages_{y}/eaglei_outages_{y}.csv", read_options=pc.ReadOptions(column_names=names, skip_rows=1, block_size=32 << 20, use_threads=False), convert_options=pc.ConvertOptions(column_types=dict(fips=pa.int64(), n=pa.float64(), t=pa.string(), tot=pa.float64()), include_columns=["fips", "n", "t"] + (["tot"] if y == 2024 else []), strings_can_be_null=True)); T = {}
    for b in R:
        f = b["fips"].to_numpy(zero_copy_only=False); t = b["t"].dictionary_encode(); c = np.array([np.datetime64(str(x).replace(" ", "T"), "s").astype("int64") for x in t.dictionary]); s = (c[t.indices.to_numpy()] - t0) // 900; v = b["n"].to_numpy(zero_copy_only=False)
        i = np.searchsorted(F, f).clip(0, len(F) - 1); ok = (F[i] == f) & (s >= 0) & (s < n); out[0] += len(f); out[1] += int((~ok).sum()); odd |= set(np.unique(f[~ok]).tolist()); z = np.where(np.isnan(v), -2, v).astype("int32"); i, s, z = i[ok], s[ok], z[ok]; out[2] += int((G[i, s] >= 0).sum()); np.maximum.at(G, (i, s), np.where(z == -2, -1, z)); k = (z == -2) & (G[i, s] < 0); G[i[k], s[k]] = -2
        if y == 2024: u, j = np.unique(f, return_index=True); T.update(zip(u.tolist(), b["tot"].to_numpy(zero_copy_only=False)[j].tolist()))
    (D / "grid").mkdir(exist_ok=True); np.save(D / f"grid/{y}.npy", G)
    if T: (D / "grid/customers_2024.json").write_text(json.dumps(T))
    print(y, "rows", out[0], "not used", out[1], "twice", out[2], "blank", int((G == -2).sum()), "odd codes", len(odd), sorted(odd)[:12], flush=True)


if __name__ == "__main__":
    dict(get=get, grid=lambda *a: [grid(y) for y in a])[sys.argv[1]](*map(int, sys.argv[2:]))
