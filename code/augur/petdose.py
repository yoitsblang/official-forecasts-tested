"""F363: weight bands of flea tablets and side-effect reports (openFDA). python -m augur.petdose get practice|exam"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA
D = DATA / "petdose"
API = "https://api.fda.gov/animalandveterinary/event.json?"
FAM = ("afoxolaner", "fluralaner", "sarolaner", "lotilaner")

def page(q, skip):
    u = API + "search=" + urllib.parse.quote(q, safe=":+[]") + f"&limit=1000&skip={skip}"
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ResearchClient/1.0"}), timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404: return {"results": []}
            time.sleep(10 * (k + 1))
        except Exception: time.sleep(10 * (k + 1))
    raise SystemExit("no answer " + u)

def slim(x):
    a = x.get("animal", {}); w = a.get("weight", {}); g = a.get("age", {}); b = a.get("breed", {}).get("breed_component")
    dr = [dict(i=[(c.get("name"), (c.get("dose") or {}).get("numerator"), (c.get("dose") or {}).get("numerator_unit")) for c in d.get("active_ingredients", []) or []],
               f=d.get("dosage_form"), rt=d.get("route"), rg=(d.get("manufacturer") or {}).get("registration_number"), lab=d.get("used_according_to_label"), off=d.get("off_label_use"),
               a=d.get("first_exposure_date"), z=d.get("last_exposure_date"), prev=d.get("previous_exposure_to_drug")) for d in x.get("drug", []) or []]
    return dict(id=x.get("unique_aer_id_number"), rec=x.get("original_receive_date"), on=x.get("onset_date"), n=x.get("number_of_animals_affected"), nt=x.get("number_of_animals_treated"),
                who=x.get("primary_reporter"), typ=x.get("type_of_information"), ser=x.get("serious_ae"), dom=x.get("foreign_or_domestic"), w=w.get("min"), wx=w.get("max"), wu=w.get("unit"), wq=w.get("qualifier"),
                age=g.get("min"), au=g.get("unit"), sex=a.get("gender"), br=b, hl=(x.get("health_assessment_prior_to_exposure") or {}).get("condition"),
                re=[r.get("veddra_term_name") for r in x.get("reaction", []) or []], out=[o.get("medical_status") for o in x.get("outcome", []) or []], d=dr)

def get(part):
    years = range(2014, 2023) if part == "practice" else range(2023, 2027)
    for i in FAM:
        for y in years:
            p = D / f"{part}_{i}_{y}.jsonl"
            if p.exists(): continue
            rows = []
            for h, (a, z) in enumerate((("0101", "0630"), ("0701", "1231"))):
                q = f"animal.species:Dog+AND+_exists_:animal.weight.min+AND+drug.active_ingredients.name:{i}+AND+original_receive_date:[{y}{a}+TO+{y}{z}]"; s = 0
                while True:
                    j = page(q, s); r = j["results"]; rows += [json.dumps(slim(x)) for x in r]; s += len(r); time.sleep(.4)
                    if not r or s >= j["meta"]["results"]["total"]: break
            p.write_text("\n".join(rows), encoding="utf-8"); print(i, y, len(rows), flush=True)


# lines in pounds and tablet strengths (mg of the family's drug), US labels on DailyMed, read December 27, 2026
LABEL = {"NexGard": ([4, 10, 24, 60, 121], [11.3, 28.3, 68, 136], 2.5),
         "NexGard Plus": ([4, 8, 17, 33, 66, 132], [9.375, 18.75, 37.5, 75, 150], 2.5),
         "Bravecto": ([4.4, 9.9, 22, 44, 88, 123], [112.5, 250, 500, 1000, 1400], 25),
         "Bravecto 1-month": ([4.4, 9.9, 22, 44, 88, 123], [45, 100, 200, 400, 560], 10),
         "Simparica": ([2.8, 5.5, 11, 22, 44, 88, 132], [5, 10, 20, 40, 80, 120], 2),
         "Simparica Trio": ([2.8, 5.5, 11, 22, 44, 88, 132], [3, 6, 12, 24, 48, 72], 1.2),
         "Credelio": ([4.4, 6, 12, 25, 50, 100], [56.25, 112.5, 225, 450, 900], 20)}
REG = {"141406": "NexGard", "141426": "Bravecto", "141452": "Simparica", "141494": "Credelio", "141532": "Bravecto 1-month", "141521": "Simparica Trio", "141554": "NexGard Plus"}
SEIZ = r"seizure|convuls|epilep"
NERVE = SEIZ + r"|ataxia|tremor|trembl|twitch|shaking|paddling|disorient|unable to stand|incoordinat|nystagm|paresis|wobbl|falling|myoclon"
GUT = r"vomit|emesis|diarr"
FAIL = r"lack of efficacy.*(?:flea|tick|ectoparasite)|ineffective, (?:flea|tick)"
LB = 0.45359237


def brand(ings, reg):
    n = " ".join((i[0] or "").lower() for i in ings); r = "".join(c for c in (reg or "") if c.isdigit())[-6:]
    if "sarolaner" in n and ("moxidectin" in n or "pyrantel" in n): return "Simparica Trio"
    if "afoxolaner" in n and ("moxidectin" in n or "pyrantel" in n): return "NexGard Plus"
    if "lotilaner" in n and ("moxidectin" in n or "praziquantel" in n or "pyrantel" in n): return None
    return REG.get(r)


def load(part):
    import re
    import pandas as pd
    rows, seen = [], set()
    for f in sorted(D.glob(f"{part}_*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if not l.strip(): continue
            x = json.loads(l)
            if x["id"] in seen: continue
            seen.add(x["id"])
            fam = [d for d in x["d"] if any(k in (i[0] or "").lower() for i in d["i"] for k in FAM)]
            br = {brand(d["i"], d["rg"]) for d in fam}
            if len(br) != 1 or None in br or str(x["n"]) != "1" or str(x["nt"]) != "1": continue
            if any((d["f"] or "").lower().startswith("solution") for d in fam): continue
            d = fam[0]; m = [i for i in d["i"] if any(k in (i[0] or "").lower() for k in FAM)][0]
            t = " | ".join(str(r).lower() for r in x["re"]); off = d["off"] if isinstance(d["off"], list) else [d["off"]]
            rows.append((x["id"], f.stem[-4:], br.pop(), float(x["w"]), x["wq"], x["br"] if isinstance(x["br"], str) else " / ".join(map(str, x["br"] or [])), x["age"], x["au"], x["typ"], x["ser"], x["who"], t,
                         float(m[1]) if (m[2] or "") == "Milligram" and m[1] else float("nan"), "Overdosed" in off or "Underdosed" in off, len(x["d"])))
    g = pd.DataFrame(rows, columns="id year brand kg wq breed age au typ ser who re mg misdose ndrug".split()); g["lb"] = g.kg / LB
    for n, p in (("seiz", SEIZ), ("nerve", NERVE), ("gut", GUT), ("fail", FAIL)): g[n] = g.re.str.contains(p, regex=True)
    g["fail"] |= g.typ.fillna("").str.contains("Lack Of Expected Effectiveness$", regex=True) & g.re.str.contains("lack of efficacy.*(?:flea|tick)", regex=True)
    g["r"] = rel(g.lb, g.brand)
    return g


def rel(lb, br, lines=None, shift=1.0):
    """dose per kilo by the label's band, 1 = top of the band by the nominal width"""
    import numpy as np
    out = np.full(len(lb), np.nan); lb, br = np.asarray(lb), np.asarray(br)
    for b in set(br):
        e, mg, _ = LABEL[(lines or {}).get(b, b)]; e = np.array(e) * shift; m = br == b
        k = np.searchsorted(e + .05, lb[m], side="left") - 1; ok = (k >= 0) & (k < len(mg)); k2 = np.clip(k, 0, len(mg) - 1)
        out[m] = np.where(ok, e[k2 + 1] / lb[m], np.nan)
    return out


def basis(lb, k=7):
    import numpy as np
    x = np.log(np.asarray(lb)); q = np.log([4.5, 7, 12, 20, 33, 55, 80, 110])[:k + 1]
    z = [x - 3] + [np.clip(x - c, 0, None) ** 3 for c in q[:-1]] + [(x - 3) ** 2, (x - 3) ** 3]
    B = np.column_stack(z); return (B - B.mean(0)) / B.std(0)


def irls(X, y, w=None, pois=False, off=0., ridge=1e-3):
    import numpy as np
    w = np.ones(len(y)) if w is None else w; b = np.zeros(X.shape[1]); m0 = (w * y).sum() / w.sum(); b[0] = np.log(m0) if pois else np.log(m0 / (1 - m0))
    for _ in range(30):
        e = np.clip(X @ b + off, -30, 30); m = np.exp(e) if pois else 1 / (1 + np.exp(-e)); v = m if pois else m * (1 - m)
        H = (X * (w * v)[:, None]).T @ X + ridge * np.eye(X.shape[1]); d = np.linalg.solve(H, X.T @ (w * (y - m)) - ridge * b); b = b + d
        if np.abs(d).max() < 1e-6: break
    return b, H


def design(g, *cols):
    """columns asked for first, then 1, brand, brand x weight, year, shared smooth weight"""
    import numpy as np
    B = basis(g.lb); br = [(g.brand == b).to_numpy(float) for b in sorted(g.brand.unique())[1:]]; yr = [(g.year == y).to_numpy(float) for y in sorted(g.year.unique())[1:]]
    s = (np.log(g.lb.to_numpy()) - 3); return np.column_stack([np.ones(len(g))] + [np.asarray(c, float) for c in cols] + br + [b * s for b in br] + [b * s * s for b in br] + yr + [B])


def effect(g, y, extra=(), boots=0, seed=1):
    """odds ratio for a doubled dose"""
    import numpy as np
    X = design(g, np.log2(g.r), *extra); y = np.asarray(y, float); b, _ = irls(X, y); out = [float(np.exp(b[1]))]
    if boots:
        c = (g.brand.astype("category").cat.codes.astype(int) * 1000 + np.floor(g.kg * 2)).to_numpy(); u, ix = np.unique(c, return_inverse=True); rng = np.random.default_rng(seed); e = []
        for _ in range(boots): e.append(np.exp(irls(X, y, rng.poisson(1, len(u))[ix].astype(float))[0][1]))
        out += [float(q) for q in np.percentile(e, [2.5, 97.5])]
    return [round(v, 3) for v in out] + ([round(float(np.exp(v)), 3) for v in b[2:2 + len(extra)]])


def counts(h, shift=1.0, lines=None, lo=3, hi=120, both=False, deg=3, weights=None):
    """Poisson: reports per brand and pound of dog, one term per pound (dogs of that weight), a smooth curve per brand, and log2 of the dose. Returns times as many for a doubled dose, low, high"""
    import numpy as np
    import pandas as pd
    q = np.clip(np.round(h.lb), lo, hi).astype(int); c = pd.Series(1.0 if weights is None else weights, index=h.index).groupby([h.brand, q]).sum().unstack(fill_value=0.0)
    rows = []
    for b in c.index:
        z = c.columns.to_numpy(float); r0 = rel(z, [b] * len(z)); r1 = rel(z, [b] * len(z), lines=lines, shift=shift)
        rows += [(b, p, n, u, v) for p, n, u, v in zip(z, c.loc[b], r0, r1) if not (np.isnan(u) or np.isnan(v))]
    d = pd.DataFrame(rows, columns=["b", "p", "n", "r0", "r1"]); d = d[(d.groupby("p").n.transform("sum") > 0) & (d.groupby("p").b.transform("size") > 1)]
    l = np.log(d.p) - 3; B = sorted(d.b.unique())[1:]
    X = np.column_stack([np.ones(len(d)), np.log2(d.r1)] + ([np.log2(d.r0)] if both else []) + [(d.b == b) * 1.0 for b in B] + [(d.b == b) * l ** k for b in B for k in range(1, deg + 1)] + [(d.p == q) * 1.0 for q in sorted(d.p.unique())[1:]])
    b, H = irls(X, d.n.to_numpy(float), pois=True); mu = np.exp(X @ b); phi = max(1.0, float(((d.n - mu) ** 2 / mu).sum() / (len(d) - X.shape[1]))); se = np.sqrt(np.diag(np.linalg.inv(H)) * phi)
    f = lambda i: [round(float(np.exp(b[i] + k * se[i])), 3) for k in (0, -1.96, 1.96)]
    return f(1) + (f(2) if both else [])


def study(part):
    import numpy as np
    g = load(part); allb = g.brand.value_counts().to_dict(); g = g[g.r.notna()]; g = g[g.groupby("brand").brand.transform("size") >= 1000].reset_index(drop=True); s = g[~g.fail]
    D2 = {"fail": g[g.fail], "gut": s[s.gut], "nerve without seizure": s[s.nerve & ~s.seiz], "seizure": s[s.seiz], "nerve": s[s.nerve], "all safety": s}
    o = {"reports": len(g), "brands": g.brand.value_counts().to_dict(), "all brands": allb, "n": {k: len(v) for k, v in D2.items()}}
    o["times as many, doubled dose"] = {k: counts(v) for k, v in D2.items()}
    o["moved lines"] = {k: {str(sh): counts(D2[k], shift=sh)[0] for sh in (.71, .79, .89, 1.12, 1.26, 1.41)} for k in ("fail", "gut", "nerve", "seizure")}
    o["odds of did-not-work, doubled dose"] = effect(g, g.fail, boots=100)
    o["odds of nerve signs among safety reports"] = effect(s, s.nerve, boots=100); o["odds of seizure among safety reports"] = effect(s, s.seiz, boots=100)
    o["by who"] = {w: {k: counts(v[v.who == w]) for k, v in D2.items() if k != "nerve"} for w in ("Animal Owner", "Veterinarian")}
    o["one brand left out"] = {b: {k: counts(D2[k][D2[k].brand != b]) for k in ("gut", "nerve without seizure", "seizure")} for b in o["brands"]}
    n = g[(g.brand == "NexGard") & g.mg.isin([11.3, 28.3, 68, 136])]; e, mg = np.array([4, 10, 24, 60, 121]), np.array([11.3, 28.3, 68, 136]); k = np.searchsorted(e + .05, n.lb) - 1
    o["NexGard: tablet as by label"] = [round(float((n.mg == mg[k]).mean()), 4), len(n)]
    o["NexGard: share with the bigger tablet, 10% below and above a line"] = [[int(q), round(float((n.mg[(n.lb > q * .9) & (n.lb <= q + .05)] > mg[i]).mean()), 3), round(float((n.mg[(n.lb > q + .05) & (n.lb <= q * 1.1)] > mg[i]).mean()), 3)] for i, q in enumerate((10, 24, 60))]
    q = []
    for b in o["brands"]:
        x = g[g.brand == b]
        for z in LABEL[b][0][1:-1]:
            u, v = x[(x.lb > z * .85) & (x.lb <= z + .05)], x[(x.lb > z + .05) & (x.lb <= z * 1.15)]
            if min(len(u), len(v)) >= 50: q.append([b, z, len(u), len(v)] + [round(float(w[c].mean()), 4) for c in ("fail", "gut", "seiz") for w in (u, v)])
    o["lines: brand, lb, n below, n above, fail below/above, gut, seizure"] = q
    (Path(__file__).resolve().parents[1] / f"research/petdose/{part}.json").write_text(json.dumps(o, indent=1), encoding="utf-8"); print(json.dumps(o, indent=None)); return o


if __name__ == "__main__":
    if sys.argv[1] == "get": get(sys.argv[2])
    else: study(sys.argv[1])
