"""F333: an insurer refused care; does the independent review overrule it? (plan research/denied/PLAN.md; Claude, 2026-12-26). python -m augur.denied practice | exam | ..."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "imr"; R = Path("research/denied")
STOP = re.compile(r"(?i)\b(current medical|supports?|supported|supporting|does|did|do|not|documentation|documented|records?|therefore|however|based on|because|evidence|criteria|guidelines?|literature|safe|effective|efficacy|standard of care|necessary|failed|demonstrat\w+|the (health )?plan|the physician|the reviewer|reviewer|three physician|one physician|findings?|not medically|medically necessary|medical necessity|denied|denial|uph[eo]ld|overturn\w*|appropriate|likely to be|is indicated|was indicated|unlikely|beneficial)\b")


def asked(t):
    """What was asked for: the sentence that holds "request", cut at the first full stop and before any word of judgment."""
    t = re.sub(r"\s+", " ", t or ""); m = re.search(r"(?i)\brequest(ed|ing|s)?\b", t)
    if not m: return ""
    x = t[m.end():m.end() + 400]; x = re.split(r"(?<![A-Z]\.[A-Z])(?<!\bU\.S)(?<!\bvs)\.\s|;|\?", x)[0]; s = STOP.search(x); x = x[:s.start()] if s else x
    x = re.sub(r"(?i)^\W*(prospective|retrospective|concurrent)?\s*(authorization|reimbursement|coverage)?( and|/|,)?\s*(authorization|coverage|reimbursement)?\s*(for|of)?\s*(the )?", "", x); return x.strip(" ,.:")[:250]


def load(hi=2022):
    d = pd.read_csv(D / "imr.csv", dtype=str, encoding_errors="replace").drop_duplicates("ReferenceID"); d["y"] = d.ReportYear.astype(int); d = d[d.y <= hi].copy(); d["won"] = d.Determination.str.startswith("Overturned").astype(int); d["ask"] = d.Findings.fillna("").map(asked); return d.reset_index(drop=True)


CAT = ["DiagnosisCategory", "DiagnosisSubCategory", "TreatmentCategory", "TreatmentSubCategory", "Type", "AgeRange", "PatientGender", "IMRType"]
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))


def shrunk(tr, te, keys, base, k=20):
    g = tr.groupby(keys).won.agg(["sum", "size"]); g = (g["sum"] + k * base) / (g["size"] + k); ix = pd.MultiIndex.from_frame(te[keys]) if len(keys) > 1 else te[keys[0]]; return pd.Series(g.reindex(ix).values, index=te.index).fillna(base).values


def fit(tr, te, half=3., C=.35, words=True, cats=True):
    """Logistic model on the groups and on the words of what was asked for; older years count less (half every `half` years)."""
    from scipy.sparse import hstack; from sklearn.feature_extraction.text import TfidfVectorizer; from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import OneHotEncoder
    w = .5 ** ((tr.y.max() - tr.y.values) / half); A, B = [], []
    if cats:
        j = lambda d: np.c_[d[CAT].fillna("?").values, (d.TreatmentCategory.fillna("?") + "|" + d.Type).values, (d.TreatmentCategory.fillna("?") + "|" + d.DiagnosisCategory.fillna("?")).values, (d.TreatmentSubCategory.fillna("?") + "|" + d.Type).values]
        o = OneHotEncoder(handle_unknown="ignore", min_frequency=8).fit(j(tr)); A.append(o.transform(j(tr))); B.append(o.transform(j(te)))
    if words: v = TfidfVectorizer(ngram_range=(1, 2), min_df=6, sublinear_tf=True, token_pattern=r"(?u)\b[a-zA-Z][\w-]+\b").fit(tr.ask.str.lower()); A.append(v.transform(tr.ask.str.lower()) * 2); B.append(v.transform(te.ask.str.lower()) * 2)
    m = LogisticRegression(C=C, max_iter=400).fit(hstack(A).tocsr(), tr.won.values, sample_weight=w); fit.last = (m, v if words else None, A[0].shape[1] if cats else 0); return m.predict_proba(hstack(B).tocsr())[:, 1]


def walk(d, years, **k):
    L = []
    for Y in years:
        tr, te = d[d.y < Y], d[d.y == Y]; b = tr[tr.y == Y - 1].won.mean(); r5 = tr[tr.y >= Y - 5]; q = te[["ReferenceID", "y", "won", "ask"] + CAT].copy(); q["last"] = b; q["table"] = shrunk(r5, te, ["TreatmentCategory", "Type"], r5.won.mean()); q["ours"] = fit(tr, te, **k); L.append(q)
    return pd.concat(L)


def practice():
    d = load(2022)
    for k in (dict(half=3), dict(half=6), dict(half=1.5), dict(half=3, C=.15), dict(half=3, C=.8), dict(half=3, words=False), dict(half=3, cats=False)):
        q = walk(d, range(2017, 2023), **k); s = {c: ll(q[c], q.won).mean() for c in ("last", "table", "ours")}; print(k, {a: round(b, 4) for a, b in s.items()}, "gain on table", round(100 * (1 - s["ours"] / s["table"]), 1), {y: round(ll(g.ours, g.won).mean() - ll(g.table, g.won).mean(), 3) for y, g in q.groupby("y")})


ASK = {"knee gel shots": r"euflexxa|monovisc|orthovisc|synvisc|hyaluron|gel-one|durolane|supartz", "hepatitis C drugs": r"mavyret|harvoni|epclusa|sovaldi|zepatier|vosevi", "weight or diabetes shots (Wegovy and its kind)": r"wegovy|saxenda|ozempic|mounjaro|semaglutide|liraglutide|zepbound|tirzepatide", "continuous glucose monitor": r"continuous glucose", "face surgery for gender care": r"facial feminization", "Dupixent": r"dupixent", "migraine drugs": r"aimovig|emgality|ajovy|ubrelvy|nurtec|qulipta", "Botox": r"botox|onabotulinum", "residential treatment": r"residential treatment|\bRTC\b", "magnetic brain stimulation (TMS)": r"transcranial", "antibody infusions (IVIG)": r"immunoglobulin|\bIVIG\b", "MRI": r"\bMRI\b", "genetic test": r"genetic|genomic", "autism therapy (ABA)": r"applied behavio|\bABA\b", "proton beam": r"proton", "opioid pain drugs": r"norco|oxycodone|morphine|percocet|oxycontin|hydrocodone", "physical therapy": r"physical therapy", "skilled nursing": r"skilled nursing", "power wheelchair or scooter": r"power wheelchair|scooter|power operated", "lipoprotein test": r"lipoprotein"}


def asks(d): return {k: d[d.ask.str.contains(x, case=False, regex=True)] for k, x in ASK.items()}


def exam():
    """Opened once: 2023 to 2026."""
    f = R / "exam.json"; assert not f.exists(), "already opened"; d = load(2026); q = walk(d, range(2023, 2027), half=2, C=.15); q["nowords"] = walk(d, range(2023, 2027), half=2, C=.15, words=False).ours.values; q.to_parquet(D / "exam.parquet"); O = report(d, q); f.write_bytes(json.dumps(O, indent=1, ensure_ascii=False).encode()); print(json.dumps(O, indent=0, ensure_ascii=False))


def report(d, q):
    L = {c: ll(q[c], q.won).values for c in ("last", "table", "nowords", "ours")}; rng = np.random.default_rng(33); g = lambda a, b, i=slice(None): round(float(100 * (1 - L[a][i].mean() / L[b][i].mean())), 2); B = [rng.integers(0, len(q), len(q)) for _ in range(2000)]; ci = lambda a, b: [round(float(v), 2) for v in np.percentile([g(a, b, i) for i in B], [2.5, 97.5])]
    O = dict(rows=len(q), won=round(float(q.won.mean()), 4), by_year={int(y): dict(n=len(v), won=round(float(v.won.mean()), 3), ours_on_table=round(float(100 * (1 - ll(v.ours, v.won).mean() / ll(v.table, v.won).mean())), 1)) for y, v in q.groupby("y")}, logloss={k: round(float(v.mean()), 4) for k, v in L.items()}, ours_on_table=[g("ours", "table"), ci("ours", "table")], words_add=[g("ours", "nowords"), ci("ours", "nowords")])
    O["bands"] = [dict(band=[lo, hi], n=len(v), said=round(float(v.ours.mean()), 3), came=round(float(v.won.mean()), 3)) for lo, hi in ((0, .25), (.25, .4), (.4, .5), (.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, 1)) for v in [q[(q.ours >= lo) & (q.ours < hi)]] if len(v)]
    a, b = asks(d[(d.y >= 2018) & (d.y <= 2022)]), asks(q); O["asks"] = {k: dict(before=[len(a[k]), round(float(a[k].won.mean()), 3)], now=[len(b[k]), round(float(b[k].won.mean()), 3)], said=round(float(b[k].ours.mean()), 3), by_year={int(y): [len(v), round(float(v.won.mean()), 2)] for y, v in b[k].groupby("y")}) for k in ASK if len(b[k])}
    h = d[(d.y >= 2019) & (d.y <= 2022)].groupby(["TreatmentSubCategory", "Type"]).won.agg(["size", "mean"]); h = h[h["size"] >= 25]; ix = pd.MultiIndex.from_frame(q[["TreatmentSubCategory", "Type"]])
    for n, k in (("groups that won 85% or more", h.index[h["mean"] >= .85]), ("groups that won 25% or less", h.index[h["mean"] <= .25])): v = q[ix.isin(k)]; O[n] = dict(groups=["|".join(x) for x in k], cases=len(v), won=round(float(v.won.mean()), 3) if len(v) else None)
    e = q.assign(k=q.TreatmentSubCategory.fillna("?") + q.Type)
    def inside(c, a, b):
        t = e[e[c].isin([a, b])].groupby(["k", c]).won.agg(["size", "sum"]).unstack(fill_value=0); n1, n2, s1, s2 = t[("size", a)], t[("size", b)], t[("sum", a)], t[("sum", b)]; o = (n1 > 0) & (n2 > 0); w = (n1 * n2 / (n1 + n2))[o]; return round(float(100 * (w * (s1 / n1 - s2 / n2)[o]).sum() / w.sum()), 1)
    O["inside the same treatment"] = {"urgent minus standard": inside("IMRType", "Expedited", "Standard"), "women minus men": inside("PatientGender", "Female", "Male")}; return O


def versus():
    """The forecast of F324 (augur/fightit.py, a day earlier) and this one on the same decisions."""
    a = pd.read_parquet("AUGUR_DATA/fightit/imr_forecast.parquet")[["ReferenceID", "p"]].drop_duplicates("ReferenceID").rename(columns={"p": "day_before"}); q = pd.read_parquet(D / "exam.parquet").merge(a, on="ReferenceID"); A, B = ll(q.day_before, q.won).values, ll(q.ours, q.won).values; r = np.random.default_rng(3); g = lambda i: 100 * (1 - B[i].mean() / A[i].mean()); c = [g(r.integers(0, len(q), len(q))) for _ in range(2000)]
    O = dict(rows=len(q), less_error=round(float(g(slice(None))), 2), range=np.percentile(c, [2.5, 97.5]).round(2).tolist(), by_year={int(y): round(float(g((q.y == y).values)), 1) for y in sorted(q.y.unique())}); (R / "versus.json").write_bytes(json.dumps(O, indent=1).encode()); print(O)


if __name__ == "__main__": globals()[sys.argv[1]]()
