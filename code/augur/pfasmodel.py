"""F421, questions 3 and 4: what lies under the 4 ng/L the EPA laboratories can see?
Log concentration = level of the place (normal) + change from sample to sample (normal). Fitted on EPA's results, hidden ones as "under 4".
python -m augur.pfasmodel fit     writes research/pfasblind/model.json (before any state data is opened)"""
import json, sys, hashlib
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import minimize
D = DATA / "ucmr5"; OUT = Path("research/pfasblind/model.json"); L4 = np.log(4.0)
GX, GW = np.polynomial.hermite_e.hermegauss(60); GW = GW / GW.sum()

def rows():
    d = pd.read_parquet(D / "pfas.parquet"); d = d[d.Contaminant.isin(["PFOA", "PFOS"])]; d = d.assign(x=np.log(d.v), w=np.where(d.FacilityWaterType.eq("GW"), "ground", "surface"), hid=d.AnalyticalResultsSign.eq("<"))
    k = ["PWSID", "FacilityName", "SamplePointID", "Contaminant", "w"]
    return d.groupby(k).agg(n=("hid", "size"), h=("hid", "sum"), sx=("x", "sum"), sxx=("x", lambda s: float((s ** 2).sum()))).reset_index()

def nll(p, a):
    m, s, w = p[0], np.exp(p[1]), np.exp(p[2]); mu = m + s * GX; v = a.n - a.h
    ll = a.h.values[:, None] * norm.logcdf((L4 - mu) / w)[None, :] - (a.sxx.values[:, None] - 2 * a.sx.values[:, None] * mu[None, :] + v.values[:, None] * mu[None, :] ** 2) / (2 * w * w) - v.values[:, None] * np.log(w)
    t = ll.max(1); return -float((a.c.values * (t + np.log((np.exp(ll - t[:, None]) * GW).sum(1)))).sum())

def fit():
    r = rows(); o = {}
    for (c, w), g in r.groupby(["Contaminant", "w"]):
        a = g.groupby(["n", "h", "sx", "sxx"]).size().rename("c").reset_index(); best = min((minimize(nll, x0, args=(a,), method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-4, fatol=1e-3)) for x0 in ([0, 0, -1], [-1, .5, -.7])), key=lambda z: z.fun)
        o[f"{c} {w}"] = dict(level=round(float(best.x[0]), 4), spread=round(float(np.exp(best.x[1])), 4), change=round(float(np.exp(best.x[2])), 4), places=len(g), nll=round(best.fun, 1))
    return o

def chance(seen, hidden, p, cut=4.0, draws=4000, rng=None):
    """Chance that the plain average of all results is at or over the cut, given the visible values and how many were hidden."""
    rng = rng or np.random.default_rng(7); m, s, w = p["level"], p["spread"], p["change"]; x = np.log(np.asarray(seen, float)); v = len(x)
    g = np.linspace(m - 5 * s, m + 5 * s, 1201); lp = norm.logpdf(g, m, s) + hidden * norm.logcdf((L4 - g) / w) + (norm.logpdf(x[:, None], g[None, :], w).sum(0) if v else 0); q = np.exp(lp - lp.max()); mu = rng.choice(g, draws, p=q / q.sum())
    if not hidden: return float(np.mean(np.exp(x)) >= cut)
    u = rng.random((draws, hidden)) * norm.cdf((L4 - mu) / w)[:, None]; y = np.exp(mu[:, None] + w * norm.ppf(np.clip(u, 1e-12, 1)))
    return float(((np.exp(x).sum() + y.sum(1)) / (v + hidden) >= cut).mean())

if __name__ == "__main__" and sys.argv[1:] == ["fit"]:
    o = fit(); t = json.dumps(o, indent=1); OUT.write_text(t, encoding="utf8"); print(t); print(hashlib.sha256(OUT.read_bytes()).hexdigest())
    for k in o: print(k, "one of two 4.6:", chance([4.6], 1, o[k]), "| 4.2 and 4.3 of four:", chance([4.2, 4.3], 2, o[k]), "| 6.0 of two:", chance([6.0], 1, o[k]))

def california():
    """The test: sets of four quarters in public supply wells, results from 4.0 down hidden, model's chance against the plain average."""
    d = pd.read_parquet(D / "state/ca_two.parquet"); d = d[(d.gm_dataset_name == "DDW") & d.gm_chemical_vvl.isin(["PFOA", "PFOS"])].copy()
    d["r"] = pd.to_numeric(d.gm_result, errors="coerce"); d["rl"] = pd.to_numeric(d.gm_reporting_limit, errors="coerce"); d["t"] = pd.to_datetime(d.gm_samp_collection_date); m = d.gm_result_modifier.fillna("=")
    val = m.eq("=") & (d.r > 0); non = m.isin(["<", "ND"]) & d.rl.between(.01, 2.0); d = d[val | non].copy(); d["nd"] = ~val[d.index]
    d["mid"] = np.where(d.nd, d.rl / 2, d.r); d["lo"] = np.where(d.nd, 0, d.r); d["hi"] = np.where(d.nd, d.rl, d.r)
    e = d.groupby(["gm_well_id", "gm_chemical_vvl", "t"])[["mid", "lo", "hi"]].mean().reset_index(); e["q"] = e.t.dt.year * 4 + e.t.dt.quarter; e = e.drop_duplicates(["gm_well_id", "gm_chemical_vvl", "q"])
    S = []
    for (w, c), g in e.groupby(["gm_well_id", "gm_chemical_vvl"]):
        q, a, i = g.q.values, g[["mid", "lo", "hi"]].values, 0
        while i + 4 <= len(g):
            if q[i + 3] - q[i] == 3: S.append((w, c, g.t.values[i], *a[i:i + 4].T)); i += 4
            else: i += 1
    return S

def test():
    P = json.loads(OUT.read_text(encoding="utf8")); S = california(); R = []; unclear = 0
    for w, c, t, mid, lo, hi in S:
        seen = mid[mid >= 4.0]; h = 4 - len(seen); paper = round(seen.sum() / 4, 4); most = round((seen.sum() + 3.99 * h) / 4, 4)
        if paper >= 4.05 or most < 4.05 or not h: continue
        if (lo.mean() >= 4) != (hi.mean() >= 4): unclear += 1; continue
        R.append(dict(well=w, chem=c, start=t, seen=len(seen), paper=paper, truth=int(mid.mean() >= 4), avg=mid.mean(), p=chance(seen, h, P[f"{c} ground"], rng=np.random.default_rng(len(R)))))
    r = pd.DataFrame(R); r.to_parquet(D / "state/ca_sets.parquet"); rng = np.random.default_rng(1); sim = (rng.random((20000, len(r))) < r.p.values).sum(1); b = lambda p: float(((p - r.truth) ** 2).mean())
    o = dict(all_sets=len(S), tested=len(r), wells=int(r.well.nunique()), unclear=unclear, truly_at_or_over=int(r.truth.sum()), model_expected=round(float(r.p.sum()), 1), model_90=[int(x) for x in np.percentile(sim, [5, 95])], brier_model=round(b(r.p), 4), brier_flat=round(b(np.full(len(r), r.p.mean())), 4), middle_true_average=round(float(r.avg.median()), 2))
    o["by_seen"] = {int(k): dict(sets=len(g), truly=int(g.truth.sum()), model=round(float(g.p.sum()), 1)) for k, g in r.groupby("seen")}
    r["bin"] = pd.cut(r.p, [-1, .02, .1, .3, .6, 1]); o["by_chance"] = {str(k): dict(sets=len(g), truly=int(g.truth.sum()), model=round(float(g.p.sum()), 1)) for k, g in r.groupby("bin", observed=True)}
    return o

if __name__ == "__main__" and sys.argv[1:] == ["test"]:
    o = test(); print(json.dumps(o, indent=1)); Path("research/pfasblind/california.json").write_text(json.dumps(o, indent=1), encoding="utf8")

def chart(out="public_repo/findings/img/pfas-hidden.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = pd.read_parquet(D / "state/ca_sets.parquet"); b = np.arange(1, 6.01, .25); n, _ = np.histogram(r.avg, b); print(int(n.sum()), len(r), r.avg.min(), r.avg.max(), int((r.avg >= 4).sum()))
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 13}); fig, a = plt.subplots(figsize=(11, 5.4))
    a.bar(b[:-1], n, width=.235, align="edge", color=["#D9541E" if x >= 4 else "#3E6A93" for x in b[:-1]]); a.axvline(3.99, color="#222", lw=1.4)
    top = max(n) * 1.2; a.set_ylim(0, top); a.text(3.93, top * .97, f"{int((r.avg < 4).sum())} really under 4", ha="right", va="top", color="#3E6A93", fontweight="bold", fontsize=15); a.text(4.06, top * .97, f"{int((r.avg >= 4).sum())} really at 4 or more", va="top", color="#D9541E", fontweight="bold", fontsize=15)
    a.set_yticks([]); a.set_xlabel("Real yearly average of PFOA or PFOS, in parts per trillion. The limit is 4.0."); a.set_xlim(1.4, 6.1)
    for s in ("top", "left", "right"): a.spines[s].set_visible(False)
    fig.text(.03, .935, "All of these pass on paper, because each result under 4 counts as zero", fontweight="bold", fontsize=17)
    fig.text(.03, .02, f"{len(r)} sets of four quarterly tests in California public supply wells whose labs could see down to 2. Source: California State Water Resources Control Board.", color="#777", fontsize=10)
    fig.subplots_adjust(left=.03, right=.98, top=.88, bottom=.17); fig.savefig(out, dpi=138)

if __name__ == "__main__" and sys.argv[1:2] == ["chart"]: chart(*sys.argv[2:])
