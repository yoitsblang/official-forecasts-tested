"""F344, later look, not part of the test: trying to break the cursed location.   python -m augur.cursed_break"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import cursed as C

S = ["one short", "two short", "three or more short"]; L = ["last one 5 years or more"]


def main():
    O = {}
    for k, (a, b) in {"2014 to 2016": (2014, 2016), "2021 to 2023": (2021, 2023), "2006 to 2013": (2006, 2013)}.items():
        o = C.rows("food", a, b); m = o[~o.shared & ~o.takeover & (o.group != "unknown")].reset_index(drop=True); R = {"as in the test": C.ratio(m, S, L, 300)}
        R["license of the one before had ended (30 days or more)"] = C.ratio(m[~m.vacant.lt(30)], S, L, 300); R["never two licenses at once"] = C.ratio(m[(m.live == 0)], S, L, 300); z = m[m.others == 0]; R["first place of its owner"] = C.ratio(z, S, L, 300)
        for y in (2.2, 4.2): w = m.assign(gone=(m.life < y).astype(float)); R[f"gone within {y} years"] = C.ratio(w, S, L, 300) if b < 2022 or y < 3 else None
        # placebo: the history of the nearest other address with a food place before
        from scipy.spatial import cKDTree
        q = m[m.lat.notna()].reset_index(drop=True); X = np.c_[q.lat * 111., q.lon * 82.5]; h = C.rows("food", 2004, b); h = h[~h.shared & h.lat.notna() & (h.group != "unknown") & (h.group != "no place before")].reset_index(drop=True); T = cKDTree(np.c_[h.lat * 111., h.lon * 82.5]); d, j = T.query(X, k=60); g = []
        for i in range(len(q)): c = [x for x in j[i] if h.spot[x] != q.spot[i] and abs((h.start[x] - q.start[i]).days) < 900 and h.start[x] < q.start[i]]; g.append(h.group[c[0]] if c else "unknown")
        R["placebo: history of a neighbor address"] = C.ratio(q.assign(group=g), S, L, 300)
        # model: area, kind, owner, year held together
        from sklearn.linear_model import LogisticRegression
        m["around"] = C.near(o).take(np.flatnonzero((~o.shared & ~o.takeover & (o.group != "unknown")).to_numpy())); u = m[m.around.notna() & m.group.isin(S + L)]; F = pd.DataFrame({"short": u.group.isin(S).astype(float), "around": u.around, "eat": (u.kind == "eat") * 1., "store": (u.kind == "store") * 1., "other": (u.others > 0) * 1., "many": (u.others > 5) * 1., "vac": np.log1p(u.vacant), "yr": u.yr - a}); f = LogisticRegression(C=1e4, max_iter=2000).fit(F, u.gone); p1, p0 = f.predict_proba(F.assign(short=1.))[:, 1].mean(), f.predict_proba(F.assign(short=0.))[:, 1].mean(); R["all held together: gone after short, after long"] = [C.r3(p1), C.r3(p0), C.r3(p1 / p0)]
        O[k] = R
    # does it wear off: last one lived 5 years or more, by whether the one before that was short
    g = pd.read_parquet(C.D / "food_lives.parquet"); g = g.sort_values("start"); by = {s: v for s, v in g.groupby("spot")}; o = pd.concat([C.rows("food", 2006, 2016), C.rows("food", 2021, 2023)]); m = o[~o.shared & ~o.takeover & (o.group == L[0])]; W = []
    for r in m.itertuples(): P = [p for p in by[r.spot].itertuples() if p.start < r.start and p.account_number != r.account_number]; P = sorted(P, key=lambda p: min(p.end, r.start)); W.append(np.nan if len(P) < 2 or P[-2].first not in ("ISSUE", "C_LOC") else float(P[-2].life < 3))
    m = m.assign(w=W); O["after a long life"] = {k: dict(n=int(len(v)), gone=C.r3(v.gone.mean())) for k, v in (("the one before that was short", m[m.w == 1]), ("the one before that was not", m[m.w == 0]), ("none known", m[m.w.isna()]))}
    Path("research/cursed/break.json").write_text(json.dumps(O, indent=1), encoding="utf8"); return O


if __name__ == "__main__":
    for k, v in main().items(): print(k); [print("   ", a, b) for a, b in v.items()]
