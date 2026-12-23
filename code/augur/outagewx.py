"""What NOAA's 3 km storm model said the evening before, county by county (HRRR, 00Z run: 7 pm Eastern standard time, complete before 02Z; Claude, 2026-12-22).

python -m augur.outagewx land               county pixels, forest and town share of the land, height
python -m augur.outagewx fetch 0 2          months 0, 2, 4 ... of 2018-07 to 2025-12 (two copies run side by side), one file a month in AUGUR_DATA/outage/wx

A day runs from midnight to midnight, local standard time (forecast hours 5-29 in the East, 8-32 on the Pacific). ev_ columns: from the run's start to that midnight.
g = gust, w = strongest 10 m wind within each hour (m/s); _m average over the county, _x highest pixel, _c around where people live; p, sn, ice = rain, snow (as water), freezing rain (mm)."""
from __future__ import annotations
import sys, time, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
from .outagedata import D, H, fips, zone

B = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/"; NY, NX = 1059, 1799; W = D / "wx"
ACC = dict(p=":APCP:surface:0-", sn=":WEASD:surface:0-", ice=":FRZR:surface:0-"); HOUR = dict(g=":GUST:surface:", w=":WIND:10 m above ground:", l=":LTNG:entire atmosphere"); AT = {6: dict(sd=":SNOD:surface:", soil=":MSTAV:"), 12: dict(t12=":TMP:2 m above"), 18: dict(t18=":TMP:2 m above", cape18=":CAPE:surface:"), 21: dict(cape21=":CAPE:surface:"), 24: dict(t24=":TMP:2 m above", cape24=":CAPE:surface:")}


def get(u, h=None, tries=5):
    for k in range(tries):
        try: return U.urlopen(U.Request(B + u, headers={**H, **(h or {})}), timeout=60).read()
        except Exception as e:
            if getattr(e, "code", 0) == 404: return None
            time.sleep(2 * (k + 1))


def grab(day, f, want):
    """Raw messages of one forecast hour, {name: bytes}; fields next to each other in the file come in one request."""
    u = f"hrrr.{day:%Y%m%d}/conus/hrrr.t00z.wrfsfcf{f:02d}.grib2"; x = get(u + ".idx")
    if x is None: return {}
    L = x.decode().splitlines(); of = [int(l.split(":")[1]) for l in L] + [0]; R = {}
    for n, k in want.items():
        i = next((i for i, l in enumerate(L) if k in l), None)
        if i is not None: R[n] = get(u, {"Range": f"bytes={of[i]}-{of[i + 1] - 1 if of[i + 1] else ''}"})
    return R


def dec(b):
    import eccodes as E
    if not b: return None
    try: g = E.codes_new_from_message(b); v = E.codes_get_values(g); E.codes_release(g)
    except Exception: return None
    return np.where(v > 9000, 0, v).astype("float32") if v.size == NY * NX else None


def pixels():
    """Counties ordered by clock (so each clock is one slice); the pixels inside each border, and the 5 x 5 pixels around where its people live."""
    p = D / "geo/pixels.npz"
    if p.exists(): z = np.load(p); return {k: z[k] for k in z.files}
    import io, zipfile, shapefile, shapely
    from shapely.geometry import shape
    F = fips(); F["off"] = zone(F); F = F.sort_values(["off", "fips"]).reset_index(drop=True); z = zipfile.ZipFile(D / "geo/cb_2020_us_county_5m.zip"); n = "cb_2020_us_county_5m"; r = shapefile.Reader(**{k: io.BytesIO(z.read(f"{n}.{k}")) for k in ("shp", "dbf", "shx")}); P = {int(s.record["GEOID"]): shape(s.shape.__geo_interface__) for s in r.iterShapeRecords()}
    LL = np.load(D / "geo/hrrr_latlon.npy"); T = shapely.STRtree([P[f] for f in F.fips]); pt, co = T.query(shapely.points(LL[:, 1], LL[:, 0]), predicate="intersects"); o = np.lexsort((pt, co)); pt, co = pt[o], co[o]; cos = np.cos(np.radians(LL[:, 0])); ix, st, cen, k = [], [], [], 0
    for c, (la, lo) in enumerate(zip(F.lat, F.lon)):
        j = int(np.argmin((LL[:, 0] - la) ** 2 + ((LL[:, 1] - lo) * np.cos(np.radians(la))) ** 2)); a, b = np.searchsorted(co, [c, c + 1]); q = pt[a:b] if b > a else np.array([j]); ix.append(q); st.append(k); k += len(q); y, x = divmod(j, NX); y, x = np.clip(y, 2, NY - 3), np.clip(x, 2, NX - 3); cen.append((np.arange(y - 2, y + 3)[:, None] * NX + np.arange(x - 2, x + 3)).ravel())
    Z = dict(fips=F.fips.values, off=F.off.values, ix=np.concatenate(ix), st=np.array(st), n=np.array([len(q) for q in ix]), cen=np.array(cen)); np.savez(p, **Z); return Z


def land():
    Z = pixels(); d = pd.Timestamp("2024-07-15"); R = {k: dec(v) for k, v in grab(d, 6, dict(v=":VGTYP:surface:", h=":HGT:surface:")).items()}; v = R["v"][Z["ix"]]; f = lambda m: np.add.reduceat(m.astype("float32"), Z["st"]) / Z["n"]
    pd.DataFrame(dict(fips=Z["fips"], off=Z["off"], px=Z["n"], forest=f(np.isin(v, [1, 2, 3, 4, 5])), wood=f(v == 8), town=f(v == 13), farm=f(np.isin(v, [12, 14])), height=f(R["h"][Z["ix"]]))).to_parquet(D / "geo/land.parquet"); print("counties", len(Z["fips"]), "pixels", len(Z["ix"]), "smallest", Z["n"].min())


def one(day, Z, ex):
    ix, st, n, cen, off = Z["ix"], Z["st"], Z["n"], Z["cen"], Z["off"]; C = len(n); mean = lambda z: np.add.reduceat(z, st) / n; top = lambda z: np.maximum.reduceat(z, st); po = np.repeat(off, n); M, V, Q, hg, hrs = {}, {}, {}, np.zeros((33, C), "float32"), np.zeros(C, int)
    sl = {o: (slice(*np.searchsorted(po, [o, o + 1])), slice(*np.searchsorted(off, [o, o + 1]))) for o in (5, 6, 7, 8)}; hw = np.zeros((33, C), "float32"); lt = np.zeros(C, "float32")
    want = {f: {**HOUR, **(ACC if f in (5, 6, 7, 8, 29, 30, 31, 32) else {}), **AT.get(f, {})} for f in range(1, 33)}
    for f, R in zip(want, ex.map(lambda f: grab(day, f, want[f]), want)):
        for k, b in R.items():
            v = dec(b)
            if v is None: continue
            z, c = v[ix], v[cen].mean(1)
            if k in ("g", "w"):
                (hg if k == "g" else hw)[f] = mean(z)
                for o, (s, q) in sl.items():
                    a = "" if (o <= f if k == "g" else o < f) and f <= o + 24 else "ev_" if f <= o else None
                    if a is None: continue
                    if a + k not in M: M[a + k], V[a + k] = np.zeros(len(ix), "float32"), np.zeros(C, "float32")
                    np.maximum(M[a + k][s], z[s], out=M[a + k][s]); np.maximum(V[a + k][q], c[q], out=V[a + k][q])
                    if k == "g" and a == "": hrs[q] += 1
            elif k == "l":
                a = mean(z); inn = (off < f) & (f <= off + 24); lt += np.where(inn, a, 0); x = top(z); Q["l_x"] = np.maximum(Q.get("l_x", 0), np.where(inn, x, 0))
            elif k in ACC:
                for o, (s, q) in sl.items():
                    if f == o: M.setdefault("0" + k, np.zeros(len(ix), "float32"))[s] = z[s]
                    if f == o + 24: M.setdefault("1" + k, np.full(len(ix), np.nan, "float32"))[s] = z[s]
            else: Q[k] = mean(z)
    if (hrs < 20).any(): return None, None
    for k in ("g", "w", "ev_g", "ev_w"): Q[k + "_m"], Q[k + "_x"], Q[k + "_c"] = mean(M[k]), top(M[k]), V[k]
    for c in (15, 18, 22, 26): Q[f"g_{c}"] = mean((M["g"] >= c).astype("float32"))
    for c in (10, 14, 18): Q[f"w_{c}"] = mean((M["w"] >= c).astype("float32"))
    for k in ACC:
        if "0" + k in M and "1" + k in M: d = np.maximum(M["1" + k] - M["0" + k], 0); Q[k + "_m"], Q[k + "_x"], Q["ev_" + k] = mean(d), top(d), mean(M["0" + k])
    f = np.arange(33)[:, None]; inn = (f >= off) & (f <= off + 24); hh = np.where(inn, hg, 0)
    for c in (12, 15, 19): Q[f"hours_{c}"] = (hh >= c).sum(0).astype("float32")
    Q["g_hr"] = (hh.argmax(0) - off).astype("float32"); Q["l_sum"] = lt; T = pd.DataFrame({k: np.asarray(v, "float32") for k, v in Q.items()}); T.insert(0, "fips", Z["fips"].astype("int32")); T.insert(1, "day", day); T["hrs"] = hrs.astype("int8"); return T, np.stack([hg, hw]).clip(0, 63).__mul__(4).round().astype("uint8")


def fetch(k, of, last="2025-12"):
    W.mkdir(parents=True, exist_ok=True); Z = pixels()
    with ThreadPoolExecutor(12) as ex:
        for m in list(pd.period_range("2018-07", last, freq="M"))[::-1][k::of]:
            o = W / f"{m}.parquet"
            if o.exists(): continue
            t = time.time(); L, S = [], {}; days = pd.date_range(max(m.start_time, pd.Timestamp("2018-07-13")), m.end_time.normalize())
            for d in days:
                x, h = one(d, Z, ex)
                if x is not None: L.append(x); S[f"{d:%Y%m%d}"] = h
            if L: pd.concat(L, ignore_index=True).to_parquet(o); np.savez_compressed(W / f"hourly_{m}.npz", **S)
            print(m, len(L), "of", len(days), f"days {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    land() if sys.argv[1] == "land" else fetch(int(sys.argv[2]), int(sys.argv[3]))
