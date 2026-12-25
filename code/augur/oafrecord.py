"""The complete record of the official aftershock forecasts: those in the archive and those taken out of it.  Plan: research/aftershock/PLAN.md, third test

  python -m augur.oafrecord first     fetch the very first version where it is missing
  python -m augur.oafrecord score     the third test
"""
import glob, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from .oaf import D, OUT, SPAN, catalog, outcomes, inbox, floor

END = "2026-12-22"


def first():
    from .oafget import save
    n = 0
    for p in sorted(glob.glob(str(D / "detail/*.json"))):
        if not Path(p).stat().st_size: continue
        i = Path(p).stem; j = json.loads(Path(p).read_text(encoding="utf8")); V = sorted([v for v in j["properties"]["products"]["oaf"] if "forecast.json" in v["contents"]], key=lambda v: v["updateTime"])
        if V and not (D / f"fc/{i}_{V[0]['updateTime']}.json").exists(): n += save(V[0]["contents"]["forecast.json"]["url"], D / f"fc/{i}_{V[0]['updateTime']}.json")
    print("first versions added", n)


def record():
    """Every issued version we fetched: kept and deleted."""
    R = []
    for folder, det, gone in (("fc", "detail", False), ("fcdel", "deldetail", True)):
        for p in sorted(glob.glob(str(D / folder / "*_*.json"))):
            if p.endswith("_data.json"): continue
            i = Path(p).stem.rsplit("_", 1)[0]; j = json.loads(re.sub(r"\},\s*\]", "}]", Path(p).read_text(encoding="utf8"))); e = json.loads((D / f"{det}/{i}.json").read_text(encoding="utf8")); q = j["model"]["parameters"]; a = e["properties"]; lo, la, dep = e["geometry"]["coordinates"]; when = [v["updateTime"] for v in a["products"]["oaf"] if v["status"] == "DELETE"]
            b = dict(id=i, gone=gone, t0=a["time"], made=j["creationTime"], removed=max(when) if when else np.nan, place=a.get("place"), type=a.get("type"), mag=a["mag"], m=q.get("magMain", a["mag"]), depth=max(dep or 0, 0), lat=la, lon=lo, box=inbox(la, lo), clat=q.get("regionCenterLat", la), clon=q.get("regionCenterLon", lo), R=q.get("regionRadius"))
            for f in j["forecast"]:
                s = round((f["timeEnd"] - f["timeStart"]) / 864e5); s = {31: 30, 366: 365}.get(s, s); P = {int(round(x["magnitude"])): min(max(x["probability"], 1e-7), 1 - 1e-7) for x in f["bins"]}; r = np.log(-np.log1p(-np.array([P[M] for M in (3, 4, 5, 6, 7)]))); own = -np.expm1(-np.exp(np.interp(b["m"], (3, 4, 5, 6, 7), r)))
                R += [{**b, "start": f["timeStart"], "end": f["timeEnd"], "s": s, "M": M, "po": p} for M, p in P.items() if M < 8] + [{**b, "start": f["timeStart"], "end": f["timeEnd"], "s": s, "M": round(b["m"], 1), "po": own, "own": True}]
    o = pd.DataFrame(R); o["own"] = o.own.fillna(False).astype(bool); o["w"] = (o.start - o.t0) / 864e5; o["floor"] = floor(o.lat.values, o.lon.values, o.box.values); return o[(o.w > 0) & (o.made - o.start < 36e5)].drop_duplicates(["id", "made", "s", "M", "own"]).reset_index(drop=True)


def tell(q, n=4000, seed=9):
    """Sum of the chances, number that came, ratio with a range by redrawing quakes."""
    s, h = q.po.values, (q.y.values > 0) * 1.; i = np.random.default_rng(seed).integers(0, len(q), (n, len(q))); v = h[i].sum(1) / s[i].sum(1); return dict(quakes=len(q), said=round(float(s.sum()), 2), came=int(h.sum()), came_per_said=round(float(h.sum() / s.sum()), 2), lo=round(float(np.quantile(v, .025)), 2), hi=round(float(np.quantile(v, .975)), 2))


def score():
    o = record(); n0 = o.id.nunique(); out = o[(o.box != "world")]; false = out[(out.type != "earthquake") | (out.mag < 3.45)]; o = out[~out.id.isin(false.id)].reset_index(drop=True); o["y"] = outcomes(o, catalog(pd.Timestamp(END)), END); o.to_parquet(D / "record.parquet"); o = o[o.y.notna()]
    J = dict(quakes_with_a_forecast=n0, in_the_US_boxes=int(out.id.nunique()), false_alarms_left_out=int(false.id.nunique()), kept=int(o[~o.gone].id.nunique()), deleted=int(o[o.gone].id.nunique())); f = o.sort_values("made"); g1 = lambda q: q.groupby("id").first().reset_index(); own = {s: g1(f[f.own & (f.s == s)]) for s in (7, 30)}
    for s, q in own.items(): J[f"equal or bigger within {s} days"] = {"archive": tell(q[~q.gone]), "deleted": tell(q[q.gone]), "complete": tell(q)}
    z = own[30]; J["F3 followed by an equal or bigger quake within 30 days"] = dict(all=int((z.y > 0).sum()), deleted=int(((z.y > 0) & z.gone).sum()))
    small = f[~f.own & (f.s == 30) & (f.M == f.floor)]; bins = pd.cut(small.w, [0, .1, .5, 2, 5, 10, 20, 60]).astype(str); six = lambda q: g1(q)
    J["smallest size, 30 days"] = {name: {b: {"archive": tell(g1(q[~q.gone])), "complete": tell(g1(q))} for b, q in small[k].groupby(bins[k]) if len(q)} for name, k in (("shallow", small.depth < 70), ("deep", small.depth >= 70))}
    J["by size, first version, 7 days, shallow"] = {str(M): {"archive": tell(g1(q[~q.gone])), "complete": tell(g1(q))} for M, q in f[~f.own & (f.s == 7) & (f.M >= f.floor) & (f.M < 7) & (f.depth < 70)].groupby("M")}
    w = z[(z.y > 0)].sort_values("t0")[["t0", "place", "m", "depth", "po", "gone", "removed"]].copy(); w["t0"] = pd.to_datetime(w.t0, unit="ms").astype(str).str[:16]; w["removed"] = ((w.removed - z.t0.reindex(w.index)) / 864e5).round(2); J["cases"] = w.round(3).to_dict("records")
    (OUT / "results_record.json").write_text(json.dumps(J, indent=1, default=float), encoding="utf8"); print(json.dumps(J, indent=1, default=float).replace("\n    ", " ").replace("\n   ", " "))


if __name__ == "__main__": {"first": first, "score": score}[sys.argv[1]]()
