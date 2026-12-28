"""F408: discharge reports that are copies of another month. python -m augur.dmrcopy cut <year> | look <year>"""
import csv, gzip, io, sys, zipfile, zlib
from collections import Counter, defaultdict
import numpy as np, pandas as pd

D = "AUGUR_DATA/dmr/"
COL = "EXTERNAL_PERMIT_NMBR PERM_FEATURE_NMBR LIMIT_SET_DESIGNATOR PARAMETER_CODE MONITORING_LOCATION_CODE STATISTICAL_BASE_CODE VALUE_TYPE_CODE DMR_UNIT_CODE MONITORING_PERIOD_END_DATE DMR_VALUE_NMBR LIMIT_VALUE_NMBR EXCEEDENCE_PCT VALUE_RECEIVED_DATE DMR_FORM_VALUE_ID VERSION_NMBR PARAMETER_DESC".split()


def cut(y):
    """One thread, little memory: monthly lines with a plain measured number."""
    z = zipfile.ZipFile(D + f"fy{y}.zip"); n = k = 0
    with z.open(z.namelist()[0]) as f, gzip.open(D + f"cut_{y}.csv.gz", "wt", encoding="utf8", newline="", compresslevel=2) as g:
        r = csv.reader(io.TextIOWrapper(f, encoding="latin-1", newline="")); h = {c: i for i, c in enumerate(next(r))}; w = csv.writer(g); w.writerow(COL); ix = [h[c] for c in COL]; v, q, s, m = h["DMR_VALUE_NMBR"], h["DMR_VALUE_QUALIFIER_CODE"], h["NMBR_OF_SUBMISSION"], h["NMBR_OF_REPORT"]
        for x in r:
            n += 1
            if x[s] == "1" and x[m] == "1" and x[v] and x[q] in ("", "="): w.writerow([x[i] for i in ix]); k += 1
            if n % 5_000_000 == 0: print(n, k, flush=True)
    print("lines", n, "kept", k)


def sig(s):
    s = s.lstrip("-").split("E")[0].split("e")[0]; t = s.replace(".", "").lstrip("0"); return len(t) if "." in s else len(t.rstrip("0"))


def load(y, part=0, of=8):
    """An eighth of the permits at a time, so memory stays under 2 GB."""
    r = pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, keep_default_na=False, usecols=[c for c in COL if c not in ("LIMIT_VALUE_NMBR", "DMR_FORM_VALUE_ID", "VERSION_NMBR")], chunksize=400_000)
    t = pd.concat([c[c.EXTERNAL_PERMIT_NMBR.map({p: zlib.crc32(p.encode()) % of for p in c.EXTERNAL_PERMIT_NMBR.unique()}) == part] for c in r], ignore_index=True); t.columns = [{"EXTERNAL_PERMIT_NMBR": "permit", "MONITORING_PERIOD_END_DATE": "end", "DMR_VALUE_NMBR": "v", "PARAMETER_CODE": "par", "PARAMETER_DESC": "desc", "EXCEEDENCE_PCT": "exc", "VALUE_RECEIVED_DATE": "got"}.get(c, c) for c in t.columns]
    t["key"] = t[["PERM_FEATURE_NMBR", "par", "MONITORING_LOCATION_CODE", "STATISTICAL_BASE_CODE", "VALUE_TYPE_CODE", "DMR_UNIT_CODE"]].agg("|".join, axis=1); return t[["permit", "key", "par", "end", "v", "exc", "got", "desc"]].drop_duplicates(["permit", "key", "end"])


def pairs(t):
    """Plan's rules. One row per pair of months of one permit."""
    u = t.v.unique(); S = dict(zip(u, map(sig, u))); t = t[t.v.map(S) >= 3]; out = []
    for p, d in t.groupby("permit", sort=False):
        if len(d) < 16: continue
        M = d.pivot(index="key", columns="end", values="v"); A = M.to_numpy(object); have = pd.notna(A); c = A.shape[1]
        if c < 2: continue
        F = np.full(A.shape, np.nan); F[have] = A[have].astype(float); par = np.array([k.split("|")[1] for k in M.index])
        ok = np.array([have[i].sum() >= 2 and Counter(F[i][have[i]]).most_common(1)[0][1] <= max(2, have[i].sum() / 3) for i in range(len(F))]); F, have, par = F[ok], have[ok], par[ok]
        for a in range(c):
            for b in range(a + 1, c):
                w = have[:, a] & have[:, b]; n = w.sum()
                if n < 8 or len(set(par[w])) < 3: continue
                e = F[w, a] == F[w, b]; out.append((p, M.columns[a], M.columns[b], n, e.sum(), int((par[w][e] == "50050").sum()), len(set(par[w][e]))))
    return pd.DataFrame(out, columns="permit a b n same flow pars".split())


def fast(y):
    """The same test in one pass, as numbers instead of text (checked: gives the same pairs as `look` for 2025)."""
    K = ["PERM_FEATURE_NMBR", "PARAMETER_CODE", "MONITORING_LOCATION_CODE", "STATISTICAL_BASE_CODE", "VALUE_TYPE_CODE", "DMR_UNIT_CODE"]; P, L, E, S = {}, {}, {}, {}; out = []
    for c in pd.read_csv(D + f"cut_{y}.csv.gz", dtype=str, keep_default_na=False, usecols=K + ["EXTERNAL_PERMIT_NMBR", "MONITORING_PERIOD_END_DATE", "DMR_VALUE_NMBR"], chunksize=400_000):
        for v in c.DMR_VALUE_NMBR.unique():
            if v not in S: S[v] = sig(v)
        k = ["|".join(x) for x in zip(*[c[x].tolist() for x in K])]; out.append(np.rec.fromarrays([np.array([P.setdefault(x, len(P)) for x in c.EXTERNAL_PERMIT_NMBR], np.int32), np.array([L.setdefault(x, len(L)) for x in k], np.int32), np.array([E.setdefault(x, len(E)) for x in c.MONITORING_PERIOD_END_DATE], np.int16), c.DMR_VALUE_NMBR.astype(float).to_numpy(), c.DMR_VALUE_NMBR.map(S).to_numpy(np.int8)], names="p,k,e,v,s"))
    a = np.concatenate(out); iP, iL, iE = list(P), list(L), list(E); par = np.array([x.split("|")[1] for x in iL]); t = pd.DataFrame(a).drop_duplicates(["p", "k", "e"]); t = t[t.s >= 3].sort_values("p", kind="stable"); R = []; b = np.flatnonzero(np.r_[True, np.diff(t.p.to_numpy()) != 0, True]); A = [t[c].to_numpy() for c in "pkev"]
    for i, j in zip(b[:-1], b[1:]):
        if j - i < 16: continue
        ku, ki = np.unique(A[1][i:j], return_inverse=True); eu, ei = np.unique(A[2][i:j], return_inverse=True); eo = sorted(range(len(eu)), key=lambda q: iE[eu[q]]); rk = np.empty(len(eu), int); rk[eo] = range(len(eu)); F = np.full((len(ku), len(eu)), np.nan); F[ki, rk[ei]] = A[3][i:j]; have = ~np.isnan(F); n = have.sum(1); ok = np.array([n[x] >= 2 and np.unique(F[x][have[x]], return_counts=True)[1].max() <= max(2, n[x] / 3) for x in range(len(F))]); F, have, pp = F[ok], have[ok], par[ku][ok]; nm = [iE[eu[q]] for q in eo]
        if len(F) < 8: continue
        o = np.argsort(pp, kind="stable"); F, have, pp = F[o], have[o], pp[o]; x, z = np.triu_indices(len(nm), 1); w = have[:, x] & have[:, z]; m = w.sum(0); u = m >= 8
        if not u.any(): continue
        x, z, w, m = x[u], z[u], w[:, u], m[u]; st = np.flatnonzero(np.r_[True, pp[1:] != pp[:-1]]); u = np.logical_or.reduceat(w, st, axis=0).sum(0) >= 3
        if not u.any(): continue
        x, z, w, m = x[u], z[u], w[:, u], m[u]; e = (F[:, x] == F[:, z]) & w; sm, fl, ps = e.sum(0), e[pp == "50050"].sum(0), np.logical_or.reduceat(e, st, axis=0).sum(0); R += [(iP[A[0][i]], nm[a], nm[b], int(c), int(d), int(f), int(g)) for a, b, c, d, f, g in zip(x, z, m, sm, fl, ps)]
    q = pd.DataFrame(R, columns="permit a b n same flow pars".split()); q["share"] = q.same / q.n; return q


def look(y):
    q = fast(y); q.to_csv(D + f"pairs_{y}.csv", index=False)
    print("permits", q.permit.nunique(), "pairs", len(q)); print(pd.cut(q.share, [-.01, 0, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .9999, 1]).value_counts().sort_index().to_string())
    c = q[(q.share >= .9) & (q.flow >= 1)]; print("copied by the rule", len(c), "permits", c.permit.nunique()); print(c.permit.str[:2].value_counts().head(15).to_dict()); print(c.sample(min(15, len(c)), random_state=1).to_string())


if __name__ == "__main__": {"cut": cut, "look": look, "slow": lambda y: pd.concat([pairs(load(y, i)) for i in range(8)]).to_csv(D + f"slow_{y}.csv", index=False)}[sys.argv[1]](sys.argv[2])
