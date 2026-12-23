"""Shared helpers: the storm map squares, distances, the names of the storm outlook levels."""
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "misses"; D.mkdir(parents=True, exist_ok=True)
CAT = dict(TSTM=1, MRGL=2, SLGT=3, ENH=4, MDT=5, HIGH=6)


def shp(p):
    import shapefile
    from shapely.geometry import shape
    z = zipfile.ZipFile(p); n = [i for i in z.namelist() if i.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(n + ".shp")), dbf=io.BytesIO(z.read(n + ".dbf")), shx=io.BytesIO(z.read(n + ".shx")))
    for s in r.iterShapeRecords():
        yield s.record.as_dict(), (shape(s.shape.__geo_interface__) if s.shape.points else None)


def xyz(lat, lon):
    a, b = np.radians(lat), np.radians(lon); return np.c_[np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)]


chord = lambda km: 2 * np.sin(km / 6371 / 2)


def grid():
    from scipy.spatial import cKDTree
    p = D / "grid.parquet"
    if p.exists(): return pd.read_parquet(p)
    rows = [(i, j, la, lo) for i, la in enumerate(np.arange(24.7, 49.6, .72)) for j, lo in enumerate(np.arange(-124.8, -66.8, .72 / np.cos(np.radians(la))))]
    G = pd.DataFrame(rows, columns=["i", "j", "lat", "lon"]); R = reports(); R = R[R.t < "2013-01-01"]
    n = cKDTree(xyz(R.lat, R.lon)).query_ball_point(xyz(G.lat, G.lon), chord(R0), return_length=True); G = G[n >= 5].reset_index(drop=True); G.to_parquet(p); return G


def outlooks(G, kind, cycles):
    """day -> cells x (T, W, H chance, hatched, category), from the wanted issue only."""
    import shapely
    pts = shapely.points(G.lon.values, G.lat.values); O = {}
    for f in sorted(glob.glob(str(D / f"spc/{kind}_*.zip"))):
        for r, g in shp(f):
            if r["CYCLE"] not in cycles: continue
            d = pd.Timestamp(r["EXPIRE"][:8]) - pd.Timedelta(days=1); a = O.setdefault((d, r["CYCLE"]), np.zeros((len(G), 5), "float32"))
            if g is None: continue
            k, th = r["CATEGORY"], r["THRESHOLD"]
            c = {"TORNADO": 0, "WIND": 1, "HAIL": 2, "CATEGORICAL": 4}.get(k)
            if c is None: continue
            v = CAT.get(th, 0) if c == 4 else (float(th) if th[:1] == "0" else 1.0)
            if c != 4 and th[:1] != "0": c = 3
            shapely.prepare(g); m = shapely.contains(g, pts); a[m, c] = np.maximum(a[m, c], v)
    return O
