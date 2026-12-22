"""Operating rooms at shift change in Mexico: how far caesareans stop, and whether babies pay (Claude, 2026-12-22; plan: plans/patterns.md, H16 and H17)

python -m augur.orpause final      births of 2022 to 2025 by hour, one look. Hospital systems only, never single hospitals. Population statistics, not advice about a birth."""
from __future__ import annotations
import json, sys
import numpy as np, pandas as pd
from . import roundmx as r, brbirths as b
from .roundmx import D, OUT

W = [("morning", 435, 495, 330, 390), ("afternoon", 855, 915, 750, 810), ("evening", 1215, 1275, 1110, 1170)]      # the still hour, and an hour of the same length 105 minutes earlier, in minutes after midnight (chosen on 2021)
SYS = {"social security (IMSS)": ["IMS"], "health ministry (SSA)": ["SSA"], "IMSS-Bienestar": ["IMO"], "private": ["SMP"]}


def read(years):
    L = []
    for y in years:
        T = r.clean(y); X = pd.read_parquet(D / "ml.parquet"); X = X[(X.by == y) & (X.days < 7) & (X.cause.str[0] != "Q")]; T["dead"] = T.row.isin(X.row); T["y"] = y; T = T[(T.plur == 1) & (T.tt >= 0) & T.ap5.between(0, 10) & T.weeks.between(24, 43)]; L.append(T[["hosp", "y", "tt", "route", "ap5", "weeks", "bw", "dead"]])
    T = pd.concat(L, ignore_index=True); T["inst"] = T.hosp.str[2:5]; T["m"] = T.tt // 100 * 60 + T.tt % 100; return T


def boot(H, f, B=1000, seed=3):
    """H: hospitals x numbers to add up; f turns the sums into the answer. Point and range by resampling hospitals."""
    rng = np.random.default_rng(seed); w = rng.multinomial(len(H), np.ones(len(H)) / len(H), size=B).astype(float); s = np.array([f(v) for v in w @ H]); return [round(float(v), 3) for v in (f(H.sum(0)), *np.nanpercentile(s, [2.5, 97.5]))]


def counts(T, cells):
    """Hospitals x cells; a cell is a true/false column."""
    h, _ = pd.factorize(T.hosp); return np.array([np.bincount(h, weights=c.astype(float), minlength=h.max() + 1) for c in cells]).T


def between(T, a, z): return ((T.m >= a) & (T.m < z)).values


def pause(T, route):
    X = T[T.route == route]; return {n: boot(counts(X, [between(X, a, z), between(X, c, d)]), lambda s: s[0] / s[1]) for n, a, z, c, d in W}


def harm(T, hit):
    """Trouble in the two hours round each still hour against the hour before and the hour after, compared inside each hospital and window (Mantel-Haenszel), range by resampling hospitals."""
    hit = np.asarray(hit); P = []
    for _, a, z, _, _ in W:
        p = between(T, a - 30, z + 30); q = between(T, a - 90, a - 30) | between(T, z + 30, z + 90); C = counts(T, [p, q, p & hit, q & hit]); n = np.maximum(C[:, 0] + C[:, 1], 1); P.append(np.c_[C[:, 2] * C[:, 1] / n, C[:, 3] * C[:, 0] / n, C])
    H = np.concatenate([v[None] for v in P]).sum(0); s = H.sum(0); return dict(ratio=boot(H[:, :2], lambda v: v[0] / v[1] if v[1] else np.nan), births_pause=int(s[2]), births_beside=int(s[3]), trouble_pause=int(s[4]), trouble_beside=int(s[5]), per_thousand=[round(1000 * float(s[4] / s[2]), 2), round(1000 * float(s[5] / s[3]), 2)])


def triage(T, w=W):
    """How many caesareans with a baby in serious trouble (score under 7) are left in the still hour, against how many caesareans are left."""
    X = T[T.route == 3]; low = (X.ap5 < 7).values; p = np.any([between(X, a, z) for _, a, z, _, _ in w], axis=0); q = np.any([between(X, c, d) for _, _, _, c, d in w], axis=0); H = counts(X, [p, q, p & low, q & low]); s = H.sum(0); return dict(all_left=boot(H, lambda s: s[0] / s[1]), in_trouble_left=boot(H, lambda s: s[2] / s[3]), ratio=boot(H, lambda s: s[2] / s[3] / (s[0] / s[1])), counts=[int(v) for v in s])


def final(*years):
    ys = list(map(int, years)) or [2022, 2023, 2024, 2025]; T = read(ys); Z = dict(years=ys, births=len(T), hospitals=int(T.hosp.nunique()))
    for n, c in SYS.items(): X = T[T.inst.isin(c)]; Z[n] = dict(births=len(X), hospitals=int(X.hosp.nunique()), caesareans_left=pause(X, 3), natural_births_left=pause(X, 1), triage_morning=triage(X, W[:1]), triage_all=triage(X))
    M = T[T.inst.eq("IMS")]; Z["P1 by year"] = {int(y): {n: v[0] for n, v in pause(M[M.y == y], 3).items()} for y in ys}; V = T[T.inst.isin(["IMS", "SSA"]) & (T.route == 1)]; N = T[T.inst.isin(["IMO", "SMP"]) & (T.route == 1)]
    Z["P2 natural births, score under 7, systems that stop"] = p2 = harm(V, V.ap5 < 7); Z["P2 the same, systems that do not stop"] = harm(N, N.ap5 < 7); Z["P3 natural births, died within 7 days, systems that stop"] = p3 = harm(V, V.dead); Z["natural births, score under 4"] = harm(V, V.ap5 < 4); Z["natural births, score under 9"] = harm(V, V.ap5 < 9); t = V[V.weeks >= 37]; Z["natural births at term, score under 7"] = harm(t, t.ap5 < 7); u = V[V.inst == "IMS"]; Z["natural births, IMSS alone, score under 7"] = harm(u, u.ap5 < 7); Z["natural births, how many before 37 weeks (should not move)"] = harm(V, V.weeks < 37)
    u = M[M.route == 1]; n, k = b.tables(u, u.ap5 >= 9); m, g, *_ = b.within(n, k); Z["H16 IMSS natural births, nine or ten"] = dict(points_by_hour=[round(float(v), 2) for v in m], eight=[round(float(v), 2) for v in (m[8], *g[:, 8])], twenty=[round(float(v), 2) for v in (m[20], *g[:, 20])], largest=[int(v) for v in np.argsort(-np.abs(m))[:3]])
    s = Z["social security (IMSS)"]; h = Z["H16 IMSS natural births, nine or ten"]; Z["rules"] = dict(P1=all(v[2] < .5 for v in s["caesareans_left"].values()) and all(v <= .5 for d in Z["P1 by year"].values() for v in d.values()) and all(v[1] > .75 for v in s["natural_births_left"].values()), P2_harm=p2["ratio"][1] > 1, P2_no_harm_over_10_percent=p2["ratio"][2] < 1.1, P3_harm=p3["ratio"][1] > 1, P3_no_harm_over_10_percent=p3["ratio"][2] < 1.1, P4=s["triage_morning"]["ratio"][1] > 1.5, H16=h["eight"][2] < 0 and h["twenty"][1] > 0)
    [print(k, json.dumps(v)) for k, v in Z.items()]; (OUT / ("orpause.json" if ys != [2021] else "orpause_2021.json")).write_text(json.dumps(Z, indent=1))


def fetal(y):
    """Fetal deaths of one year (statistics office, open data): minute of delivery, before or during labour, where, how."""
    import zipfile
    z = zipfile.ZipFile(D / f"edf_{y}.zip"); f = [i for i in z.infolist() if i.filename.lower().endswith(".csv") and "conjunto_de_datos/" in i.filename.lower()]; T = pd.concat([pd.read_csv(z.open(i), dtype=str, encoding="latin-1", low_memory=False).rename(columns=str.upper) for i in f], ignore_index=True); T.columns = [c.strip().lower().lstrip("\ufeff\u00ef\u00bb\u00bf") for c in T.columns]; g = lambda c: pd.to_numeric(T[c], errors="coerce").fillna(-1).astype(int) if c in T else pd.Series(-1, index=T.index)
    return pd.DataFrame(dict(y=y, m=g("horas") * 60 + g("minutos"), ok=g("horas").between(0, 23) & g("minutos").between(0, 59), when=g("ocu_part"), site=g("sitio_ocur"), how=g("pro_expu"), weeks=g("eda_prod"), plur=g("de_un_emba"), bw=g("pes_prod"), hosp=g("ent_ocurr") * 100000 + g("mun_ocurr") * 100 + g("sitio_ocur")))


def still(*years):
    """H18: babies who died during labour, delivered in the pause against the hours beside it, set against natural live births; deaths before labour are the placebo. Ranges by resampling town and hospital system."""
    T = pd.concat([fetal(int(y)) for y in years], ignore_index=True); Z = dict(years=list(map(int, years)), fetal_deaths=len(T), hour_known=round(float(T.ok.mean()), 4)); T = T[T.ok & (T.plur == 1) & (T.weeks.between(24, 43))]; J = json.loads((OUT / "orpause.json").read_text()); live = J["P2 natural births, score under 7, systems that stop"]; e = live["births_pause"] / live["births_beside"]; Z["natural live births, pause against beside"] = round(e, 4)
    def r2(X, e, lag=0): p = np.any([between(X, a - 30 + lag, z + 30 + lag) for _, a, z, _, _ in W], axis=0); q = np.any([between(X, a - 90 + lag, a - 30 + lag) | between(X, z + 30 + lag, z + 90 + lag) for _, a, z, _, _ in W], axis=0); H = counts(X, [p, q]); s = H.sum(0); return dict(ratio=boot(H, lambda v: v[0] / v[1] / e if v[1] else np.nan), pause=int(s[0]), beside=int(s[1]))
    S = T[T.site.isin([1, 3])]; a, b_ = S[S.when == 2], S[S.when == 1]; Z["S1 died during labour, systems that stop"] = s1 = r2(a, e); Z["S2 placebo: died before labour"] = s2 = r2(b_, e); Z["during labour, 28 weeks and more"] = r2(a[a.weeks >= 28], e); Z["during labour, 37 weeks and more"] = r2(a[a.weeks >= 37], e); Z["during labour, an hour later"] = r2(a, e, 60); Z["during labour, IMSS alone"] = r2(a[a.site == 3], e); Z["during labour, delivered naturally"] = r2(a[a.how.isin([5, 6])], e); x = J["P2 the same, systems that do not stop"]; Z["during labour, private hospitals"] = r2(T[(T.site == 9) & (T.when == 2)], x["births_pause"] / x["births_beside"])
    for n, l, h in (("2012 to 2019", 2012, 2019), ("2020 to 2025", 2020, 2025)): Z["during labour, " + n] = r2(a[a.y.between(l, h)], e) if a.y.between(l, h).any() else None
    Z["rules"] = dict(harm=s1["ratio"][1] > 1 and not s2["ratio"][1] > 1, no_harm_over_10_percent=s1["ratio"][2] < 1.1); [print(k, json.dumps(v)) for k, v in Z.items()]; (OUT / "orpause_still.json").write_text(json.dumps(Z, indent=1))


def later():
    """After the verdict of H18, not part of it: the same an hour, two hours later, each against live births shifted by the same time (the first run left them unshifted), with the placebo beside it."""
    F = pd.concat([fetal(y) for y in range(2012, 2026)], ignore_index=True); F = F[F.ok & (F.plur == 1) & F.weeks.between(24, 43) & F.site.isin([1, 3])]; L = read([2022, 2023, 2024, 2025]); L = L[L.inst.isin(["IMS", "SSA"])]; Z = {}
    for lag in (0, 60, 120):
        t = lambda X: X.assign(m=(X.m - lag) % 1440); p = lambda X: np.any([between(t(X), a - 30, z + 30) for _, a, z, _, _ in W], axis=0); q = lambda X: np.any([between(t(X), a - 90, a - 30) | between(t(X), z + 30, z + 90) for _, a, z, _, _ in W], axis=0)      # the clock is moved, so that windows can cross midnight
        for n, sel, lv in (("all births", F.how > -9, L.route > -9), ("born naturally", F.how.isin([5, 6]), L.route == 1), ("28 weeks and more", F.weeks >= 28, L.weeks >= 28), ("37 weeks and more", F.weeks >= 37, L.weeks >= 37)):
            X, Y = F[sel], L[lv]; e = p(Y).sum() / q(Y).sum(); C = counts(X, [p(X) & (X.when == 2), q(X) & (X.when == 2), p(X) & (X.when == 1), q(X) & (X.when == 1)]); Z[f"{lag} minutes later, {n}"] = dict(during_labour=boot(C, lambda v: v[0] / v[1] / e), before_labour=boot(C, lambda v: v[2] / v[3] / e), during_against_before=boot(C, lambda v: v[0] / v[1] / (v[2] / v[3])), live=round(float(e), 3), counts=[int(v) for v in C.sum(0)])
    [print(k, json.dumps(v)) for k, v in Z.items()]; (OUT / "orpause_later.json").write_text(json.dumps(Z, indent=1))


def hours():
    """After the test: births by half hour for the picture, and the attacks that were tried on the result (weekends, states, very early babies, times off the five-minute mark). Whole systems only."""
    T = read([2022, 2023, 2024, 2025]); q = T.m // 30; Z = {n: dict(caesareans=np.bincount(q[T.inst.isin(c) & (T.route == 3)], minlength=48).tolist(), natural=np.bincount(q[T.inst.isin(c) & (T.route == 1)], minlength=48).tolist()) for n, c in SYS.items()}
    M = T[T.inst.eq("IMS")].copy(); d = pd.concat([pd.read_parquet(D / f"mb{y}.parquet", columns=["date"]).assign(y=y) for y in (2022, 2023, 2024, 2025)]); d["row"] = d.groupby("y").cumcount(); Z["attacks"] = {"babies of 24 to 33 weeks": pause(M[M.weeks < 34], 3), "at term": pause(M[M.weeks >= 37], 3), "times not on a five-minute mark": pause(M[M.tt % 5 != 0], 3)}
    C = M[M.route == 3]; g = [(len(X), *[between(X, a, z).sum() / max(between(X, c, e).sum(), 1) for _, a, z, c, e in W]) for _, X in C.groupby(C.hosp.str[:2])]; g = np.array([v for v in g if v[0] >= 5000]); Z["attacks"]["states with 5,000 or more caesareans"] = dict(states=len(g), least_and_most_left={w[0]: [round(float(g[:, i + 1].min()), 2), round(float(g[:, i + 1].max()), 2)] for i, w in enumerate(W)})
    print(json.dumps(Z["attacks"])); (OUT / "orpause_hours.json").write_text(json.dumps(Z))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
