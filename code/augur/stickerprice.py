"""Which states' Medicaid still pays sticker prices for cheap drugs (F445).  python -m augur.stickerprice practice | exam"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from augur.ctdrugs import D, nadac
FEE = 15; VISIT = {"2024": 719, "2025": 801}; TRIBAL = "NM SD AZ MN UT WA OK MT ND AK ID NV OR WI WY NE MI CA NC FL".split()


def rows(y):
    f = Path(D + f"both{y}.parquet")
    if f.exists(): return pd.read_parquet(f)
    O = []; known = set(nadac().ndc)
    for d in pd.read_csv(next(Path(D).glob(f"sdud{y}_*.csv")), dtype=str, chunksize=200000):
        d = d[(d["Suppression Used"].str.lower() == "false") & (d.State != "XX")]; d["ndc"] = d.NDC.str.zfill(11); d = d[d.ndc.isin(known)]
        O.append(pd.DataFrame(dict(st=d.State, kind=d["Utilization Type"], ndc=d.ndc, q=d.Year + "Q" + d.Quarter, units=pd.to_numeric(d["Units Reimbursed"]), rx=pd.to_numeric(d["Number of Prescriptions"]), paid=pd.to_numeric(d["Total Amount Reimbursed"]))))
    o = pd.concat(O, ignore_index=True); o.to_parquet(f); return o


def cases(y):
    s = rows(y); s = s[(s.units > 0) & (s.rx > 0) & (s.paid > 0)].copy(); n = nadac(); s["qp"] = (pd.PeriodIndex(s.q, freq="Q") - 1).astype(str)
    c = ["hi", "cls", "otc", "name", "unit"]; a = s.merge(n[["ndc", "q"] + c], on=["ndc", "q"], how="left").merge(n[["ndc", "q"] + c].rename(columns={"q": "qp", **{x: x + "0" for x in c}}), on=["ndc", "qp"], how="left")
    a["top"] = a[["hi", "hi0"]].max(axis=1)
    for x in c[1:]: a[x] = a[x].fillna(a[x + "0"])
    a = a[a.top.notna()].drop(columns=[x + "0" for x in c] + ["hi", "qp"]).copy(); a["lim"] = a.units * a.top + FEE * a.rx; a["ratio"] = a.paid / a.lim; a["extra"] = a.paid - a.lim; a["ppu"] = a.paid / a.units; a["upr"] = a.units / a.rx; a["ppr"] = a.paid / a.rx
    v = [x for k, x in VISIT.items() if int(k) in (int(y), int(y) - 1)]; a["visit"] = (a.kind == "FFSU") & a.st.isin(TRIBAL) & np.logical_or.reduce([(a.ppr / x - 1).abs() <= .15 for x in v])
    b = a[~a.visit]; g = b.groupby(["ndc", "q"]); a = a.join(g.agg(m=("ratio", "size"), odd=("ratio", lambda r: (r > 2).mean())), on=["ndc", "q"])
    k = a[(a.ratio > 3) & (a.extra > 5000)].copy(); P, U = [], []; by = {i: z for i, z in b[b.ndc.isin(k.ndc)].groupby(["ndc", "q"])}
    for r in k.itertuples():
        z = by.get((r.ndc, r.q)); z = z.drop(index=r.Index, errors="ignore") if z is not None else pd.DataFrame(dict(ppu=[], upr=[])); P.append(z.ppu.median() if len(z) >= 3 else np.nan); U.append(z.upr.median() if len(z) >= 3 else np.nan)
    k["elsewhere"], k["uelse"] = P, U; k["why"] = np.select([k.visit, k.name.str.contains("NALOX|NARCAN", na=False), (k.m >= 4) & (k.odd > .5), k.upr < k.uelse / 3], ["visit rate", "naloxone", "odd unit", "units too few"], ""); k["strong"] = (k.why == "") & (k.ppu >= 3 * k.elsewhere); return a, k


def show(y):
    pd.set_option("display.width", 240, "display.max_rows", 200, "display.max_colwidth", 40); a, k = cases(y)
    t = a[~a.visit].groupby("kind").agg(rows=("rx", "size"), states=("st", "nunique"), paid=("paid", "sum"), lim=("lim", "sum")); print(t.round(0).to_string()); print("cases", len(k), k.extra.sum()); print(k.groupby("why").agg(n=("extra", "size"), extra=("extra", "sum")).round(0).to_string())
    s = k[k.strong]; w = k[(k.why == "") & ~k.strong]; print("strong", len(s), s.extra.sum(), "states", s.st.nunique(), "| other left", len(w), w.extra.sum())
    print(s.groupby(["st", "kind"]).agg(n=("extra", "size"), products=("ndc", "nunique"), rx=("rx", "sum"), paid=("paid", "sum"), extra=("extra", "sum")).sort_values("extra", ascending=False).round(0).head(40).to_string()); print(s.groupby(["q", "kind"]).extra.sum().unstack().round(0).to_string()); print(s.groupby(["otc", "cls"]).extra.sum().round(0).to_string())
    print(s.groupby(["ndc", "name"]).agg(states=("st", "nunique"), who=("st", lambda v: " ".join(sorted(set(v)))[:30]), rx=("rx", "sum"), paid=("paid", "sum"), extra=("extra", "sum"), ppu=("ppu", "median"), top=("top", "median"), elsewhere=("elsewhere", "median")).sort_values("extra", ascending=False).head(50).round(3).to_string()); return a, k


FLAT = "AZ WA MN NM SD UT WY MT OK AK".split()
FROZEN = r"^EMTRICIT.*TENOF|^SILDENAFIL.*(?:10 MG/ML|SUSP)|^DIMETHYL FUM.*240|^DEFERASIROX.*360|^FINGOLIMOD.*0\.5|^TADALAFIL 20|^CINACALCET|^ENTECAVIR 0\.5|^ABIRATERONE.*250|^CAPECITABINE 500|^IMATINIB.*400|^MYCOPHENOLIC.*360|^DALFAMPRIDINE.*10"


def shelf(k):
    """goods a pharmacy hands over: no injection, infusion or kit; states with flat tribal visit rates left out"""
    inj = k.name.str.contains(r"VIAL|\bVL\b|INJ|SYRING|\bSYR\b|AMP\b|AMPUL|INFUS|\bBAG\b|CARPUJECT|SODIUM CHLORIDE|LACTATED|DEXTROSE|WATER|\bPEN\b|/ML|ACET 200|KIT", na=False) & ~k.name.str.contains("SUSP|ORAL|SOLN|NEB|DROP|SYRUP|LIQ|ELIX|SPRAY|LOTION", na=False)
    return k[~inj & ~k.st.isin(FLAT)]


def millions(y, off=0):
    """rows that are normal plus a whole number of millions (off: placebo shift)"""
    a = pd.read_parquet(D + f"lean{y}.parquet"); a = a[a.paid > 0].copy(); a["ppr"] = a.paid / a.rx; big = a[a.paid > 9e5]; g = {i: z for i, z in a[a.ndc.isin(big.ndc)].groupby(["ndc", "q"]).ppr}; O = []
    for r in big.itertuples():
        z = g[(r.ndc, r.q)].drop(r.Index)
        if len(z) < 3: continue
        n = z.median() * r.rx; e = r.paid - n; m = round((e - off) / 1e6)
        if e > 9e5 and m >= 1 and abs(e - off - m * 1e6) <= .015 * m * 1e6 and r.paid >= 5 * n: O.append((r.st, r.mc, r.ndc, r.q, r.rx, r.paid, n, e))
    return pd.DataFrame(O, columns="st mc ndc q rx paid normal rest".split())


def summary(y):
    a, k = cases(y); h = shelf(k); f = h[h.strong & (h.kind == "MCOU") & h.name.str.contains(FROZEN, na=False)]; R = lambda v: round(float(v), 2)
    i = h[(h.ppu >= 50 * h.top) & (h.ppu >= 20 * h.elsewhere) & (h.extra > 1e5)]; gas = a[(a.st == "PA") & (a.kind == "MCOU") & a.name.str.contains("SIMETH|GAS", na=False) & a.name.str.contains("DROP|INFANT", na=False)].groupby(["ndc", "name", "q"]).agg(rx=("rx", "sum"), paid=("paid", "sum")).reset_index(); gas["per"] = gas.paid / gas.rx
    prod = f.assign(drug=f.name.str.split().str[0].str.split("-").str[0]).groupby("drug").extra.sum().sort_values(ascending=False); st = f.groupby("st").extra.sum().sort_values(ascending=False)
    J = dict(year=y, generics=dict(rows=len(f), extra=R(f.extra.sum()), paid=R(f.paid.sum()), prescriptions=R(f.rx.sum()), states=int(f.st.nunique()), by_state={x: R(v) for x, v in st.items()}, by_drug={x: R(v) for x, v in prod.items()}), impossible_rows=dict(n=len(i), extra=R(i.extra.sum())))
    print(json.dumps(J, indent=0)); print(i[["st", "kind", "name", "q", "rx", "paid", "ppu", "top", "elsewhere"]].sort_values("paid", ascending=False).head(40).to_string()); print(gas.round(2).to_string())
    m = millions(y); print("round millions", len(m), "placebo", [len(millions(y, o)) for o in (2.5e5, 5e5, 7.5e5)]); print(m.round(2).to_string()); h.to_parquet(D + f"shelf_{y}.parquet"); return J


if __name__ == "__main__":
    if sys.argv[1] == "summary": json.dump(summary(int(sys.argv[2])), open(f"research/stickerprice/summary_{sys.argv[2]}.json", "w"), indent=1); sys.exit()
    a, k = show(dict(practice=2025, exam=2026)[sys.argv[1]]); k.to_parquet(D + f"cases_{sys.argv[1]}.parquet")
