"""F704: which California public loans can be refinanced, and what it would save after fees. Plan: research/refiwave/PLAN.md   python -m augur.refiwave practice|exam|now"""
import json, sys
import numpy as np, pandas as pd
KIND = {"General Obligation Bond": "go", "Limited Tax Obligation Bond (Special Tax Bonds)": "tax", "Certificate of Participation/Leases": "lease", "Capital Lease": "lease", "Public Lease Revenue Bond": "lease", "Public Enterprise Revenue Bond": "utility", "Special Assessment Bond": "tax", "Tax Allocation Bond": "tab"}
F = "AUGUR_DATA/"; KS = ["tax", "lease", "utility", "tab"]
ann = lambda r, n: np.where(np.abs(r) < 1e-9, n, (1 - (1 + r) ** -n) / np.where(np.abs(r) < 1e-9, 1, r))


def loans():
    d = pd.read_csv(F + "caaudit/cdiac_issues.csv", low_memory=False); d = d[(d["Sold Status"] == "Sold") & d["Debt Type"].isin(KIND) & ~d["Interest Type"].fillna("").str.contains("Variable")].copy()
    n = lambda c: pd.to_numeric(d[c].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce").fillna(0)
    t = lambda c: pd.to_datetime(d[c], errors="coerce")
    o = pd.DataFrame({"id": d["CDIAC Number"], "issuer": d["Issuer"], "name": d["Issue Name"], "kind": d["Debt Type"].map(KIND), "group": d["Issuer Group"], "county": d["Issuer County"], "sale": t("Sale Date"), "call": t("First Optional Call Date"), "end": t("Final Maturity Date"), "p": n("Principal Amount"), "prem": n("Net Original Issue Discount/Premium"), "cost": n("Total Issuance Costs"), "tax": (n("Taxable Amount") / n("Principal Amount").clip(lower=1)).clip(0, 1), "priv": d["Private Placement"].eq("Yes").astype(float), "cab": d["Contains Capital Appreciation"].astype(str).str.lower().str.startswith("y")})
    o["tic"] = n("TIC Interest Rate").where(n("TIC Interest Rate") > 0, n("NIC Interest Rate")) / 100; o["N"] = (o.end - o.sale).dt.days / 365.25; r = pd.read_csv(F + "caadtr/DGS10.csv", parse_dates=["observation_date"]).dropna(); r.columns = ["sale", "mkt"]
    return pd.merge_asof(o[o.sale.notna()].sort_values("sale"), r, on="sale"), r


def coupon(o):
    """average coupon from price and true interest cost, level payments"""
    a = (o.p + o.prem) / ann(o.tic.values, o.N.values); lo, hi = np.zeros(len(o)), np.full(len(o), .25)
    for _ in range(60): m = (lo + hi) / 2; up = o.p / ann(m, o.N.values) < a; lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    return (lo + hi) / 2


def shape(p, prem, tic, N, k, left):
    """coupon and yearly growth of payments that fit price, true interest cost and what is still owed after k years"""
    T = np.arange(1, max(2, int(round(N))) + 1); k = min(max(1, int(round(k))), len(T) - 1)
    def cp(g):
        w = (1 + g) ** T; lo, hi = 0., .25; pv = (w / (1 + tic) ** T).sum()
        for _ in range(45): c = (lo + hi) / 2; lo, hi = (c, hi) if p * pv / (w / (1 + c) ** T).sum() < p + prem else (lo, c)
        return c, w
    def bal(g): c, w = cp(g); D = p / (w / (1 + c) ** T).sum(); return (D * w[k:] / (1 + c) ** (T[k:] - k)).sum() / p
    lo, hi = -.15, .25
    for _ in range(30): g = (lo + hi) / 2; lo, hi = (g, hi) if bal(g) < left / p else (lo, g)
    return cp(g)[0], g


def saving(left, c, g, new, fee, n):
    T = np.arange(1, max(1, int(round(n))) + 1); w = (1 + g) ** T; D = left / (w / (1 + c) ** T).sum(); return (D * w / (1 + new) ** T).sum() - left - fee


def reports():
    j = json.load(open(F + "caadtr/adtrs_full.json", encoding="utf-8")); j = pd.DataFrame(j if isinstance(j, list) else next(v for v in j.values() if isinstance(v, list)))
    c = ["ADTRReportingYearEnd", "PrincipalOutstandingBeginPeriod", "AdtrPrincipalPayment", "PrincipalRefundedOrRefinanced", "PrincipalOutstandingEndPeriod"]
    for x in c: j[x] = pd.to_numeric(j[x], errors="coerce")
    j = j[["CDIACNumber"] + c]; j.columns = ["id", "ry", "beg", "paid", "refi", "left"]; return j.drop_duplicates(["id", "ry"], keep="last")


def feats(k, lnp, n, tax, priv): return np.column_stack([np.ones(len(lnp)), lnp, lnp ** 2, n, n ** 2, tax, priv] + [(k == x).astype(float) for x in KS])


def book(cut, until, ry):
    """loans that can be paid off by `until`, with the estimated saving at the rates before `cut`; amount owed from report year ry"""
    o, r = loans(); cut, until = pd.Timestamp(cut), pd.Timestamp(until); mk = r[r.sale <= cut].mkt.iloc[-1]
    s = o[(o.sale > cut - pd.Timedelta(days=365)) & (o.sale <= cut) & o.tic.between(.005, .12) & (o.N > 1) & (o.p >= 1e6) & ~o.cab]
    x = np.column_stack([feats(s.kind.values, np.log(s.p / 1e7).values, s.N.values, s.tax.values, s.priv.values), s.mkt.values]); by = np.linalg.lstsq(x, s.tic.values, rcond=None)[0]; sd = (s.tic - x @ by).std()
    f = s[s.cost > 0]; bf = np.linalg.lstsq(feats(f.kind.values, np.log(f.p / 1e7).values, f.N.values, f.tax.values, f.priv.values), np.log(f.cost.values), rcond=None)[0]
    L = o[(o.sale >= "2016-07-01") & (o.sale < cut - pd.Timedelta(days=365)) & o.tic.between(.003, .15) & (o.N > 1) & ~o.cab & (o.call <= until) & (o.call < o.end - pd.Timedelta(days=90))].merge(reports().query("ry==@ry")[["id", "left"]], on="id"); L = L[L.left >= 2e6].copy(); L["n"] = (L.end - cut).dt.days / 365.25; L = L[L.n >= 3]
    L["cpn"] = coupon(L); q = feats(L.kind.values, np.log(L.left / 1e7).values, L.n.values, L.tax.values, L.priv.values); L["new"] = np.column_stack([q, np.full(len(L), mk)]) @ by; L["fee"] = np.exp(q @ bf)
    L["save"] = L.left / ann(L.cpn.values, L.n.values) * ann(L.new.values, L.n.values) - L.left - L.fee; L["pct"] = L.save / L.left; print(f"{cut.date()}: {len(s)} sales for the new rate (usual miss {100*sd:.2f} points), {len(L)} loans, ${L.left.sum()/1e9:.1f} billion owed; coupon middle {100*L.cpn.median():.2f}%, new rate {100*L.new.median():.2f}%; 3% or more: {(L.pct>=.03).sum()} loans, ${L.left[L.pct>=.03].sum()/1e9:.2f} billion, saving ${L.save[L.pct>=.03].sum()/1e6:.0f} million"); return L


def auc(s, y): r = pd.Series(s).rank().values; n = y.sum(); return (r[y].sum() - n * (n + 1) / 2) / (n * (~y).sum())


def test(y):
    L = book(f"{y}-06-30", f"{y+1}-06-30", y).merge(reports().query("ry==@y+1")[["id", "refi", "paid"]], on="id", suffixes=("", "2")); L["hit"] = L.refi >= .5 * L.left; g = L.pct >= .03; a, b = L.hit[g].mean(), L.hit[~g].mean()
    print(f"with next report: {len(L)}; refinanced {L.hit.sum()}; saving 3% or more {g.sum()} loans, refinanced {a:.1%}; others {(~g).sum()}, {b:.1%}; ratio {a/b if b else float('inf'):.1f}; sorting {auc(L.pct.values, L.hit.values):.2f}")
    for lo, hi in ((-9, -.05), (-.05, 0), (0, .03), (.03, .06), (.06, .1), (.1, 9)): k = L[(L.pct >= lo) & (L.pct < hi)]; print(f"  {lo:+.2f} to {hi:+.2f}: {len(k)} loans, refinanced {k.hit.mean():.0%}")
    print("  by kind", L.groupby("kind").hit.agg(["size", "mean"]).round(2).T.to_dict()); print("  already callable a year or more", L.groupby(L.call < f"{y-1}-07-01").hit.agg(["size", "mean"]).round(2).T.to_dict()); print("  bank loan", L.groupby("priv").hit.agg(["size", "mean"]).round(2).T.to_dict()); return L


if __name__ == "__main__":
    if sys.argv[1] == "practice": test(2022); test(2023)
    elif sys.argv[1] == "exam": test(2024)
    else:
        o, r = loans(); w = (o.call - o.sale).dt.days / 365.25; c = o[(o.call >= "2027-01-01") & (o.call < "2028-01-01") & w.between(8.5, 10.6) & (o.priv == 0)]; q = c.merge(reports().query("ry==2025")[["id", "left"]], on="id", how="left"); print(f"first payoff date in 2027, standard class: {len(c)} loans, {q.left.gt(0).sum()} with a report for June 2025, ${q.left.sum()/1e9:.1f} billion owed"); print(q.groupby("kind").left.agg(["size", "sum"]).round(0).T.to_dict())
        L = book("2026-12-31", "2027-12-31", 2025); w = (L.call - L.sale).dt.days / 365.25; L = L[(L.call >= "2027-01-01") & w.between(8.5, 10.6) & (L.priv == 0)]; L = L.sort_values("group").drop_duplicates(["sale", "p", "end", "prem"]); k = (pd.Timestamp("2025-06-30") - L.sale).dt.days / 365.25; sh = [shape(*a) for a in zip(L.p, L.prem, L.tic, L.N, k, L.left)]; L["cpn"], L["g"] = zip(*sh); L["save"] = [saving(*a) for a in zip(L.left, L.cpn, L.g, L.new, L.fee, L.n)]; L["pct"] = L.save / L.left; g = L.pct >= .03; L.to_pickle(F + "caadtr/refi2027.pkl"); print(f"2027 class, usable: {len(L)} loans, ${L.left.sum()/1e9:.1f} billion; 3% or more: {g.sum()} loans of {L[g].issuer.nunique()} borrowers, ${L.left[g].sum()/1e9:.1f} billion, saving ${L.save[g].sum()/1e6:.0f} million; coupon middle {L.cpn.median():.3%}, new {L.new.median():.3%}")
        L["size"] = pd.cut(L.left / 1e6, [0, 10, 25, 50, 100, 1e5]); print(L.groupby("size").apply(lambda k: pd.Series({"loans": len(k), "3%+": (k.pct >= .03).sum(), "saving $m": k.save[k.pct >= .03].sum() / 1e6, "middle %": 100 * k.pct.median()})).round(1)); print(L.groupby("group").apply(lambda k: pd.Series({"loans": len(k), "3%+": (k.pct >= .03).sum(), "saving $m": k.save[k.pct >= .03].sum() / 1e6})).round(0).sort_values("saving $m").tail(8))
        # the rate for a new loan at which the saving reaches 3%, and the sealed list
        def even(r):
            lo, hi = 0., .15
            for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if saving(r.left, r.cpn, r.g, m, r.fee, r.n) >= .03 * r.left else (lo, m)
            return lo
        L["worth"] = [even(r) for r in L.itertuples()]; L.to_pickle(F + "caadtr/refi2027.pkl"); import hashlib, os; os.makedirs("public_repo/live/refi2027", exist_ok=True)
        T = L.sort_values(["call", "issuer"])[["id", "issuer", "name", "call", "end", "left", "cpn", "new", "worth", "pct"]].copy(); T["call"] = T.call.dt.date; T["end"] = T.end.dt.date; T["left"] = T.left.round(0).astype(int)
        for c in ("cpn", "new", "worth"): T[c] = (100 * T[c]).round(2)
        T["flag"] = np.where(T.pct >= .03, "yes", "no"); T = T.drop(columns="pct"); T.columns = ["state_number", "borrower", "loan", "first_payoff_date", "last_payment", "owed_june_2025", "estimated_coupon_pct", "estimated_new_rate_pct", "worth_it_below_rate_pct", "flag_dec_31_2026"]; T.to_csv("public_repo/live/refi2027/loans.csv", index=False, lineterminator="\n"); print("sealed", hashlib.sha256(open("public_repo/live/refi2027/loans.csv", "rb").read()).hexdigest(), len(T), (T.flag_dec_31_2026 == "yes").sum())
