"""Which babies die after their first four weeks, forecast from the birth certificate, against the usual sign (small or early) (Claude, 2026-12-22; plan: plans/patterns.md, H12)

python -m augur.firstyear link 2016 ... 2024 | run      CDC birth files and linked death files. Population statistics; not a tool to judge a parent or a baby."""
from __future__ import annotations
import json, subprocess, sys, zipfile
import numpy as np, pandas as pd
from .births import D, number
from .birthscan import NEED, OUT, NO, YES, facts

Z7 = os.environ.get("SEVENZIP", "7z"); MORE = "nicu vent vent6 surf abanti seiz anen spina heart cdh omph gast limb cleft clpal down chrom hypo itran bfed marp wtg previs cig2".split(); SUDDEN = ("R95", "R99", "W75")


def pipe(z, name): return subprocess.run([Z7, "e", "-so", str(z), name], capture_output=True).stdout


def link(*years):
    """For every birth that ended in death before the first birthday: its row in the birth file, age in days, cause."""
    for y in map(int, years):
        out = D / f"died{y}.parquet"; z = D / f"zip/{y + 1}PE{y}CO.zip"
        if out.exists(): print(y, "is there"); continue
        with zipfile.ZipFile(z) as Z: den = [i for i in Z.infolist() if "DEN" in i.filename.upper() and (f"VS{y % 100}LINK" in i.filename or f"VS{y}LINK" in i.filename)][0]; num = [i.filename for i in Z.infolist() if "NUM" in i.filename.upper()]
        run = subprocess.Popen([Z7, "e", "-so", str(z), den.filename], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1 << 22); f = run.stdout; head = f.readline(); n = len(head); left = head; L = []; k = 0
        while True:
            b = left + f.read(n * 60000 - len(left)); cut = len(b) // n * n; left = b[cut:]
            if not cut: break
            A = np.frombuffer(b[:cut], np.uint8).reshape(-1, n); i = np.flatnonzero((A[:, 370] >= 48) & (A[:, 370] <= 57)); L += [(k + int(j), bytes(A[j, 364:375])) for j in i]; k += len(A)
        run.wait(); W = pd.DataFrame(L, columns=["row", "key"]); R = []
        for m in num:
            b = pipe(z, m); q = b.split(b"\n"); R += [(l[364:375], int(l[1355:1358] or -1) if l[1355:1358].strip().isdigit() else -1, l[1367:1371].decode().strip()) for l in q if len(l) > 1375 and l[8:12] == str(y).encode()]
        R = pd.DataFrame(R, columns=["key", "age", "cause"]).drop_duplicates("key"); W = W.merge(R, on="key", how="left"); W["age"] = W.age.fillna(-1).astype(np.int16); W["cause"] = W.cause.fillna(""); W.drop(columns="key").to_parquet(out); print(y, "births", k, "deaths", len(W), "age found", round(float((W.age >= 0).mean()), 4), flush=True)


def year(y, keep=None, seed=1):
    """All facts at birth, one row a baby alive at 28 days. y = 1 died before the first birthday, 2 = suddenly and unexpectedly."""
    T = pd.read_parquet(D / f"b{y}.parquet", columns=sorted(set(NEED + MORE))); W = pd.read_parquet(D / f"died{y}.parquet"); d = np.zeros(len(T), np.int8); a = np.where(W.age.values >= 28, np.where(W.cause.str[:3].isin(SUDDEN), 2, 1), -1); d[W.row.values] = a
    ok = ((T.plur == 1) & T.resid.between(1, 3) & T.bw.between(227, 8165) & T.oe.between(17, 47)).values & (d >= 0)
    if keep is not None: ok &= (d > 0) | (np.random.default_rng(seed + y).random(len(T)) < keep)
    T, d = T[ok].reset_index(drop=True), d[ok]; F = facts(T).drop(columns=["month", "weekday", "hour"]); F["weeks"], F["weight"], F["score"] = T.oe.astype(np.int16), T.bw, T.ap5; F["exact age"], F["exact height"], F["exact bmi"], F["exact father age"] = T.mage, T.ht.where(T.ht.between(30, 78), -1), T.bmi, T.fage; F["gain"], F["visits"], F["birth order exact"], F["months since last"] = T.wtg, T.previs, T.lbo, T.illb; F["smoking late"] = T.cig2 + T.cig3; F["route"], F["presentation"] = T.rout, T.pres
    for c in MORE[:-4]: F["box " + c] = T[c]
    F["paternity box"] = T.marp; return F, d


def run(keep=.09):
    import lightgbm as lgb
    X, Y = zip(*(year(y, keep) for y in (2016, 2018, 2019, 2020))); X = pd.concat(X, ignore_index=True); Y = np.concatenate(Y); w = np.where(Y > 0, 1, 1 / keep); fe = list(X); t = (Y > 0).astype(np.uint8); print("learn", len(X), "deaths", int(t.sum()), "a thousand", round(1000 * float((t * w).sum() / w.sum()), 3), flush=True)
    P = dict(n_estimators=500, learning_rate=.04, num_leaves=31, min_child_samples=800, reg_lambda=30, colsample_bytree=.5, subsample=.7, subsample_freq=1, n_jobs=2, verbose=-1, seed=7); M = lgb.LGBMClassifier(**P).fit(X, t, w); A = lgb.LGBMClassifier(**{**P, "learning_rate": .08}, interaction_constraints=[[i] for i in range(len(fe))]).fit(X, t, w)
    cell = lambda F: (np.clip(F.weeks, 17, 47) - 17).values * 40 + np.minimum(F.weight.values // 250, 39); c = cell(X); k1, n1 = np.bincount(c, t, 1240), np.bincount(c, w, 1240); r0 = (t * w).sum() / w.sum(); rate = (k1 + 5 * r0 * 100) / (n1 + 500); S = []; leak = {}
    for y in range(2021, 2025):
        F, d = year(y); s = pd.DataFrame(dict(y=np.int16(y), d=d, ours=M.predict_proba(F[fe])[:, 1].astype(np.float32), added=A.predict_proba(F[fe])[:, 1].astype(np.float32), smooth=rate[cell(F)].astype(np.float32), small=((F.weight < 2500) | (F.weeks < 37)).values)); S.append(s)
        for q in fe:
            if F[q].nunique() < 40:
                g = pd.DataFrame(dict(x=F[q].values, z=d > 0)).groupby("x").z.agg(["size", "sum"])
                for i, v in g.iterrows(): e = leak.setdefault((q, int(i)), [0, 0]); e[0] += int(v["size"]); e[1] += int(v["sum"])
        del F
    S = pd.concat(S, ignore_index=True); base = float((S.d > 0).mean()); print("scored", len(S), "deaths", int((S.d > 0).sum()), "a thousand", round(1000 * base, 3)); print("leak check, over ten times the average:", [(q, i, n, round(1000 * k / n, 1)) for (q, i), (n, k) in leak.items() if n >= 1000 and k / n > 10 * base], flush=True); S.to_parquet(D / "firstyear_scored.parquet")


def report():
    S = pd.read_parquet(D / "firstyear_scored.parquet"); a = (S.d > 0).values; sud = (S.d == 2).values; k = int(S.small.sum()); rng = np.random.default_rng(2); R = dict(scored=len(S), deaths=int(a.sum()), sudden=int(sud.sum()), flagged=k)
    def top(v, k, w=None): v = v + rng.random(len(v)) * 1e-9; v = v if w is None else np.where(w, v, -1); z = np.zeros(len(v), bool); z[np.argpartition(-v, k)[:k]] = True; return z
    Z = {"usual sign": S.small.values, "weight and weeks, smooth": top(S.smooth.values.astype(float), k), "facts added up": top(S.added.values.astype(float), k), "ours": top(S.ours.values.astype(float), k)}
    for n, z in Z.items(): R[n] = dict(found=int((a & z).sum()), share=round(float((a & z).sum() / a.sum()), 4), one_in=round(float(1 / a[z].mean())), sudden=int((sud & z).sum()), years={int(y): int((a & z & (S.y == y)).sum()) for y in range(2021, 2025)})
    for n in list(Z)[:3]: g, l = int((a & Z["ours"] & ~Z[n]).sum()), int((a & ~Z["ours"] & Z[n]).sum()); b = rng.poisson(g, 4000) - rng.poisson(l, 4000); R["ours more than " + n] = [g - l, *(int(v) for v in np.percentile(b, [2.5, 97.5]))]
    q = ~S.small.values; m = int(q.sum()) // 10; z = top(S.ours.values.astype(float), m, q); h = top(S.added.values.astype(float), m, q); lo = top(-S.ours.values.astype(float) + 1, m, q); R["normal weight and on time"] = dict(babies=int(q.sum()), deaths=int((a & q).sum()), per_1000=round(1000 * float(a[q].mean()), 3), top_tenth_per_1000=round(1000 * float(a[z].mean()), 3), top_tenth_share=round(float((a & z).sum() / (a & q).sum()), 4), added_up_share=round(float((a & h).sum() / (a & q).sum()), 4), bottom_tenth_per_1000=round(1000 * float(a[lo].mean()), 3), sudden_share=round(float((sud & z).sum() / (sud & q).sum()), 4))
    o = np.argsort(np.argsort(S.ours.values)) * 20 // len(S); R["twentieths, said and was per 1,000"] = [[round(1000 * float(S.ours.values[o == i].mean()), 2), round(1000 * float(a[o == i].mean()), 2)] for i in range(20)]
    d = R["ours more than usual sign"]; e = R["ours more than weight and weeks, smooth"]; f = R["ours more than facts added up"]; R["P1"] = bool(d[1] > 0 and all(R["ours"]["years"][y] > R["usual sign"]["years"][y] for y in range(2021, 2025))); R["P2"] = bool(e[1] > 0); R["P3"] = bool(f[1] > 0); R["verdict"] = "PASS" if R["P1"] and R["P2"] else "FAIL"; print(json.dumps(R, indent=0)); (OUT / "firstyear.json").write_text(json.dumps(R, indent=1))


STAY = ["box " + c for c in "nicu vent vent6 surf abanti seiz itran bfed".split()] + ["paternity box"]; SOCIAL = "mother school,father school,married,born in US,payer,smoking,smoking late,food aid,first checkup,visits,gain,father age,exact father age,paternity box,box bfed".split(",")
ILL = ["box " + c for c in "anen spina heart cdh omph gast limb cleft clpal hypo".split()]


def card(F):
    """Eleven yes or no facts, chosen from what is long known before any weight was seen."""
    y = lambda c: (F[c] == YES).values; return pd.DataFrame({"under 1,500 g or before 32 weeks": ((F.weight < 1500) | (F.weeks < 32)).values, "under 2,500 g or before 37 weeks": ((F.weight < 2500) | (F.weeks < 37)).values, "a birth defect ticked": np.logical_or.reduce([y(c) for c in ILL]) | F["box down"].isin([67, 80]).values | F["box chrom"].isin([67, 80]).values, "smoked in pregnancy": (F.smoking.isin([2, 3]) | F["smoking late"].between(1, 196)).values, "mother under 25": (F["exact age"] < 25).values, "third child or later": F["birth order exact"].between(3, 8).values, "next pregnancy within 18 months": F["gap before this pregnancy"].isin([1, 2, 3]).values, "not breastfed when leaving hospital": (F["box bfed"] == NO).values, "school: high school or less": F["mother school"].isin([1, 2, 3]).values, "not married": (F.married == 2).values, "no checkup in the first three months": F["first checkup"].isin([0, 4, 5, 6]).values}).astype(np.uint8)


def attack(keep=.09):
    """After the verdict (H12), not part of it: is it a paper effect, and does a card of points do the same?"""
    import lightgbm as lgb
    def get(Y_): X, Y = zip(*(year(y, keep, seed=5) for y in Y_)); return pd.concat(X, ignore_index=True), np.concatenate(Y)
    X, Y = get((2016, 2018, 2019, 2020)); V, U = get(range(2021, 2025)); w, v = np.where(Y > 0, 1, 1 / keep), np.where(U > 0, 1, 1 / keep); t, a = (Y > 0).astype(np.uint8), U > 0; small = ((V.weight < 2500) | (V.weeks < 37)).values; fe = list(X); R = {}
    def found(s, ok=None): ok = np.ones(len(a), bool) if ok is None else ok; k = (v * small)[ok].sum(); o = np.argsort(-(s[ok] + np.random.default_rng(1).random(ok.sum()) * 1e-9)); c = np.cumsum(v[ok][o]); z = c <= k; return round(float(a[ok][o][z].sum() / a[ok].sum()), 4)
    def go(name, cols, ok=None): m = lgb.LGBMClassifier(n_estimators=250, learning_rate=.08, num_leaves=31, min_child_samples=800, reg_lambda=30, colsample_bytree=.5, n_jobs=2, verbose=-1, seed=7).fit(X[cols], t, w); s = m.predict_proba(V[cols])[:, 1]; R[name] = dict(facts=len(cols), found=found(s, ok), usual_sign=round(float((a & small)[ok if ok is not None else slice(None)].sum() / a[ok if ok is not None else slice(None)].sum()), 4)); print(name, R[name], flush=True); return m, s
    m, s = go("everything", fe); imp = pd.Series(m.booster_.feature_importance("gain"), fe).sort_values(ascending=False); R["share of the gain"] = {k: round(float(q / imp.sum()), 3) for k, q in imp.head(18).items()}; print(R["share of the gain"], flush=True)
    full = np.logical_and.reduce([(V[c] != q).values for c, q in {"mother height": 7, "body mass index": 6, "mother school": 0, "married": 0, "born in US": 0, "payer": 0, "smoking": 4, "birth number": 0, "gap before this pregnancy": 8, "first checkup": 7, "food aid": 2, "diabetes in pregnancy": 2}.items()]) & V["box bfed"].isin([YES, NO]).values & V["box nicu"].isin([YES, NO]).values; R["complete records"] = dict(babies=round(float(v[full].sum())), share=round(float(v[full].sum() / v.sum()), 3), found=found(s, full), usual_sign=round(float((a & small & full).sum() / (a & full).sum()), 4)); print("complete records", R["complete records"], flush=True)
    go("without the boxes about the hospital stay", [c for c in fe if c not in STAY]); go("without social facts", [c for c in fe if c not in SOCIAL]); go("only weight, weeks, score, defects and the stay", ["weeks", "weight", "score", "box down", "box chrom", *ILL, *(c for c in STAY if c not in ("box bfed", "paternity box"))])
    C, G = card(X).values.astype(float), card(V).values.astype(float); names = list(card(X.head(5))); b = np.zeros(C.shape[1] + 1); b[0] = np.log((t * w).sum() / w.sum()); H_ = np.c_[np.ones(len(C)), C]
    for _ in range(60): p = 1 / (1 + np.exp(-H_ @ b)); b += np.clip(np.linalg.solve((H_ * (w * p * (1 - p))[:, None]).T @ H_ + np.eye(len(b)), H_.T @ (w * (t - p))), -.5, .5)
    u = np.sort(np.abs(b[1:]))[1]; pts = np.maximum(np.round(b[1:] / u), 0).astype(int); z = G @ pts; R["card"] = dict(points={n: int(q) for n, q in zip(names, pts)}, times={n: round(float(np.exp(q)), 2) for n, q in zip(names, b[1:])}, found=found(z), found_exact_weights=found(G @ b[1:]), table=[[int(i), round(float(v[z == i].sum())), int(a[z == i].sum()), round(1000 * float(a[z == i].sum() / v[z == i].sum()), 2)] for i in np.unique(z)]); print("card", json.dumps(R["card"]), flush=True); q = ~small; R["card, normal weight and on time"] = [[int(i), round(float(v[q & (z == i)].sum())), int(a[q & (z == i)].sum()), round(1000 * float(a[q & (z == i)].sum() / max(v[q & (z == i)].sum(), 1)), 2)] for i in np.unique(z[q])]; print(R["card, normal weight and on time"]); (OUT / "firstyear_attack.json").write_text(json.dumps(R, indent=1))


def fair():
    """After the verdict (H12): the same flags, looked at in each group of mothers. Race and ethnicity were not given to the model."""
    S = pd.read_parquet(D / "firstyear_scored.parquet"); k = int(S.small.sum()); v = S.ours.values + np.random.default_rng(2).random(len(S)) * 1e-9; z = np.zeros(len(S), bool); z[np.argpartition(-v, k)[:k]] = True; G = []
    for y in range(2021, 2025):
        T = pd.read_parquet(D / f"b{y}.parquet", columns=["plur", "resid", "bw", "oe", "mrace", "mhisp", "pay"]); W = pd.read_parquet(D / f"died{y}.parquet"); d = np.zeros(len(T), np.int8); d[W.row.values] = np.where(W.age.values >= 28, 1, -1); ok = ((T.plur == 1) & T.resid.between(1, 3) & T.bw.between(227, 8165) & T.oe.between(17, 47)).values & (d >= 0); G.append(T.loc[ok, ["mrace", "mhisp", "pay"]])
    G = pd.concat(G, ignore_index=True); assert len(G) == len(S); a, u = (S.d > 0).values, S.small.values; h = G.mhisp.between(1, 5).values; no = (G.mhisp == 0).values; R = {}
    for n, m in {"Hispanic": h, "White, not Hispanic": no & (G.mrace == 1).values, "Black, not Hispanic": no & (G.mrace == 2).values, "American Indian or Alaska Native": no & (G.mrace == 3).values, "Asian": no & (G.mrace == 4).values, "Medicaid": (G.pay == 1).values, "private insurance": (G.pay == 2).values}.items(): R[n] = dict(babies=int(m.sum()), deaths=int((a & m).sum()), per_1000=round(1000 * float(a[m].mean()), 2), usual_found=round(float((a & u & m).sum() / (a & m).sum()), 3), ours_found=round(float((a & z & m).sum() / (a & m).sum()), 3), usual_flags=round(float(u[m].mean()), 3), ours_flags=round(float(z[m].mean()), 3), usual_one_in=round(float(1 / a[u & m].mean())), ours_one_in=round(float(1 / a[z & m].mean())), said_per_1000=round(1000 * float(S.ours.values[m].mean()), 2)); print(n, R[n], flush=True)
    (OUT / "firstyear_fair.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
