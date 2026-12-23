"""Does the hour of death follow the sun or the clock? Rules: research/deathsun/PLAN.md
python -m augur.deathsun table 2020 ... | look explore|closed"""
import io, json, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D, OUT = DATA / "births_mx", Path("research/deathsun")
CH = {"2020-04-05": 1, "2020-10-25": -1, "2021-04-04": 1, "2021-10-31": -1, "2022-04-03": 1, "2022-10-30": -1}
FAKE = {"2023-04-02": 1, "2023-10-29": -1, "2024-04-07": 1, "2024-10-27": -1, "2025-04-06": 1, "2025-10-26": -1}
G = {"natural": lambda T: T.nat, "circulatory": lambda T: T.nat & (T.c1 == "I"), "heart attack": lambda T: T.nat & T.c3.isin(["I21", "I22"]), "natural, at home": lambda T: T.nat & (T.site == 11), "natural, in hospital": lambda T: T.nat & T.site.between(1, 9), "killings": lambda T: T.kill, "accidents": lambda T: T.acc}


def table(y):
    """deaths by day, quarter hour and group"""
    z = zipfile.ZipFile(D / f"DEFUN_{y}.zip"); f = max(z.infolist(), key=lambda i: i.file_size)
    if f.filename.lower().endswith(".zip"): z = zipfile.ZipFile(io.BytesIO(z.read(f))); f = max(z.infolist(), key=lambda i: i.file_size)      # 2021 is a zip in a zip
    L = []; hd = pd.read_csv(z.open(f), nrows=0, encoding="latin-1").columns; U = [c for c in hd if c.lower() in ("ent_ocurr", "mun_ocurr", "causa_def", "dia_ocurr", "mes_ocurr", "anio_ocur", "anio_ocurr", "horas", "minutos", "sitio_ocur")]
    for T in pd.read_csv(z.open(f), usecols=U, dtype=str, encoding="latin-1", chunksize=300000):
        T.columns = T.columns.str.lower().str.replace("anio_ocurr", "anio_ocur"); n = lambda c: pd.to_numeric(T[c].str.strip(), errors="coerce"); d = pd.to_datetime(dict(year=n("anio_ocur"), month=n("mes_ocurr"), day=n("dia_ocurr")), errors="coerce"); c = T.causa_def.str.strip(); h, m = n("horas"), n("minutos"); st = n("ent_ocurr"); Q = pd.DataFrame(dict(day=d, q=h * 4 + m // 15, st=st, c1=c.str[0], c3=c.str[:3], site=n("sitio_ocur")))[d.notna() & (d.dt.year >= 2020) & h.between(0, 23) & m.between(0, 59) & ~st.isin([2, 5, 8, 19, 28])]
        x3 = pd.to_numeric(Q.c3.str[1:], errors="coerce"); Q["nat"] = ~Q.c1.isin(list("VWXY")) & ~Q.c3.isin(["U07", "U10"]) & (Q.c1 != "P"); Q["kill"] = ((Q.c1 == "X") & x3.between(85, 99)) | ((Q.c1 == "Y") & x3.between(0, 9)); Q["acc"] = Q.c1.eq("V") | Q.c1.eq("W") | ((Q.c1 == "X") & x3.between(0, 59)); Q["moved"] = ~Q.st.isin([23, 26])
        for g, q in G.items(): L.append(Q[q(Q)].groupby(["day", "q", "moved"]).size().rename("n").reset_index().assign(g=g))
    T = pd.concat(L).groupby(["g", "day", "q", "moved"], as_index=False).n.sum(); T.to_parquet(D / f"dh{y}.parquet"); print(y, T.groupby("g").n.sum().to_dict(), flush=True)


def series(g, moved=True):
    T = pd.concat([pd.read_parquet(p) for p in sorted(D.glob("dh20*.parquet"))]); T = T[(T.g == g) & (T.moved == moved)]; ix = pd.date_range("2020-01-01", "2025-12-31"); M = np.zeros((len(ix), 96)); d = (T.day - ix[0]).dt.days.values; k = (d >= 0) & (d < len(ix)); np.add.at(M, (d[k], T.q.values[k].astype(int)), T.n.values[k]); return ix, M


def parts(ix, M, ch, w=21, k=1):
    """2 x mean harmonic: sun part S, clock part C"""
    z = M @ np.exp(-2j * np.pi * k * (np.arange(96) + .5) / 96); n = M.sum(1); A = Dn = 0; b = N = 0
    for c, s in ch:
        i = ix.get_loc(pd.Timestamp(c)); a, e = slice(i, i + w), np.exp(-2j * np.pi * k * s / 24); p = slice(i - w, i); W = 1 / (1 / n[a].sum() + 1 / n[p].sum()); A += W * abs(e - 1) ** 2; Dn += W * np.conj(e - 1) * (z[a].sum() / n[a].sum() - z[p].sum() / n[p].sum()); b += z[p].sum(); N += n[p].sum()
    S = 2 * Dn / A; return S, 2 * b / N - S, N * 2


hr = lambda z: float(-np.angle(z) / 2 / np.pi * 24 % 24)


def look(w):
    ch = [x for x in CH.items() if (x[0] < "2021-06") == (w == "explore")]; R = np.random.default_rng(4); O = {}
    for g in G:
        for nm, mv, cc in (("", True, ch), (" | same states 2023 to 2025", True, list(FAKE.items()))):
            ix, M = series(g, mv); S, C, N = parts(ix, M, cc); K = [parts(ix, R.poisson(M).astype(float), cc) for _ in range(150)]; s = np.array([x[0] for x in K]); r = np.array([(x[0] / (x[0] + x[1])).real for x in K]); t = np.sort((np.array([hr(x) for x in s]) - hr(S) + 12) % 24 - 12)
            if not nm: real = [pd.Timestamp(c) for c in CH]; ok = [d for d in ix[30:-60] if d.dayofweek == 6 and all(abs((d - q).days) > 42 for q in real)]; P = np.array([abs(parts(ix, M, [(d, q) for d, (_, q) in zip(R.choice(ok, len(cc), replace=False), cc)])[0]) for _ in range(1000)]); p = float(np.mean(P >= abs(S)))
            else: p = np.nan
            O[g + nm] = dict(sun=abs(S), noise=float(np.sqrt((abs(s - S) ** 2).mean() / 2)), hour=hr(S), lo=float(t[3]), hi=float(t[-4]), clock=abs(C), chour=hr(C), total=abs(S + C), thour=hr(S + C), R=float((S / (S + C)).real), rlo=float(np.quantile(r, .025)), rhi=float(np.quantile(r, .975)), p=p, n=int(N)); o = O[g + nm]
            print(f"{g + nm:52s} all {100 * o['total']:4.1f}% at {o['thour']:4.1f} h | sun {100 * o['sun']:4.1f}% (noise {100 * o['noise']:.1f}) at {o['hour']:4.1f} h ({o['lo']:+.1f} to {o['hi']:+.1f}) | R {o['R']:5.2f} ({o['rlo']:.2f} to {o['rhi']:.2f}) | placebo p {p:.3f} | n {o['n']}", flush=True)
    (OUT / f"look_{w}.json").write_text(json.dumps(O, indent=0), encoding="utf8")


BR = DATA / "births_br"; BRCH = {"2015-02-22": -1, "2015-10-18": 1, "2016-02-21": -1, "2016-10-16": 1, "2017-02-19": -1, "2017-10-15": 1, "2018-02-18": -1, "2018-11-04": 1, "2019-02-17": -1}; BRFAKE = {"2022-02-20": -1, "2022-10-16": 1, "2023-02-19": -1, "2023-10-15": 1, "2024-02-18": -1, "2024-10-20": 1}


def tablebr(y):
    """Brazil: the same table from the health ministry's death file"""
    from augur.birthsun import DST
    z = zipfile.ZipFile(BR / f"sim/SIM_{y}.zip"); f = max(z.infolist(), key=lambda i: i.file_size); hd = z.open(f).readline().decode("latin-1"); sep = ";" if hd.count(";") > hd.count(",") else ","; N = [c.strip().strip('"').replace("\ufeff", "").replace("ï»¿", "").strip('"').upper() for c in hd.split(sep)]; K = ["TIPOBITO", "DTOBITO", "HORAOBITO", "CODMUNOCOR", "CAUSABAS", "LOCOCOR"]; L = []; no = tot = 0
    for T in pd.read_csv(z.open(f), sep=sep, encoding="latin-1", dtype=str, header=None, skiprows=1, usecols=[N.index(k) for k in K], chunksize=400000):
        T.columns = [N[i] for i in T.columns]; T = T[T.TIPOBITO.str.strip() != "1"]; d = pd.to_datetime(T.DTOBITO.str.zfill(8), format="%d%m%Y", errors="coerce"); t = pd.to_numeric(T.HORAOBITO.str.strip(), errors="coerce"); h, m = t // 100, t % 100; c = T.CAUSABAS.fillna("").str.strip(); w = pd.to_numeric(T.LOCOCOR, errors="coerce"); ok = d.notna() & h.between(0, 23) & m.between(0, 59); no += int((~ok).sum()); tot += len(T)
        Q = pd.DataFrame(dict(day=d, q=h * 4 + m // 15, st=pd.to_numeric(T.CODMUNOCOR.str[:2], errors="coerce"), c1=c.str[0], c3=c.str[:3], site=w.map({1: 1, 2: 1, 3: 11})))[ok]
        x3 = pd.to_numeric(Q.c3.str[1:], errors="coerce"); Q["nat"] = ~Q.c1.isin(list("VWXY")) & ~Q.c3.isin(["U07", "U10", "B34"]) & (Q.c1 != "P"); Q["kill"] = ((Q.c1 == "X") & x3.between(85, 99)) | ((Q.c1 == "Y") & x3.between(0, 9)); Q["acc"] = Q.c1.eq("V") | Q.c1.eq("W") | ((Q.c1 == "X") & x3.between(0, 59)); Q["moved"] = Q.st.isin(DST)
        for g, q in G.items(): L.append(Q[q(Q)].groupby(["day", "q", "moved"]).size().rename("n").reset_index().assign(g=g))
    T = pd.concat(L).groupby(["g", "day", "q", "moved"], as_index=False).n.sum(); T.to_parquet(BR / f"dh{y}.parquet"); print(y, "deaths", tot, "without an hour", round(no / tot, 3), T.groupby("g").n.sum().to_dict(), flush=True)


def seriesbr(g, moved=True):
    T = pd.concat([pd.read_parquet(p) for p in sorted(BR.glob("dh20*.parquet"))]); T = T[(T.g == g) & (T.moved == moved)]; ix = pd.date_range("2015-01-01", "2024-12-31"); M = np.zeros((len(ix), 96)); d = (T.day - ix[0]).dt.days.values; k = (d >= 0) & (d < len(ix)); np.add.at(M, (d[k], T.q.values[k].astype(int)), T.n.values[k]); return ix, M


def brazil():
    R = np.random.default_rng(4); O = {}; real = [pd.Timestamp(c) for c in [*BRCH, "2014-10-19"]]
    for g in G:
        for nm, mv, cc in (("", True, BRCH), (" | states that did not", False, BRCH), (" | same states, 2022 to 2024", True, BRFAKE)):
            ix, M = seriesbr(g, mv); cc = list(cc.items()); S, C, N = parts(ix, M, cc); K = [parts(ix, R.poisson(M).astype(float), cc) for _ in range(100)]; s = np.array([x[0] for x in K]); r = np.array([(x[0] / (x[0] + x[1])).real for x in K]); t = np.sort((np.array([hr(x) for x in s]) - hr(S) + 12) % 24 - 12); has = M.sum(1) > 0; ok = [d for i, d in enumerate(ix) if 30 <= i < len(ix) - 30 and d.dayofweek == 6 and has[i - 25:i + 25].all() and all(abs((d - q).days) > 42 for q in real)]
            P = np.array([abs(parts(ix, M, [(d, q) for d, (_, q) in zip(R.choice(ok, len(cc), replace=False), cc)])[0]) for _ in range(500)]); p = float(np.mean(P >= abs(S))); O[g + nm] = dict(sun=abs(S), noise=float(np.sqrt((abs(s - S) ** 2).mean() / 2)), hour=hr(S), clock=abs(C), chour=hr(C), total=abs(S + C), thour=hr(S + C), R=float((S / (S + C)).real), rlo=float(np.quantile(r, .025)), rhi=float(np.quantile(r, .975)), p=p, n=int(N)); o = O[g + nm]
            print(f"{g + nm:50s} all {100 * o['total']:4.1f}% at {o['thour']:4.1f} h | sun {100 * o['sun']:4.1f}% (noise {100 * o['noise']:.1f}) at {o['hour']:4.1f} h ({t[2]:+.1f} to {t[-3]:+.1f}) | R {o['R']:5.2f} ({o['rlo']:.2f} to {o['rhi']:.2f}) | placebo p {p:.3f} | n {o['n']}", flush=True)
    (OUT / "look_brazil.json").write_text(json.dumps(O, indent=0), encoding="utf8")


if __name__ == "__main__": [dict(table=table, tablebr=tablebr)[sys.argv[1]](int(y)) for y in sys.argv[2:]] if sys.argv[1].startswith("table") else brazil() if sys.argv[1] == "brazil" else look(sys.argv[2])
