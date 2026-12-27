"""F364: septic systems that passed at the sale of a house (Delaware). python -m augur.septic get practice|exam"""
import sys, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA
D = DATA / "septic"; B = "https://data.delaware.gov/resource/"
INS = ("approvalorpermitnumber,taxparcelnumber,taxparcelcounty,parcelcentroid_latitude,parcelcentroid_longitude,parcelcentroid_z,sum_acres,inspectionid,inspecdate,septicpropuse,structuretype,treatmenttanktype,treatmenttankcapacity,tanktype,absorptionfacsize,licensenumber,lastpumpeddate,"
       "inspecoutcome,outcometreatmenttank,outcomeabsorptionfield,outcomeholdingtank,outcomedbox,outcomeliquidlevel,sewagebackupintostructure,treerootinterference,wastewatersurfacing,effluentsurfacingabovetank,effluentrunbackduringpumpout,effluentabovelateral,"
       "drainfieldlocated,signsoffailure,overflowlinespresent,hydraulictestperformed,wassystemabandoned,wassystemrepaired,tankpumpedoutduringinspection,septicsystemtype,septicsystemsubtype")
PER = "permitnumber,taxparcelnumbers,county,latitude,longitude,septicsystemtype,septicsystemsubtype,permitstatus,constructiontype,bedortrenchcode,septicpropusecode,flowrate,approveddate,appreceiveddate,constructionreportreceiveddate,abandoneddate,denieddate,withdrawndate"


def fetch(ds, sel, where, out):
    if out.exists(): return
    q = urllib.parse.urlencode({"$select": sel, "$where": where, "$order": ":id", "$limit": 500000})
    with urllib.request.urlopen(urllib.request.Request(f"{B}{ds}.csv?{q}", headers={"User-Agent": "ResearchClient/1.0"}), timeout=600) as r: out.write_bytes(r.read())
    print(out.name, sum(1 for _ in open(out, encoding="utf-8")) - 1, flush=True)


def get(part):
    if part == "practice":
        fetch("cnha-4fxm", INS, "inspecdate < '2019-01-01'", D / "ins_practice.csv"); fetch("mv7j-tx3u", PER, "approveddate < '2022-01-01'", D / "per_practice.csv")
    else:
        fetch("cnha-4fxm", INS, "inspecdate >= '2019-01-01'", D / "ins_exam.csv"); fetch("mv7j-tx3u", PER, "approveddate < '2027-01-01'", D / "per_exam.csv")


AGES = [0, 10, 20, 30, 60]


def load(part):
    import numpy as np
    import pandas as pd
    a = pd.read_csv(D / f"ins_{part}.csv", low_memory=False); b = pd.read_csv(D / f"per_{part}.csv", low_memory=False)
    n = lambda s: s.fillna("").astype(str).str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    a["pc"], b["pc"] = n(a.taxparcelnumber), n(b.taxparcelnumbers); a["d"], b["d"] = pd.to_datetime(a.inspecdate), pd.to_datetime(b.approveddate); b = b[b.permitstatus.ne("Void")]
    lo, hi = {"practice": ("2012-01-01", "2019-01-01"), "exam": ("2019-01-01", "2026-12-01")}[part]
    a = a[(a.d >= lo) & (a.d < hi)].sort_values("d").drop_duplicates(["pc", "d"], keep="last").drop_duplicates("inspectionid").reset_index(drop=True)
    a["o"] = a.inspecoutcome.replace({"Satisfactory w/concerns": "Concerns", "Satisfactory w/ Concerns": "Concerns", "Fail": "Unsatisfactory", "Pass": "Satisfactory"})
    a["field"] = a.outcomeabsorptionfield.fillna("none").str.startswith("Unsat"); a["fieldok"] = a.outcomeabsorptionfield.eq("Satisfactory"); a["tank"] = a.outcometreatmenttank.fillna("").str.startswith("Unsat")
    def first(r):
        """days to the next permit of this kind: same parcel number, or within 40 m"""
        m = a[["inspectionid", "pc", "d"]].merge(r[["pc", "d"]].rename(columns={"d": "r"}), on="pc"); m["k"] = (m.r - m.d).dt.days; k = a.inspectionid.map(m[m.k >= -30].groupby("inspectionid").k.min()).to_numpy(float)
        q = {}
        for x, y, t in zip(r.latitude, r.longitude, r.d):
            if x == x: q.setdefault((int(x * 2500 // 1), int(y * 2000 // 1)), []).append((x, y, t))
        out = np.full(len(a), np.nan)
        for i, (x, y, t) in enumerate(zip(a.parcelcentroid_latitude, a.parcelcentroid_longitude, a.d)):
            if x != x: continue
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    for g, h, s in q.get((int(x * 2500 // 1) + u, int(y * 2000 // 1) + v), ()):
                        if ((g - x) * 111000) ** 2 + ((h - y) * 86500) ** 2 < 1600 and (s - t).days >= -30: out[i] = np.fmin(out[i], (s - t).days)
        return np.fmin(k, out)
    a["new"] = first(b[b.constructiontype.eq("Replacement")]); a["any"] = first(b)
    c = b[b.constructiontype.isin(["New Construction", "Replacement"])].sort_values("d")
    z = pd.merge_asof(a[["inspectionid", "pc", "d"]], c[["pc", "d"]].assign(p=c.d), on="d", by="pc", allow_exact_matches=False); a["age"] = (a.d - z.p.to_numpy()).dt.days / 365.25
    a["band"] = pd.cut(a.age, AGES).astype(str).where(a.age.notna(), "none on record"); a["m"] = a.d.dt.month
    return a, b


def ci(h, f, n=1000, seed=1):
    """share or difference with a range, redrawn by month of inspection"""
    import numpy as np
    g = [x for _, x in h.groupby(h.d.dt.to_period("M"))]; rng = np.random.default_rng(seed); import pandas as pd
    s = np.array([f(x) for x in g], float); k = rng.integers(0, len(g), (n, len(g))); q = s[k].sum(1); v = q[:, 0] / q[:, 1] - (q[:, 2] / q[:, 3] if s.shape[1] > 2 else 0); w = s.sum(0)
    return [round(float(x), 4) for x in (w[0] / w[1] - (w[2] / w[3] if s.shape[1] > 2 else 0), *np.percentile(v, [2.5, 97.5]))]


def study(part):
    import json
    import numpy as np
    a, b = load(part); y3 = 1095; f = a[a.d < {"practice": "2019-01-01", "exam": "2023-12-01"}[part]]; o = {"inspections": len(a), "with three years after": len(f)}
    o["overall"] = a.o.value_counts(normalize=True).round(4).to_dict(); o["overall unsatisfactory"] = ci(a, lambda h: ((h.o == "Unsatisfactory").sum(), len(h))); o["drain field unsatisfactory"] = ci(a, lambda h: (h.field.sum(), len(h)))
    o["by age of the permit: n, field bad, overall unsatisfactory"] = {k: [len(h), round(float(h.field.mean()), 4), round(float((h.o == "Unsatisfactory").mean()), 4)] for k, h in a.groupby("band")}
    late = f[~(f.new < 90)]
    o["replaced from day 90 to 3 years"] = {k: [len(h)] + ci(h, lambda x: ((x.new <= y3).sum(), len(x))) for k, h in late[late.o.isin(["Satisfactory", "Concerns"])].groupby("o")}
    u = f[f.field]; o["bad field: replaced within 3 years"] = [len(u)] + ci(u, lambda x: ((x.new <= y3).sum(), len(x))); o["of these within 180 days"] = round(float((u.new <= 180).sum() / (u.new <= y3).sum()), 4)
    o["bad field: no permit of any kind within 3 years"] = ci(u, lambda x: ((~(x["any"] <= y3)).sum(), len(x)))
    s = lambda c: lambda h: (h[c][h.m <= 4].sum(), (h.m <= 4).sum(), h[c][h.m.between(7, 11)].sum(), h.m.between(7, 11).sum())
    yr = lambda c: ci_year(a, s(c)); o["January-April minus July-November: field"], o["same: tank"] = yr("field"), yr("tank")
    again = a[["pc", "d", "o", "field", "new", "inspectionid"]].copy(); nx = again.groupby("pc").shift(-1); q = again.assign(d2=nx.d, f2=nx.field); q = q[q.field & q.d2.notna() & ((q.d2 - q.d).dt.days > 180) & ~(q.new <= (q.d2 - q.d).dt.days)]
    o["bad field, not replaced, inspected again: field not unsatisfactory"] = [len(q), round(float((q.f2 == False).mean()), 3)]
    if part == "exam":
        p, _ = load("practice"); tab = p.groupby("band").field.mean(); pr, y = a.band.map(tab).to_numpy(float), a.field.to_numpy(float); base = p.field.mean(); o["table from practice"] = tab.round(4).to_dict()
        d = (base - y) ** 2 - (pr - y) ** 2; g = a.d.dt.to_period("M").astype(str).to_numpy(); u1, ix = np.unique(g, return_inverse=True); sm, bs = np.bincount(ix, d), np.bincount(ix, (base - y) ** 2); k = np.random.default_rng(1).integers(0, len(u1), (1000, len(u1)))
        o["table closer than the average, percent"] = [round(100 * float(v), 2) for v in (sm.sum() / bs.sum(), *np.percentile(sm[k].sum(1) / bs[k].sum(1), [2.5, 97.5]))]
    (Path(__file__).resolve().parents[1] / f"research/septic/{part}.json").write_text(json.dumps(o, indent=1), encoding="utf-8"); print(json.dumps(o, indent=1)); return o


def ci_year(a, f):
    import numpy as np
    s = np.array([f(h) for _, h in a.groupby(a.d.dt.year)], float); k = np.random.default_rng(1).integers(0, len(s), (1000, len(s))); w, q = s.sum(0), s[k].sum(1)
    return [round(float(v), 4) for v in (w[0] / w[1] - w[2] / w[3], *np.percentile(q[:, 0] / q[:, 1] - q[:, 2] / q[:, 3], [2.5, 97.5]))]


if __name__ == "__main__":
    if sys.argv[1] == "get": get(sys.argv[2])
    else: study(sys.argv[1])
