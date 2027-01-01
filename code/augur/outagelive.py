"""Tonight's chance that tomorrow at least 5% (or 20%) of a county's homes lose power: the frozen weather-only model of augur.outage, run live (Claude, 2026-12-22).

python -m augur.outagelive check 2025-12-17   rebuilds an archived day from the live sources and compares every input with the tested table
python -m augur.outagelive call               tonight's 00Z storm model run (complete about 8:35 pm Eastern standard time) -> seals ledger/outagecalls/<day>.json; never for a day that has begun
python -m augur.outagelive show               the book, seals checked, the highest chances of the newest day
python -m augur.outagelive score              once Oak Ridge posts the year's outage file (2025's came in February 2026): ours beside the usual rate and the gust formula

The evening's outage readings are not used: no open live feed covers the country. Trained on 2018 to 2023, passed on 2024 and 2025 (research/outage/RESULT.md)."""
from __future__ import annotations
import hashlib, json, sys, time, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from .outagedata import D, H, fips

BOOK = Path(__file__).resolve().parent.parent / "ledger/outagecalls"; SPC = "https://www.spc.noaa.gov/products/outlook/archive/{y}/day2otlk_{k}_{n}.nolyr.geojson"; CATS = dict(TSTM=1, MRGL=2, SLGT=3, ENH=4, MDT=5, HIGH=6)


def outlook(day, F):
    """The Storm Prediction Center's day-ahead outlook (issue of about 17:30Z the day before, else 07Z), as in the tested table: tornado, wind, hail chance and category at each county's centre of population."""
    import shapely
    from shapely.geometry import shape
    from .officialmiss import CAT
    pt = shapely.points(F.lon.values, F.lat.values); e = day - pd.Timedelta(days=1); A = np.full((4, len(F)), np.nan, "float32")
    for hh in ("1730", "0700", "0600"):
        try: J = {n: json.loads(U.urlopen(U.Request(SPC.format(y=e.year, k=f"{e:%Y%m%d}_{hh}", n=n), headers=H), timeout=60).read()) for n in ("torn", "wind", "hail", "cat")}
        except Exception: continue
        if not all(f["properties"]["VALID"][:8] == f"{day:%Y%m%d}" for j in J.values() for f in j["features"]): continue
        A[:] = 0
        for i, n in enumerate(("torn", "wind", "hail", "cat")):
            for f in J[n]["features"]:
                l = f["properties"]["LABEL"]; v = CAT.get(l, 0) if n == "cat" else float(l) if l[:1] == "0" else 0
                if not v or not f.get("geometry"): continue
                g = shapely.make_valid(shape(f["geometry"])); m = shapely.contains(g, pt); A[i, m] = np.maximum(A[i, m], v)
        return A, hh
    return A, None


def ref(day):
    """The year whose "years before" are on file. (2027-01-01) Oak Ridge publishes a finished year months later: until then the newest finished year on file stands for last year."""
    return min(day.year, max(int(f.stem[4:] if f.stem.startswith("agg_") else f.stem) for f in (D / "truth").glob("*") if f.suffix in (".npz", ".parquet")) + 1)


def inputs(day):
    """One row a county, the columns of the tested table that a live version can know."""
    from scipy.spatial import cKDTree
    from . import hrrr, outagewx as W
    from .officialmiss import xyz
    from .outage import LEV, more
    from .outagetab import around, customers, usual
    F = fips(); f = F.fips.values; N = customers(F); y = ref(day); Z = W.pixels()
    with ThreadPoolExecutor(12) as ex: X, _ = W.one(day, Z, ex); S = hrrr.one(day, hrrr.cells(), ex) if X is not None else None
    if X is None: return None, None
    Q = X.set_index("fips").loc[f].drop(columns="day").astype({"hrs": "float32"}); near = around(F, 100); lo = lambda p: np.log(np.clip(p, 1e-6, .9) / (1 - np.clip(p, 1e-6, .9)))
    for k in ("w_x", "w_m", "g_m", "g_18", "w_14", "l_sum", "l_x", "p_m", "ice_m", "sn_m"): Q["nb_" + k] = np.asarray(near @ np.nan_to_num(Q[k].values), "float32")
    for l in LEV: rc, rm = usual(y, l); Q[f"ra{l}"], Q[f"rm{l}"] = lo(rc).astype("float32"), lo(rm)[:, day.month - 1].astype("float32")
    G = pd.read_parquet("AUGUR_DATA/misses/grid.parquet"); dist, ne = cKDTree(xyz(G.lat, G.lon)).query(xyz(F.lat, F.lon)); far = dist * 6371 > 80
    for k in ("uh_max", "uh_75", "hail_max", "hail_0.0254", "stp24_max", "srh24_mean", "sh24_mean"): v = S.set_index("cell")[k].reindex(range(len(G))).values[ne].astype("float32") if S is not None and k in S else np.full(len(F), np.nan, "float32"); v[far] = np.nan; Q["s_" + k] = v
    A, hh = outlook(day, F)
    for i, k in enumerate(("spcT", "spcW", "spcH", "spcC")): Q[k] = A[i]
    L = pd.read_parquet(D / "geo/land.parquet").set_index("fips").loc[f]; w = 2 * np.pi * day.day_of_year / 365.25
    for k, v in dict(forest=L.forest, wood=L.wood, town=L.town, farm=L.farm, height=L.height, off=L.off, size=np.log10(N), dens=np.log10(N / (L.px.values * 9)), lat=F.lat.values, lon=F.lon.values, sin=np.sin(w), cos=np.cos(w), weekend=float(day.day_of_week >= 5), v4=1.).items(): Q[k] = np.asarray(v, "float32") if np.ndim(v) else np.float32(v)
    Q["cust"] = N.astype("float32"); return more(Q.reset_index(), y), hh


def kept(name):
    """A saved model. The tested ones were saved by a program whose main module was augur.outage, so their formula class is looked up under __main__."""
    import joblib
    from .outage import MOD, Line
    sys.modules["__main__"].Line = Line; return joblib.load(MOD / name)


def chances(T):
    """The frozen model of the test: five weather-only models averaged, blended with the gust formula. Also the two rivals."""
    from .outage import YEARS, design, sg
    O = pd.DataFrame(dict(fips=T.fips))
    for l in (5, 20):
        B = kept(f"blend_{l}.joblib"); g = np.mean([m["gw"].predict_proba(T[m["fw"]], raw_score=True) for m in (kept(f"cv_{l}_{v}.joblib") for v in YEARS)], 0).astype("float32"); b = B["full"]["B"].raw(design(T, l, "B")).astype("float32"); O[f"p{l}"], O[f"gust{l}"], O[f"usual{l}"] = sg(B["bw"].raw(np.c_[b, g])), sg(b), sg(B["full"]["A"].raw(design(T, l, "A")))
    return O


def check(day):
    """Same day through the live road and through the tested table."""
    from .outage import MOD, load, sg
    day = pd.Timestamp(day); T, hh = inputs(day); R = load(day.year); R = R[R.day == day].set_index("fips"); X = T.set_index("fips").loc[R.index]; fw = kept("cv_5_2023.joblib")["fw"]; bad = []
    for k in fw:
        if k not in X: bad.append((k, "missing")); continue
        a, b = X[k].values.astype("float64"), R[k].values.astype("float64"); d = np.abs(np.nan_to_num(a, nan=-9) - np.nan_to_num(b, nan=-9))
        if d.max() > 1e-3 * max(1, np.nanstd(b)): bad.append((k, int((d > 1e-3).sum()), float(d.max())))
    O = chances(T).set_index("fips").loc[R.index]; print(day.date(), "outlook issue", hh, "counties", len(R), "inputs", len(fw), "different:", bad or "none")
    for l in (5, 20): P = pd.read_parquet(MOD / f"held_{l}.parquet", columns=["fips", "day", "wx", "y"]); P = P[P.day == day].set_index("fips").loc[R.index]; print(f"{l}%: largest gap to the tested chance {np.abs(O[f'p{l}'] - sg(P.wx.values)).max():.6f}; expected {O[f'p{l}'].sum():.0f} counties, happened {int(P.y.sum())}")


digest = lambda J: hashlib.sha256(json.dumps(J, sort_keys=True).encode()).hexdigest()


def call(day=None, seal="yes"):
    now = pd.Timestamp.now("UTC").tz_localize(None); day = pd.Timestamp(day) if day else (now + pd.Timedelta(hours=3)).normalize(); o = BOOK / f"{day.date()}.json"      # from 21:00 UTC on, "tomorrow" is the next UTC date, whose 00Z run is the one to use
    if o.exists(): print("already sealed", o.name); return
    if now >= day + pd.Timedelta(hours=5): print("the day has begun: nothing sealed"); return      # midnight Eastern standard time
    if now < day + pd.Timedelta(hours=1, minutes=30): print("nothing yet: the 00Z run is complete about 01:35 UTC"); return
    T, hh = inputs(day)
    if T is None: print("nothing yet: the 00Z run is not complete"); return
    from .outagetab import counts
    if pd.Timestamp.now("UTC").tz_localize(None) >= day + pd.Timedelta(hours=5): print("the day has begun: nothing sealed"); return
    F = fips().set_index("fips"); C = chances(T); C = C[(counts(ref(day) - 1)[0].sum(1) > 0)]; C["place"] = C.fips.map(F.county) + ", " + C.fips.map(F.state); r = C.drop(columns="place").round(5)
    J = dict(day=str(day.date()), sealed_utc=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), what="chance that at some moment of the day (midnight to midnight, local standard time) at least 5% / 20% of the county's customers are without power; second highest 15-minute reading of Oak Ridge's EAGLE-I records", model="augur.outage weather-only, trained 2018-2023, frozen 2026-12-22", storm_model=f"HRRR {day:%Y-%m-%d} 00Z", outlook_issue=hh, not_scorable="Connecticut (its county codes changed in 2025)", columns=list(r.columns), rows=[[int(v[0])] + [float(x) for x in v[1:]] for v in r.values.tolist()], expected={k: round(float(C[k].sum()), 1) for k in C.columns if k not in ("fips", "place")})
    J["sha256"] = digest(J); BOOK.mkdir(exist_ok=True)
    if seal == "yes": o.write_text(json.dumps(J), encoding="utf-8", newline="\n")
    t = C.sort_values("p5", ascending=False).head(3); print(f"{'sealed' if seal == 'yes' else 'trial'} {day.date()} {len(C)} counties; expected with 5%+ out: ours {J['expected']['p5']}, usual {J['expected']['usual5']}, gust {J['expected']['gust5']}; highest: " + "; ".join(f"{a} {b:.0%}" for a, b in zip(t.place, t.p5)))


def show(n="25"):
    F = fips().set_index("fips"); J = None
    for o in sorted(BOOK.glob("*.json")): J = json.loads(o.read_text(encoding="utf-8")); s = J.pop("sha256"); print(o.stem, len(J["rows"]), "counties, sealed", J["sealed_utc"], "seal good" if digest(J) == s else "SEAL BROKEN", J["expected"])
    if J: C = pd.DataFrame(J["rows"], columns=J["columns"]); C["place"] = C.fips.astype(int).map(F.county) + ", " + C.fips.astype(int).map(F.state); print(C.sort_values("p5", ascending=False).head(int(n))[["place", "p5", "gust5", "usual5", "p20", "gust20", "usual20"]].round(3).to_string(index=False))


def score():
    """Needs truth/<year>.parquet: python -m augur.outagedata get <year>, grid <year>, then augur.outagetab truth <year>."""
    from .outagetab import counted
    R = []
    for o in sorted(BOOK.glob("*.json")):
        J = json.loads(o.read_text(encoding="utf-8")); p = D / f"truth/{J['day'][:4]}.parquet"
        if p.exists(): R.append(pd.DataFrame(J["rows"], columns=J["columns"]).astype({"fips": int}).assign(day=pd.Timestamp(J["day"])))
    if not R: print("nothing to score yet: no outage file for these days"); return
    R = pd.concat(R); T = pd.concat([pd.read_parquet(D / f"truth/{y}.parquet") for y in R.day.dt.year.unique()]); T = T[counted(T)]; R = R.merge(T[["fips", "day", "peak"]], on=["fips", "day"])
    for l, v in ((5, .05), (20, .2)): y = (R.peak >= v).values; b = {k: float(((R[f"{k}{l}"] - y) ** 2).mean()) for k in ("p", "gust", "usual")}; print(f"{l}%: {len(R)} county-days, {int(y.sum())} outages | gain over the usual rate: ours {100 * (1 - b['p'] / b['usual']):.1f}%, gust formula {100 * (1 - b['gust'] / b['usual']):.1f}% | expected {R[f'p{l}'].sum():.0f}")


if __name__ == "__main__":
    dict(check=check, call=call, show=show, score=score)[sys.argv[1]](*sys.argv[2:])
