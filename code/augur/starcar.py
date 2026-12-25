"""Do the government's five stars say who lives when two cars crash? Plan: research/stars/PLAN.md. FARS and NHTSA ratings; no names, no VIN beyond the model. 

Run: python -m augur.starcar build | cover | practice | exam
"""
from __future__ import annotations
import re, sys, json, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "stars"; F = DATA / "fars"; OUT = Path("research/stars")
clean = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
MAKE = {"MERCEDESBENZ": "MERCEDES", "MERCEDES": "MERCEDES", "RAMTRUCK": "RAM", "LANDROVER": "LANDROVER", "VW": "VOLKSWAGEN", "CHEVY": "CHEVROLET", "MINICOOPER": "MINI"}


def ratings():
    r = pd.read_csv(D / "raw" / "Safercar_data.csv", dtype=str, encoding="latin1"); num = ["OVERALL_STARS", "FRNT_DRIV_STARS", "OVERALL_FRNT_STARS", "SIDE_DRIV_STARS", "OVERALL_SIDE_STARS", "SIDE_POLE_STARS", "ROLLOVER_STARS",
           "CURB_WEIGHT", "ROLLOVER_POSSIBILITY", "STATIC_STABI_FACTOR", "HIC15_DRIV", "CHEST_DEFL_DRIV", "NIJ_DRIV", "LEFT_FEMUR_DRIV", "RIGHT_FEMUR_DRIV", "SIDE_HIC_36_DRIV", "RIB_DEFLECTION_DRIV", "ABDOMEN_FORCE_DRIV", "SYMPHYSIS_FORCE_DRIV", "POLE_HIC_36_DRIV"]
    for c in num + ["MODEL_YR"]: r[c] = pd.to_numeric(r[c], errors="coerce")
    r["CURB_WEIGHT"] = r.CURB_WEIGHT.where(r.CURB_WEIGHT.between(1500, 9000)); r["mk"] = r.MAKE.map(clean).replace(MAKE); r["md"] = r.MODEL.map(clean); r["y"] = r.MODEL_YR
    return r[(r.y >= 2011) & (r.y <= 2025)], num


def read(z, name, use):
    m = [x for x in z.namelist() if x.lower().split("/")[-1] == name + ".csv"]
    if not m: return None
    h = z.open(m[0]).readline().decode("latin1").lstrip("\ufeff\u00ef\u00bb\u00bf").strip().split(","); cols = {c.upper().strip('"'): i for i, c in enumerate(h)}
    k = [c for c in use if c in cols]
    d = pd.read_csv(z.open(m[0]), usecols=[cols[c] for c in k], encoding="latin1", low_memory=False); d.columns = [c.upper().lstrip("\ufeffï»¿") for c in d.columns]
    return d


def build():
    out = []
    for y in range(2011, 2025):
        z = zipfile.ZipFile(F / f"{y}.zip"); v = read(z, "vehicle", ["ST_CASE", "VEH_NO", "VE_FORMS", "BODY_TYP", "MOD_YEAR", "IMPACT1", "ROLLOVER", "MAN_COLL", "UNITTYPE", "GVWR", "TOW_VEH"])
        p = read(z, "person", ["ST_CASE", "VEH_NO", "PER_TYP", "SEAT_POS", "INJ_SEV", "AGE", "SEX", "REST_USE", "EJECTION"]); d = read(z, "vpicdecode", ["ST_CASE", "VEH_NO", "MAKE", "MODEL", "MODELYEAR", "BODYCLASS", "CURBWEIGHTLB", "WHEELBASEIN_FROM", "GROSSVEHICLEWEIGHTRATINGFROM", "SERIES", "TRIM"])
        v = v[v.VE_FORMS == 2]; p = p[p.PER_TYP == 1].drop_duplicates(["ST_CASE", "VEH_NO"]).drop(columns="PER_TYP")
        if d is None: print(y, "no VIN decode"); continue
        x = v.merge(p, on=["ST_CASE", "VEH_NO"]).merge(d.drop_duplicates(["ST_CASE", "VEH_NO"]), on=["ST_CASE", "VEH_NO"], how="left"); x["year"] = y; out.append(x); print(y, len(x), flush=True)
    x = pd.concat(out, ignore_index=True); x["y"] = pd.to_numeric(x.MODELYEAR, errors="coerce").fillna(x.MOD_YEAR); x["mk"] = x.MAKE.map(clean).replace(MAKE); x["md"] = x.MODEL.map(clean)
    x["pv"] = x.BODY_TYP.between(1, 49); x.to_parquet(D / "cars.parquet"); print(x.shape)


def match(x):
    r, num = ratings(); g = r.groupby(["mk", "y", "md"])[num].mean(); by = {}
    for (mk, y, md) in g.index: by.setdefault((mk, y), []).append(md)
    key = x[["mk", "y", "md"]].drop_duplicates(); m = []
    for mk, y, md in key.itertuples(index=False):
        c = by.get((mk, y), []); hit = [md] if md in c else ([k for k in c if k.startswith(md)] if len(md) >= 2 else []) or [k for k in sorted(c, key=len, reverse=True) if len(k) >= 2 and md.startswith(k)][:1]
        m.append((mk, y, md, "exact" if md in c else "prefix" if hit else "none", *(g.loc[[(mk, y, k) for k in hit]].mean() if hit else [np.nan] * len(num))))
    return x.merge(pd.DataFrame(m, columns=["mk", "y", "md", "how"] + num), on=["mk", "y", "md"], how="left")


def pairs():
    x = pd.read_parquet(D / "cars.parquet"); x = x[(x.y >= 2011) & (x.y <= 2025) & x.pv]; x = match(x); x = x[x.OVERALL_STARS.notna() & x.CURB_WEIGHT.notna()]
    x["dead"] = (x.INJ_SEV == 4).astype(int); x["AGE"] = x.AGE.where(x.AGE.between(14, 110)); x["male"] = x.SEX.map({1: 1.0, 2: 0.0}); x["belt"] = x.REST_USE.map({3: 1.0, 1: 1.0, 2: 1.0, 7: 0.0, 20: 0.0, 0: 0.0})
    x["front"] = x.IMPACT1.isin([11, 12, 1]); x["driverside"] = x.IMPACT1.isin([8, 9, 10, 61, 62, 63]); b = x.BODYCLASS.astype(str).str.upper()
    x["pickup"] = b.str.contains("PICKUP|TRUCK").astype(float); x["suv"] = b.str.contains("SPORT UTILITY|SUV|CROSSOVER").astype(float); x["van"] = b.str.contains("VAN").astype(float)
    x["key"] = x.year * 10_000_000 + x.ST_CASE; n = x.groupby("key").agg(n=("dead", "size"), d=("dead", "sum")); k = n[(n.n == 2) & (n.d == 1)].index
    x = x[x.key.isin(k)].sort_values(["key", "VEH_NO"]); rng = np.random.default_rng(3); x["r"] = rng.random(len(x)); x = x.sort_values(["key", "r"])
    a, b = x.groupby("key").nth(0).set_index("key"), x.groupby("key").nth(1).set_index("key"); return a, b, n


NUM = ["OVERALL_STARS", "OVERALL_FRNT_STARS", "FRNT_DRIV_STARS", "OVERALL_SIDE_STARS", "SIDE_DRIV_STARS", "ROLLOVER_STARS", "CURB_WEIGHT", "ROLLOVER_POSSIBILITY", "HIC15_DRIV", "CHEST_DEFL_DRIV", "NIJ_DRIV", "SIDE_HIC_36_DRIV", "RIB_DEFLECTION_DRIV",
       "ABDOMEN_FORCE_DRIV", "SYMPHYSIS_FORCE_DRIV", "POLE_HIC_36_DRIV", "y", "pickup", "suv", "van", "AGE", "male", "belt", "WHEELBASEIN_FROM"]


def frame():
    a, b, n = pairs(); d = pd.DataFrame({c: pd.to_numeric(a[c], errors="coerce") - pd.to_numeric(b[c], errors="coerce") for c in NUM}); d["lw"] = np.log(a.CURB_WEIGHT / b.CURB_WEIGHT); d["live"] = b.dead.astype(int)      # 1 = driver A lived, B died
    d["year"] = a.year; d["bothfront"] = a.front & b.front; d["a_side"], d["b_side"] = a.driverside & b.front, b.driverside & a.front
    d["mean_w"] = (a.CURB_WEIGHT + b.CURB_WEIGHT) / 2; return d


def clogit(d, cols, l2=1e-6):
    import statsmodels.api as sm
    z = d.dropna(subset=cols); m = sm.Logit(z.live, z[cols].astype(float)).fit(disp=0); return m, len(z)


def boot(f, d, n=2000, seed=1):
    r = np.random.default_rng(seed); v = [f(d.iloc[r.integers(0, len(d), len(d))]) for _ in range(n)]; return [round(float(q), 4) for q in np.nanpercentile(v, [2.5, 97.5])]


def look(lo, hi, name):
    d = frame(); d = d[d.year.between(lo, hi)]; o = {"pairs": len(d)}; right = lambda z, c: float(((z[c] > 0) == (z.live == 1)).mean())
    z = d[(d.OVERALL_STARS.abs() >= .5) & (d.CURB_WEIGHT != 0)]; o["S1"] = {"pairs": len(z), "stars_right": round(right(z, "OVERALL_STARS"), 4), "stars_range": boot(lambda q: right(q, "OVERALL_STARS"), z), "weight_right": round(right(z, "CURB_WEIGHT"), 4),
        "weight_range": boot(lambda q: right(q, "CURB_WEIGHT"), z), "weight_minus_stars_range": boot(lambda q: right(q, "CURB_WEIGHT") - right(q, "OVERALL_STARS"), z)}
    dis = z[np.sign(z.OVERALL_STARS) != np.sign(z.CURB_WEIGHT)]; o["S1"]["disagree"] = {"pairs": len(dis), "heavier_lived": round(right(dis, "CURB_WEIGHT"), 4)}
    for gap in ((0, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 9000)):
        w = d[d.CURB_WEIGHT.abs().between(*gap, inclusive="right")]; o.setdefault("by_gap", {})[f"{gap[0]}-{gap[1]}"] = [len(w), round(right(w, "CURB_WEIGHT"), 4)]
    m, n = clogit(d, ["OVERALL_STARS", "lw"]); worth = lambda q: (lambda k: 3500 * (np.exp(k.params["OVERALL_STARS"] / k.params["lw"]) - 1))(clogit(q, ["OVERALL_STARS", "lw"])[0]); ci = m.conf_int()
    o["S2"] = {"n": n, "star": [round(float(v), 3) for v in (m.params.iloc[0], *ci.iloc[0])], "log_weight": [round(float(v), 3) for v in (m.params.iloc[1], *ci.iloc[1])], "star_worth_lb": round(float(worth(d)), 0), "range": boot(worth, d, 500)}
    z = d[(d.CURB_WEIGHT.abs() <= 250) & (d.OVERALL_STARS.abs() >= .5)]; o["S3"] = {"pairs": len(z), "stars_right": round(right(z, "OVERALL_STARS"), 4), "range": boot(lambda q: right(q, "OVERALL_STARS"), z)}
    def one(z, c): m, n = clogit(z, [c, "lw"]); return {"n": n, "star": [round(float(v), 3) for v in (m.params.iloc[0], *m.conf_int().iloc[0])]}
    o["S4"] = {"front_star_headon": one(d[d.bothfront], "FRNT_DRIV_STARS"), "overall_star_headon": one(d[d.bothfront], "OVERALL_STARS")}
    q = d[d.a_side ^ d.b_side].copy(); f = np.where(q.b_side, 1, -1); o["S4"]["struck_side_pairs"] = {"n": len(q), "struck_driver_died": round(float(((q.live == 1) == (f == 1)).mean()), 4)}
    # side stars of the car that was hit on the driver's side, with the push of being the struck car in the model
    a, b, _ = pairs(); st = pd.concat([a.SIDE_DRIV_STARS.where(q.a_side.reindex(a.index, fill_value=False)), -b.SIDE_DRIV_STARS.where(q.b_side.reindex(b.index, fill_value=False))], axis=1).sum(axis=1).reindex(q.index); q["side_star"] = st; q["struck"] = -f
    m, n = clogit(q, ["side_star", "struck", "lw"]); o["S4"]["side_star_struck"] = {"n": n, "star": [round(float(v), 3) for v in (m.params.iloc[0], *m.conf_int().iloc[0])]}
    m, n = clogit(d, ["OVERALL_STARS", "lw", "AGE", "male", "belt", "y", "pickup", "suv", "van"]); o["S5"] = {"n": n} | {c: [round(float(v), 3) for v in (m.params[c], *m.conf_int().loc[c])] for c in m.params.index}
    s = d.copy(); s["OVERALL_STARS"] *= np.random.default_rng(5).choice([-1, 1], len(s)); z = s[s.OVERALL_STARS.abs() >= .5]; o["placebo"] = round(right(z, "OVERALL_STARS"), 4)
    (OUT / f"results_{name}.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o)); return o


def carmodel():
    """S6: only what a buyer can know about the two cars. Fitted on 2011-2019, judged on 2020-2024."""
    from sklearn.linear_model import LogisticRegressionCV, LogisticRegression
    d = frame(); X = [c for c in NUM if c not in ("AGE", "male", "belt")] + ["lw"]; Z = d[X].astype(float); sd = Z[d.year <= 2019].std().replace(0, 1); Z = (Z / sd).fillna(0); tr, te = d.year <= 2019, d.year >= 2020; o = {}
    sets = {"all": X, "stars_only": ["OVERALL_STARS"], "weight_only": ["lw"], "weight_and_stars": ["lw", "OVERALL_STARS"]}
    for k, c in sets.items():
        m = LogisticRegressionCV(Cs=np.logspace(-4, 1, 11), cv=5, fit_intercept=False, scoring="neg_log_loss", max_iter=2000).fit(Z.loc[tr, c], d.live[tr]) if k == "all" else LogisticRegression(C=1e6, fit_intercept=False).fit(Z.loc[tr, c], d.live[tr])
        p = m.predict_proba(Z.loc[te, c])[:, 1]; d.loc[te, "p_" + k] = p; y = d.live[te].to_numpy(); o[k] = {"right": round(float(((p > .5) == (y == 1)).mean()), 4), "log_loss": round(float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))), 4)}
    t = d[te]; ll = lambda z, k: -(z.live * np.log(z["p_" + k]) + (1 - z.live) * np.log(1 - z["p_" + k])); o["pairs"] = int(te.sum())
    o["all_minus_weight_log_loss"] = [round(float((ll(t, "all") - ll(t, "weight_only")).mean()), 4), boot(lambda q: float((ll(q, "all") - ll(q, "weight_only")).mean()), t)]
    c = t.p_weight_only.where(t.p_weight_only > .5, 1 - t.p_weight_only); w = ((t.p_weight_only > .5) == (t.live == 1)); o["calibration_weight"] = [[round(float(c[g].mean()), 3), round(float(w[g].mean()), 3), int(g.sum())] for g in [c.between(a, b, inclusive="left") for a, b in ((.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, .97), (.97, 1.01))]]
    (OUT / "results_carmodel.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o))


def attempts():
    """The attempts to break the exam result, listed in the plan before running."""
    a, b, _ = pairs(); d = frame(); ex = d.year >= 2020; o = {}; r, _n = ratings(); sd = r.groupby(["mk", "y", "md"]).OVERALL_STARS.agg(lambda v: v.max() - v.min()).rename("spread").reset_index()
    spread = lambda z: z.reset_index().merge(sd, on=["mk", "y", "md"], how="left").set_index("key").spread; one_a, one_b = spread(a), spread(b)
    def row(m, gap=.5):
        q = d[ex & m.reindex(d.index)]; z = q[(q.OVERALL_STARS.abs() >= gap) & (q.CURB_WEIGHT != 0)]; k, n = clogit(q, ["OVERALL_STARS", "lw"]); rt = lambda c: round(float(((z[c] > 0) == (z.live == 1)).mean()), 3)
        w = lambda e: 3500 * (np.exp(e / k.params["lw"]) - 1); ci = k.conf_int().loc["OVERALL_STARS"]; return {"pairs": n, "differ": len(z), "stars": rt("OVERALL_STARS"), "weight": rt("CURB_WEIGHT"), "star_lb": [round(float(w(v))) for v in (k.params["OVERALL_STARS"], *ci)]}
    yes = pd.Series(True, index=d.index); mid = lambda z: z.AGE.between(25, 64) & (z.belt == 1)
    o["K1 exact names"] = row((a.how == "exact") & (b.how == "exact")); o["K2 one rating per model"] = row((one_a == 0) & (one_b == 0)); o["K3 no pickups"] = row((a.pickup == 0) & (b.pickup == 0)); o["K4 belted, 25-64"] = row(mid(a) & mid(b)); o["K5 head-on"] = row(d.bothfront)
    for y in range(2020, 2025): o[f"K6 {y}"] = row(d.year == y)
    o["K7 one star or more"] = row(yes, 1); o["K7 two stars or more"] = row(yes, 2); o["K8 both 2011-2015"] = row((a.y <= 2015) & (b.y <= 2015)); o["K8 both 2016+"] = row((a.y >= 2016) & (b.y >= 2016))
    e = d[ex]; o["K9 star gap vs weight gap, correlation"] = {c: round(float(e[c].corr(e.lw)), 3) for c in ("OVERALL_STARS", "OVERALL_FRNT_STARS", "OVERALL_SIDE_STARS", "ROLLOVER_STARS")}
    for c in ("OVERALL_FRNT_STARS", "OVERALL_SIDE_STARS", "ROLLOVER_STARS"): k, n = clogit(e, [c, "lw"]); o["K9 " + c] = {"n": n, "star": [round(float(v), 3) for v in (k.params.iloc[0], *k.conf_int().iloc[0])]}
    x = pd.concat([a, b], ignore_index=True); o["K9 mean pounds by stars"] = {str(k): [int(v), int(n)] for k, v, n in x[x.year >= 2020].assign(s=x.OVERALL_STARS.round()).groupby("s").CURB_WEIGHT.agg(["mean", "size"]).itertuples()}
    va, vb = pd.to_numeric(a.CURBWEIGHTLB, errors="coerce"), pd.to_numeric(b.CURBWEIGHTLB, errors="coerce"); ok = va.between(1500, 9000) & vb.between(1500, 9000); q = d[ex & ok].copy(); q["lw"] = np.log(va / vb)[q.index]; g = q[q.lw != 0]
    o["K10 weight from VIN"] = {"pairs": len(g), "weight": round(float(((g.lw > 0) == (g.live == 1)).mean()), 3)} if len(g) > 50 else {"pairs": len(g)}
    (OUT / "results_attempts.json").write_text(json.dumps(o, indent=1)); [print(k, v) for k, v in o.items()]


def seal():
    """Forecast for the 2025 crash file (not out yet), frozen: expected shares with ranges for a file of about 1,400 pairs, and the car-only model's coefficients."""
    import hashlib
    from datetime import datetime
    from sklearn.linear_model import LogisticRegressionCV, LogisticRegression
    d = frame(); X = [c for c in NUM if c not in ("AGE", "male", "belt")] + ["lw"]; Z = d[X].astype(float); sd = Z.std().replace(0, 1); Zs = (Z / sd).fillna(0)
    m = LogisticRegressionCV(Cs=np.logspace(-4, 1, 11), cv=5, fit_intercept=False, scoring="neg_log_loss", max_iter=2000).fit(Zs, d.live); w = LogisticRegression(C=1e6, fit_intercept=False).fit(d[["lw"]], d.live)
    e = d[d.year >= 2020]; r = np.random.default_rng(9); right = lambda z, c: float(((z[c] > 0) == (z.live == 1)).mean()); n = 1400; F = {}
    def rng_(mask, c): v = [right(q[mask(q)], c) for q in (e.iloc[r.integers(0, len(e), n)] for _ in range(1000))]; return [round(right(e[mask(e)], c), 3), *[round(float(x), 3) for x in np.percentile(v, [5, 95])]]
    dif = lambda q: (q.OVERALL_STARS.abs() >= .5) & (q.CURB_WEIGHT != 0); F["better_rated_driver_lived"] = rng_(dif, "OVERALL_STARS"); F["heavier_driver_lived"] = rng_(dif, "CURB_WEIGHT"); F["better_rated_lived_within_250_lb"] = rng_(lambda q: (q.CURB_WEIGHT.abs() <= 250) & (q.OVERALL_STARS.abs() >= .5), "OVERALL_STARS")
    nop = lambda q: dif(q) & (q.pickup == 0) & q.both_no_pickup; pa, pb, _ = pairs(); e = e.assign(both_no_pickup=((pa.pickup == 0) & (pb.pickup == 0)).reindex(e.index)); F["better_rated_lived_no_pickups"] = rng_(nop, "OVERALL_STARS")
    o = {"made": datetime.now().isoformat(timespec="minutes"), "for": "FARS 2025, first release", "ranges": "90%, for about 1,400 pairs", "forecast": F, "claims": ["weight right more often than stars, range of the difference without zero", "one star worth 50 to 450 pounds", "the car-only model has a lower log loss than weight alone"],
         "model": {"sd": {k: float(v) for k, v in sd.items()}, "coef": dict(zip(X, map(float, m.coef_[0]))), "weight_only": float(w.coef_[0][0]), "missing": 0}}
    p = Path("ledger/world2027/stars_2025file.json"); assert not p.exists(); t = json.dumps(o, indent=1); p.write_text(t, encoding="utf8", newline="\n"); h = hashlib.sha256(p.read_bytes()).hexdigest()
    with open("ledger/world2027/seals.txt", "a", encoding="utf8", newline="\n") as f: f.write(f"{datetime.now():%Y-%m-%d %H:%M} ET stars_2025file.json {h}\n")
    print(h[:12], json.dumps(F))


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "build": build()
    if a == "cover":       # matching only, no outcome is read
        x = pd.read_parquet(D / "cars.parquet"); x = x[(x.y >= 2011) & (x.y <= 2025) & x.pv]; x = match(x); print(len(x), x.how.value_counts(normalize=True).round(3).to_dict(), "with overall stars", round(x.OVERALL_STARS.notna().mean(), 3), "with weight", round(x.CURB_WEIGHT.notna().mean(), 3))
        print(x[x.how == "none"].groupby(["mk", "md"]).size().sort_values(ascending=False).head(25).to_string()); print(x[(x.how != "none") & x.OVERALL_STARS.isna()].groupby(["mk", "md"]).size().sort_values(ascending=False).head(15).to_string())
        print(x.OVERALL_STARS.round(1).value_counts(normalize=True).head(8).round(3).to_dict())
        c = x[x.OVERALL_STARS.notna() & x.CURB_WEIGHT.notna()].groupby(["year", "ST_CASE"]).size(); print("crashes with both cars rated, by year", (c == 2).groupby(level=0).sum().to_dict())
    if a == "practice": look(2011, 2019, "practice")
    if a == "exam": look(2020, 2024, "exam")
    if a == "carmodel": carmodel()
    if a == "attempts": attempts()
    if a == "seal": seal()
