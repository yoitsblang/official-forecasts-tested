"""F413: lenders of quick business cash in Connecticut: who is on the list, and what happens to the firms that borrow.
Rules: research/ctlenders/PLAN.md. python -m augur.ctlenders closings"""
import glob, re, sys
import numpy as np, pandas as pd

D = "AUGUR_DATA/ctlenders/"


def norm(s):
    s = str(s).upper().replace("&", " AND ")
    s = re.split(r"\bD/?B/?A\b|\bA/K/A\b|\bT/A\b", s)[0]
    s = re.sub(r"[.,'’\"()/-]", " ", s)
    s = re.sub(r"\b(LLC|L L C|INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LP|L P|LIMITED|THE|PLLC|LLP)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def liens():
    u = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(D + "ucc_*.csv")]).drop_duplicates()
    o = u[(u.cd_flng_type == "ORIG FIN STMT") & u.debtor_nm_bus.notna()].copy()
    o["d"] = pd.to_datetime(o.dt_accept)
    o["n"] = o.sec_party_nm_bus.fillna("").map(norm)
    o["b"] = o.debtor_nm_bus.map(norm)
    return o[["id_lien_flng_nbr", "d", "n", "b"]].rename(columns={"id_lien_flng_nbr": "lien"})


def register():
    r = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(D + "reg_*.csv")]).drop_duplicates("id")
    r["b"] = r.name.map(norm); r["born"] = pd.to_datetime(r.date_registration.str[:10], errors="coerce")
    one = r[~r.b.duplicated(keep=False) & r.born.notna()]
    c = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(D + "clo_*.csv")]).drop_duplicates()
    c["when"] = pd.to_datetime(c.filing_date.str[:10], errors="coerce")
    kind = {"Certificate of Dissolution/Revocation": "state", "Certificate of Dissolution": "own", "Certificate of Withdrawal": "own",
            "Statement of Withdrawal Registration": "own", "Certificate of Cancellation": "own", "Cancellation of Registration": "own"}
    c["k"] = c.filing_type.map(kind)
    return one, c[c.k.notna()], len(r)


def closings():
    import pickle
    va, ct = pickle.load(open(D + "lists.pkl", "rb"))
    quick = {norm(a) for a, _ in va} | {norm(r[0]) for r in ct if str(r[5]).startswith("CFPR")}
    side = {q for q in quick if re.search(r"EQUIPMENT|LEAS|MERCHANT SERVICES|BANK", q)}
    o = liens(); one, c, nreg = register()
    print("liens rows", len(o), "register", nreg, "one-name firms", len(one))
    o["quick"] = o.n.isin(quick - side)
    o["bank"] = o.n.str.contains(r"\bBANK\b|CREDIT UNION|SAVINGS|SMALL BUSINESS ADMINISTRATION") & ~o.n.isin(quick)
    print("quick lenders seen", o[o.quick].n.nunique(), "liens", o[o.quick].lien.nunique(), "bank liens", o[o.bank].lien.nunique())
    print(o[o.quick].groupby("n").b.nunique().sort_values(ascending=False).head(12).to_dict())
    a = o[o.quick].sort_values("d").groupby("b").agg(d=("d", "first")).reset_index(); a["g"] = 1
    b = o[o.bank & ~o.b.isin(a.b)].sort_values("d").groupby("b").agg(d=("d", "first")).reset_index(); b["g"] = 0
    f = pd.concat([a, b]).merge(one[["b", "id", "born", "business_type"]], on="b")
    print("matched to the register: quick", (f.g == 1).sum(), "of", len(a), "bank", (f.g == 0).sum(), "of", len(b))
    f = f[(f.d >= "2023-01-01") & (f.d < "2025-12-28")]
    m = f[["id", "d"]].merge(c[["account", "when", "k"]], left_on="id", right_on="account")
    m = m[m.when >= m.d]; first = m.sort_values("when").groupby("id").agg(when=("when", "first"), k=("k", "first"))
    before = f[["id", "d"]].merge(c[["account", "when"]], left_on="id", right_on="account"); before = set(before[before.when < before.d].id)
    f = f[~f.id.isin(before)].merge(first, left_on="id", right_index=True, how="left")
    f["age"] = (f.d - f.born).dt.days / 365.25; f = f[f.age >= 0]
    f["c12"] = (f.when - f.d).dt.days.le(365); f["own"] = f.c12 & (f.k == "own"); f["st"] = f.c12 & (f.k == "state")
    q = o[o.quick][["b", "d", "n"]].merge(f[f.g == 1][["b", "d"]].rename(columns={"d": "d0"}), on="b")
    q = q[(q.d - q.d0).dt.days.between(0, 365)]; f["lenders"] = f.b.map(q.groupby("b").n.nunique()).fillna(0)
    f["cell"] = f.d.dt.year.astype(str) + (f.d.dt.month > 6).map({True: "b", False: "a"}) + pd.cut(f.age, [-1, 3, 10, 999], labels=["u3", "3-9", "10+"]).astype(str) + np.where(f.business_type.str.contains("LLC"), "L", "C")
    f.to_pickle(D + "firms.pkl"); report(f)


def rate(f, col):
    t = f.groupby(["cell", "g"])[col].agg(["mean", "size"]).unstack()
    w = t[("size", 1)].fillna(0); ok = t[("size", 0)].fillna(0) > 0
    w = w[ok & (w > 0)]; return (t[("mean", 1)][w.index] * w).sum() / w.sum(), (t[("mean", 0)][w.index] * w).sum() / w.sum()


def report(f, n=2000):
    rng = np.random.default_rng(413)
    print("firms: quick", (f.g == 1).sum(), "bank", (f.g == 0).sum(), "raw closed in 12 months", f.groupby("g").c12.mean().round(4).to_dict())
    for col in ("c12", "own", "st"):
        a, b = rate(f, col); bs = []
        for _ in range(n if col == "c12" else 300):
            s = f.iloc[rng.integers(0, len(f), len(f))]; x, y = rate(s, col); bs.append(x / y if y else np.nan)
        print(col, f"quick {a:.4f} bank {b:.4f} ratio {a / b:.2f}", np.nanpercentile(bs, [2.5, 97.5]).round(2))
    q = f[f.g == 1]; print("by number of lenders", q.groupby(q.lenders.clip(upper=3)).c12.agg(["mean", "sum", "size"]).round(4).to_dict("index"))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
