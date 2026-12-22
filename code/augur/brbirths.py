"""Every birth in Brazil (SINASC, the health ministry's open file), and whether newborns' scores reset at shift changes there too (Claude, 2026-12-22; plan: plans/patterns.md, H10)

python -m augur.brbirths load 2022 2023 | run 2022 2023      zip files in AUGUR_DATA/births_br, from opendatasus. Population statistics, not advice about a birth."""
from __future__ import annotations
import json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from .birthscan import OUT

D = DATA / "births_br"
COLS = dict(CODESTAB="hosp", LOCNASC="place", GRAVIDEZ="plur", PARTO="route", HORANASC="tt", APGAR1="ap1", APGAR5="ap5", PESO="bw", SEMAGESTAC="weeks", STTRABPART="indl", STCESPARTO="before", TPNASCASSI="attend", TPFUNCRESP="filler", IDADEMAE="mage", QTDFILVIVO="kids", DTNASC="date", CODMUNNASC="town")


def load(*years):
    for y in map(int, years):
        z = zipfile.ZipFile(D / f"SINASC_{y}.zip"); L = []
        for T in pd.read_csv(z.open(max(z.infolist(), key=lambda i: i.file_size)), sep=";", encoding="latin-1", dtype=str, usecols=list(COLS), chunksize=400000): L.append(pd.DataFrame({b: pd.to_numeric(T[a], errors="coerce").fillna(-1).astype(np.int32) for a, b in COLS.items()}))
        T = pd.concat(L, ignore_index=True); T.to_parquet(D / f"br{y}.parquet", compression="zstd"); print(y, "births", len(T), "hour ok", round(float((T.tt.between(0, 2359) & (T.tt % 100 < 60)).mean()), 4), "score ok", round(float(T.ap5.between(0, 10).mean()), 4), "tens", round(float((T.ap5 == 10).mean()), 4), "nines", round(float((T.ap5 == 9).mean()), 4), "canal", round(float((T.route == 1).mean()), 3), "hospital", round(float((T.place == 1).mean()), 3), "not induced", round(float((T.indl == 2).mean()), 3), "hospitals", T.hosp.nunique(), flush=True)


def read(years, route=(1,), indl=(2,)):
    T = pd.concat([pd.read_parquet(D / f"br{y}.parquet") for y in years], ignore_index=True); return T[(T.place == 1) & (T.plur == 1) & T.route.isin(route) & T.indl.isin(indl) & T.tt.between(0, 2359) & (T.tt % 100 < 60) & T.ap5.between(0, 10) & (T.hosp > 0)].reset_index(drop=True)


def tables(T, hit):
    """Hospitals x minute-of-day quarter hours: births and hits. The windows of H8 fall on quarter hours."""
    h, _ = pd.factorize(T.hosp); q = (T.tt // 100 * 4 + T.tt % 100 // 15).values; n = np.zeros((h.max() + 1, 96)); k = n.copy(); np.add.at(n, (h, q), 1); np.add.at(k, (h, q), np.asarray(hit, float)); return n, k


def moves(n, k, B=500, seed=3):
    """Percent change in the share of hits, hour after (h:15 to h+1:14) against hour before (h-1:45 to h:44 less an hour), all 24 hours; ranges by resampling hospitals."""
    I = lambda a: np.arange(a, a + 4) % 96; rng = np.random.default_rng(seed); H = len(n)
    def f(N, K): return np.array([100 * (K[I(4 * h + 1)].sum() / N[I(4 * h + 1)].sum() / (K[I(4 * h - 5)].sum() / N[I(4 * h - 5)].sum()) - 1) for h in range(24)])
    def g(N, K): a = lambda i, j: K[i:j].sum() / N[i:j].sum(); b = lambda i, j: K[i:j].sum() / N[i:j].sum(); return np.array([100 * (a(64, 75) / b(29, 40) - 1), 100 * (a(16, 27) / b(77, 88) - 1)])      # 16:00 to 18:45 against 7:15 to 10:00; 4:00 to 6:45 against 19:15 to 22:00
    W = rng.multinomial(H, np.ones(H) / H, size=B).astype(float); N, K = W @ n, W @ k; m, w = f(n.sum(0), k.sum(0)), g(n.sum(0), k.sum(0)); bm, bw = np.array([f(a, b) for a, b in zip(N, K)]), np.array([g(a, b) for a, b in zip(N, K)]); return m, np.percentile(bm, [2.5, 97.5], axis=0), w, np.percentile(bw, [2.5, 97.5], axis=0)


def report(name, T, hit):
    n, k = tables(T, hit); m, r, w, wr = moves(n, k); o = np.argsort(-np.abs(m)); R = dict(births=int(n.sum()), hospitals=len(n), share=round(100 * float(k.sum() / n.sum()), 2), seven=[round(float(v), 2) for v in (m[7], *r[:, 7])], nineteen=[round(float(v), 2) for v in (m[19], *r[:, 19])], two_largest=[int(v) for v in o[:2]], all_hours=[round(float(v), 2) for v in m], wear_day=[round(float(v), 2) for v in (w[0], *wr[:, 0])], wear_night=[round(float(v), 2) for v in (w[1], *wr[:, 1])], half_hours=[round(100 * float(k[:, i:i + 2].sum() / n[:, i:i + 2].sum()), 3) for i in range(0, 96, 2)]); print(name, json.dumps(R), flush=True); return R


def run(*years):
    T = read(list(map(int, years))); R = {"tens at five minutes": report("tens at five minutes", T, T.ap5 == 10)}; a = R["tens at five minutes"]; z = lambda v: v[1] > 0 or v[2] < 0
    R["R1 a reset at both"] = bool(set(a["two_largest"]) == {7, 19} and z(a["seven"]) and z(a["nineteen"])); R["R2 both are rises"] = bool(a["seven"][1] > 0 and a["nineteen"][1] > 0); R["R3 wear in both shifts"] = bool(a["wear_day"][2] < 0 and a["wear_night"][2] < 0); R["verdict"] = "the same in Brazil" if all(R[k] for k in list(R) if k[0] == "R") else "a reset, but another direction" if R["R1 a reset at both"] and not R["R2 both are rises"] else "not in Brazil"
    [print(k, v) for k, v in R.items() if k[0] == "R" or k == "verdict"]; (OUT / f"brazil_{years[0]}_{years[-1]}.json").write_text(json.dumps(R, indent=1))


def within(n, k, B=500, seed=3):
    """Points (share x 100) after against before, compared inside each hospital and then added up (weight n1 n0 / (n1 + n0)); ranges by resampling hospitals. Also: how many single hospitals move by more than 3 standard errors, up and down, at each hour."""
    I = lambda a: np.arange(a, a + 4) % 96; rng = np.random.default_rng(seed); H = len(n); D_, W_, Z = np.zeros((24, H)), np.zeros((24, H)), np.zeros((24, H))
    for h in range(24):
        n1, n0, k1, k0 = n[:, I(4 * h + 1)].sum(1), n[:, I(4 * h - 5)].sum(1), k[:, I(4 * h + 1)].sum(1), k[:, I(4 * h - 5)].sum(1); ok = (n1 > 0) & (n0 > 0); w = np.where(ok, n1 * n0 / np.maximum(n1 + n0, 1), 0); d = np.where(ok, k1 / np.maximum(n1, 1) - k0 / np.maximum(n0, 1), 0); q = (k1 + k0) / np.maximum(n1 + n0, 1); D_[h], W_[h] = d * w, w; big = ok & (np.minimum(n1, n0) >= 40) & (q > 0.02) & (q < 0.98); Z[h] = np.where(big, d / np.sqrt(np.maximum(q * (1 - q), 1e-9) / np.maximum(w, 1e-9)), 0)
    m = 100 * D_.sum(1) / W_.sum(1); b = rng.multinomial(H, np.ones(H) / H, size=B).astype(float); bm = 100 * (b @ D_.T) / (b @ W_.T); r = np.percentile(bm, [2.5, 97.5], axis=0); return m, r, (Z > 3).sum(1), (Z < -3).sum(1), (Z != 0).sum(1)


def after(*years):
    """After the verdict (H10), not part of it."""
    R = {}
    for name, route, indl, col, hit in (("tens at five minutes, not induced", (1,), (2,), "ap5", lambda v: v == 10), ("tens at five minutes, induced", (1,), (1,), "ap5", lambda v: v == 10), ("tens at five minutes, caesarean after labour or not", (2,), (1, 2), "ap5", lambda v: v == 10), ("nine or ten at one minute, not induced", (1,), (2,), "ap1", lambda v: v >= 9), ("under 7 at five minutes, not induced", (1,), (2,), "ap5", lambda v: v < 7)):
        T = read(list(map(int, years)), route, indl); T = T[T[col].between(0, 10)]; n, k = tables(T, hit(T[col])); m, r, up, dn, nh = within(n, k); o = np.argsort(-np.abs(m)); R[name] = dict(births=len(T), share=round(100 * float(k.sum() / n.sum()), 2), points_by_hour=[round(float(v), 2) for v in m], seven=[round(float(v), 2) for v in (m[7], *r[:, 7])], nineteen=[round(float(v), 2) for v in (m[19], *r[:, 19])], largest=[int(v) for v in o[:3]], hospitals_up=up.tolist(), hospitals_down=dn.tolist(), hospitals_tested=nh.tolist()); print(name, json.dumps(R[name]), flush=True)
    (OUT / f"brazil_after_{years[0]}_{years[-1]}.json").write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
