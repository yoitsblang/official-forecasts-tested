"""NOAA's 3 km storm model (HRRR, 00Z run, done before 02Z) boiled down to the 1,342 storm map squares (Claude, 2026-12-22).

python -m augur.hrrr fetch 0 3      months 0, 3, 6 ... of the archive (three copies run side by side), one file a month in AUGUR_DATA/misses/hrrr
Each row: one square and storm day (12Z to 12Z). Rotation, hail size and lightning are the largest hourly value over the 24 hours; the air (CAPE, spin, shear) is at 00Z."""
from __future__ import annotations
import sys, threading, time, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "misses/hrrr"; B = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/"; H = {"User-Agent": "ResearchClient/1.0"}; NY, NX = 1059, 1799; LOCK = threading.Lock()      # the decoder breaks when two threads use it at once
HOURLY = dict(uh=":MXUPHL:5000-2000 m", ul=":MXUPHL:2000-0 m", hail=":HAIL:0.1 sigma", ltg=":LTNG:entire"); ENV = dict(cape=":CAPE:surface", cin=":CIN:surface", srh=":HLCY:1000-0 m", us=":VUCSH:0-6000 m", vs=":VVCSH:0-6000 m"); CUT = dict(uh=(25, 75, 150), ul=(10, 25, 50), hail=(.0127, .0254, .0508), ltg=(.5, 2, 5))


def get(u, h=None, tries=4):
    for k in range(tries):
        try: return U.urlopen(U.Request(B + u, headers={**H, **(h or {})}), timeout=60).read()
        except Exception as e:
            if getattr(e, "code", 0) == 404: return None
            time.sleep(1.5 * (k + 1))


def grab(day, f, want):
    """{name: field} for one forecast hour."""
    import eccodes as E
    u = f"hrrr.{day:%Y%m%d}/conus/hrrr.t00z.wrfsfcf{f:02d}.grib2"; x = get(u + ".idx")
    if x is None: return {}
    L = x.decode().splitlines(); of = [int(l.split(":")[1]) for l in L] + [0]; R = {}
    for n, k in want.items():
        i = next((i for i, l in enumerate(L) if k in l), None)
        if i is None: continue
        b = get(u, {"Range": f"bytes={of[i]}-{of[i + 1] - 1 if of[i + 1] else ''}"})
        if not b: continue
        try:
            with LOCK: g = E.codes_new_from_message(b); v = E.codes_get_values(g); E.codes_release(g)
            if v.size == NY * NX: R[n] = np.where(v > 9000, 0, v).astype("float32")
        except Exception: pass
    return R


def cells():
    """Pixels within 40.2 km of each square's centre."""
    n = np.sin(np.radians(38.5)); F = np.cos(np.radians(38.5)) * np.tan(np.pi / 4 + np.radians(38.5) / 2) ** n / n
    def p(lon, lat): r = 6371229 * F / np.tan(np.pi / 4 + np.radians(lat) / 2) ** n; t = n * np.radians((np.asarray(lon) - 262.5 + 180) % 360 - 180); return r * np.sin(t), -r * np.cos(t)      # tangent Lambert cone, as in the files
    G = pd.read_parquet(D.parent / "grid.parquet"); x0, y0 = p(237.280472, 21.138123); x, y = p(G.lon.values, G.lat.values); cx, cy = (x - x0) / 3000, (y - y0) / 3000; ix, pt = [], []
    for a, b in zip(cx, cy):
        i = np.arange(max(0, int(a) - 15), min(NX, int(a) + 16)); j = np.arange(max(0, int(b) - 15), min(NY, int(b) + 16)); I, J = np.meshgrid(i, j); m = np.hypot(I - a, J - b) <= 40.2 / 3; pt.append(sum(map(len, ix))); ix.append((J[m] * NX + I[m]).ravel())
    n = np.array([len(k) for k in ix]); assert n.min() > 0; return np.concatenate(ix), np.array(pt), n


def one(day, C, ex):
    ix, pt, n = C; M, hrs, when = {}, 0, None
    for f, R in zip(range(13, 37), ex.map(lambda f: grab(day, f, {**HOURLY, **(ENV if f == 24 else {})}), range(13, 37))):
        if "uh" not in R: continue
        hrs += 1
        for k in HOURLY:
            if k in R:
                if k == "uh": when = np.full(NY * NX, 0, "int8") if when is None else when; up = R[k] > M.get(k, np.zeros(1, "float32")); when = np.where(up & (R[k] > 25), f, when).astype("int8")
                M[k] = np.maximum(M[k], R[k]) if k in M else R[k]
        if f == 24 and all(k in R for k in ENV):
            sh = np.hypot(R["us"], R["vs"]); M[f"cape{f}"], M[f"cin{f}"], M[f"srh{f}"], M[f"sh{f}"] = R["cape"], R["cin"], R["srh"], sh; M[f"stp{f}"] = np.clip(R["cape"] / 1500, 0, 5) * np.clip(R["srh"] / 150, 0, 6) * np.where(sh < 12.5, 0, np.clip(sh / 20, 0, 1.5)) * np.clip((200 + R["cin"]) / 150, 0, 1)
    if hrs < 20: return None
    q = {"cell": np.arange(len(n), dtype="int16"), "hrs": np.full(len(n), hrs, "int8")}
    for k, v in M.items():
        z = v[ix]; q[f"{k}_max"] = np.maximum.reduceat(z, pt); q[f"{k}_mean"] = np.add.reduceat(z, pt) / n
        for c in CUT.get(k, ()): q[f"{k}_{c}"] = (np.add.reduceat((z >= c).astype("float32"), pt) / n).astype("float32")
    q["uh_hr"] = np.maximum.reduceat(when[ix], pt); return pd.DataFrame(q).assign(d=day)


def fetch(k, of):
    D.mkdir(exist_ok=True); C = cells(); ms = list(pd.period_range("2018-07", "2026-12", freq="M"))[::-1][k::of]
    with ThreadPoolExecutor(12) as ex:
        for m in ms:
            o = D / f"{m}.parquet"
            if o.exists(): continue
            t = time.time(); L = []
            for d in pd.date_range(max(m.start_time, pd.Timestamp("2018-07-13")), min(m.end_time.normalize(), pd.Timestamp("2026-12-19"))):
                x = one(d, C, ex)
                if x is not None: L.append(x)
                if d.day % 10 == 0: print(d.date(), len(L), f"{time.time() - t:.0f}s", flush=True)
            if L: pd.concat(L).to_parquet(o)
            print(m, len(L), f"days {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    fetch(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == "fetch" else None
