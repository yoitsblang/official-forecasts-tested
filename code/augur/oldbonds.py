"""F698: money California's public bodies borrowed five or more years ago and haven't spent yet, from their own yearly debt reports.
Plan: research/oldbonds/PLAN.md. Data: full downloads of debtwatch.treasurer.ca.gov.   python -m augur.oldbonds count"""
import json, re, sys
import pandas as pd
D = "AUGUR_DATA/caadtr/"; RESERVE = r"reserve|dsrf|\bdsr\b|debt service|capitali[sz]ed interest|\bcapi\b|escrow|refund|redemption|interest account|interest fund"


def load():
    a = pd.DataFrame(json.load(open(D + "adtrs_full.json", encoding="utf8"))); f = pd.DataFrame(json.load(open(D + "adtr-expend_full.json", encoding="utf8")))
    i = pd.read_csv("AUGUR_DATA/caaudit/cdiac_issues.csv", low_memory=False).rename(columns={"CDIAC Number": "CDIACNumber"})
    return a, f, i


def funds(f):
    """One line per loan, year and fund: the spending lines repeat the fund's balance."""
    k = ["CDIACNumber", "ADTRReportingYearEnd", "FundName"]
    g = f.groupby(k, dropna=False).agg(start=("FundInitialProceeds", "max"), spent=("FundExpenditureDuringPeriodAmount", "sum"), prior=("FundTotalSpentAllPriorPeriods", "max"), left=("FundProceedsUnspentPeriodEnd", "max"), lefts=("FundProceedsUnspentPeriodEnd", "nunique")).reset_index()
    g["hold"] = g.FundName.fillna("").str.contains(RESERVE, case=False); return g


def table(year=2025, old=5):
    a, f, i = load(); g = funds(f); a = a.drop_duplicates(["CDIACNumber", "ADTRReportingYearEnd"])
    a["close"] = pd.to_datetime(a.ClosingOrSettlementDate, errors="coerce"); a = a.merge(i[["CDIACNumber", "Sold Status", "Issuer Group", "Issuer Type", "Debt Type", "Primary Purpose"]], on="CDIACNumber", how="left")
    k = ["CDIACNumber", "ADTRReportingYearEnd"]; r = g[~g.hold]; p = g.groupby(k).size().rename("funds").to_frame()
    p["project"] = r.groupby(k).left.sum(); p["pstart"] = r.groupby(k).start.sum(); p["held"] = g[g.hold].groupby(k).left.sum(); p = p.fillna(0)
    p["names"] = r[r.left > 0].groupby(k).FundName.agg(lambda n: "; ".join(map(str, n))[:200]); p = p.reset_index()
    a = a.merge(p, on=["CDIACNumber", "ADTRReportingYearEnd"], how="left"); a["age"] = (pd.to_datetime(a.ADTRReportingYearEnd.astype(str) + "-06-30") - a.close).dt.days / 365.25
    a["conduit"] = a["Debt Type"].fillna("").str.contains("Conduit|Private Obligor", case=False); return a, g


def count(year=2025):
    a, g = table(); y = a[(a.ADTRReportingYearEnd == year) & ~a.conduit]; M = lambda x: f"${x / 1e9:.2f} billion"
    print("reports by year", a.ADTRReportingYearEnd.value_counts().sort_index().to_dict()); print("fund balances against the report's total:", ((y.project + y.held) - y.TotalProceedsUnspentEndPeriod).abs().gt(1000).mean().round(4), "off; no funds", y.project.isna().mean().round(4))
    print(year, "non-conduit reports", len(y), "unspent", M(y.TotalProceedsUnspentEndPeriod.sum()), "project", M(y.project.sum()), "held", M(y.held.sum()), "| all with conduit", M(a[a.ADTRReportingYearEnd == year].TotalProceedsUnspentEndPeriod.sum()))
    o = y[(y.age >= 5) & (y.project > 0)].copy(); print("five years or older: loans reported", int((y.age >= 5).sum()), "with project money left over $100,000:", int((o.project > 1e5).sum()), M(o.project.sum())); print("by age", y.assign(b=y.age.astype(int)).groupby("b").agg(n=("age", "size"), left=("project", "sum"), start=("pstart", "sum")).round(0).to_string())
    print(o.groupby("Issuer Group").project.agg(["size", "sum"]).sort_values("sum", ascending=False).to_string())
    w = a.pivot_table(index="CDIACNumber", columns="ADTRReportingYearEnd", values="project", aggfunc="first"); b = o[o.project > 1e5]; s = w.reindex(b.CDIACNumber); still = (s[year] - s[year - 1]).abs().lt(1); print("C unchanged over the last two reports", int(still.sum()), "of", len(b), "| money", M(b.project.values[still.values].sum()), "| three reports", int((still & (s[year] - s[year - 2]).abs().lt(1)).sum()))
    e = y[y.close < "2019-07-01"]; print("D loans closed before July 2019 with a quarter or more left:", int(((e.project >= .25 * e.pstart) & (e.pstart > 0) & (e.project > 1e5)).sum()))
    z = a[~a.conduit]; off = (z.TotalReportableProceeds - z.TotalSpentDuringPeriod - z.TotalSpentAllPriorPeriods - z.TotalProceedsUnspentEndPeriod).abs(); print("E end not equal start minus spent, over $1,000:", round(float((off > 1000).mean()), 4), int((off > 1000).sum()), "of", len(z)); print("balance larger than the loan's proceeds", int((y.TotalProceedsUnspentEndPeriod > y.TotalReportableProceeds + 1000).sum()))
    pd.set_option("display.width", 250); print(o.sort_values("project", ascending=False).head(45)[["CDIACNumber", "Issuer", "IssueName", "Issuer Group", "Debt Type", "close", "pstart", "project", "names"]].assign(Issuer=lambda d: d.Issuer.str[:34], IssueName=lambda d: d.IssueName.str[:30], names=lambda d: d.names.str[:50], pstart=lambda d: (d.pstart / 1e6).round(1), project=lambda d: (d.project / 1e6).round(1), close=lambda d: d.close.dt.date).to_string(index=False)); return a, o


COUNTIES = "Alameda Alpine Amador Butte Calaveras Colusa Contra_Costa Del_Norte El_Dorado Fresno Glenn Humboldt Imperial Inyo Kern Kings Lake Lassen Los_Angeles Madera Marin Mariposa Mendocino Merced Modoc Mono Monterey Napa Nevada Orange Placer Plumas Riverside Sacramento San_Benito San_Bernardino San_Diego San_Francisco San_Joaquin San_Luis_Obispo San_Mateo Santa_Barbara Santa_Clara Santa_Cruz Shasta Sierra Siskiyou Solano Sonoma Stanislaus Sutter Tehama Trinity Tulare Tuolumne Ventura Yolo Yuba".split()
S = D + "sacs/"; KIND = ["21", "35", "40", "49"]


def key(x):
    x = re.sub(r"\(.*?\)", " ", str(x).lower()).replace("st.", "saint").replace("elem.", "elementary")
    return " ".join(w for w in re.sub(r"[^a-z]", " ", x).split() if w not in ("school", "district", "dist", "joint", "schools", "the", "of", "union", "public"))


def schools(year=2025):
    """Second part of the plan: what the districts' bond reports call unspent, against their own building fund on the same day."""
    a, g = table(); _, _, i = load(); y = a[(a.ADTRReportingYearEnd == year) & (a["Issuer Group"] == "K-12 School Districts") & (a["Debt Type"] == "General Obligation Bond")].merge(i[["CDIACNumber", "Issuer County"]], on="CDIACNumber")
    prev = a[a.ADTRReportingYearEnd == year - 1].set_index("CDIACNumber").project; y["still"] = (y.project - y.CDIACNumber.map(prev)).abs().lt(1) & (y.project > 1e5)
    l = pd.read_csv(S + "leas.csv", dtype=str).apply(lambda c: c.str.strip()); shared = l[l.Dtype == "Common Administration District"]; l = l[l.Dtype.isin(["Elementary School District", "Unified School District", "High School District", "Common Administration District"])]
    l["county"] = l.Ccode.astype(int).map(lambda n: COUNTIES[n - 1].replace("_", " ")); l["k"] = l.Dname.map(key) + "|" + l.county; l = l.drop_duplicates("k", keep=False)
    m = pd.read_csv(S + "capital_funds.csv", dtype=str).apply(lambda c: c.str.strip()); m = m[m.Object == "979Z"]; m["amount"] = m.amount.astype(float); w = m.pivot_table(index=["Ccode", "Dcode"], columns="Fund", values="amount", aggfunc="sum", fill_value=0)
    l = l.merge(w, left_on=["Ccode", "Dcode"], right_index=True, how="left").fillna({f: 0 for f in KIND}); y["k"] = y.Issuer.map(key) + "|" + y["Issuer County"].fillna("").str.split(";").str[0].str.strip()
    t = y.groupby("k").agg(issuer=("Issuer", "first"), loans=("project", "size"), says=("project", "sum"), still=("still", "sum"), stillsum=("project", lambda v: v[y.loc[v.index, "still"]].sum()), last=("close", "max"), filer=("FilingContactFirmOrAgency", "first")).reset_index()
    # second chance for names the two offices write differently ("Cupertino Union School District" / "Cupertino Union Elementary"): only if one district of the county fits
    # an elementary and a high school district that share one set of books ("Common Administration District") go together, loans and funds
    pairs = {(re.sub(r" (elementary|city|schools).*", "", d.lower()), COUNTIES[int(c) - 1].replace("_", " ")): key(d) + "|" + COUNTIES[int(c) - 1].replace("_", " ") for d, c in zip(shared.Dname, shared.Ccode)}
    def fit(k):
        n, c = k.split("|"); one = pairs.get((re.sub(r" (elementary|city|high|unified).*", "", n), c))
        if one and "unified" not in n: return one
        if k in known: return k
        n, c = k.split("|"); p = l[l.county == c]; n = " ".join(dict.fromkeys(n.split())); b = lambda z: " ".join(w for w in dict.fromkeys(z.split("|")[0].split()) if w not in ("elementary", "city", "unified", "high"))
        for want in (("elementary", "city"), ("elementary", "city", "high", "unified")):
            if "unified" in n.split() or "high" in n.split(): h = p[p.k.map(b).eq(b(n)) & p.k.map(lambda z: all((w in z.split("|")[0].split()) == (w in n.split()) for w in ("unified", "high")))]
            else: h = p[p.k.map(b).eq(b(n)) & ~p.k.str.contains(r"\bhigh\b")]
            if len(h) == 1: return h.k.iloc[0]
        return k
    known = set(l.k); t["k"] = t.k.map(fit); t = t.groupby("k").agg(issuer=("issuer", "first"), loans=("loans", "sum"), says=("says", "sum"), still=("still", "sum"), stillsum=("stillsum", "sum"), last=("last", "max"), filer=("filer", "first")).reset_index()
    t = t.merge(l[["k", "Dname", "Dtype"] + KIND], on="k", how="left"); t["kind"] = t[KIND].sum(axis=1); miss = t[t.Dname.isna()]; print("districts with bond reports", len(t), "not joined", len(miss), f"their money ${miss.says.sum() / 1e9:.2f} billion", miss.sort_values("says", ascending=False).k.head(25).tolist())
    t = t[t.Dname.notna()].copy(); t["gap"] = t.says - t["21"]; t["over"] = (t.says > 1.1 * t["21"]) & (t.gap > 1e6); t["overkind"] = (t.says > 1.1 * t.kind) & (t.says - t.kind > 1e6)
    print("joined", len(t), f"reports say ${t.says.sum() / 1e9:.2f} billion, Fund 21 holds ${t['21'].sum() / 1e9:.2f} billion, kind reading ${t.kind.sum() / 1e9:.2f} billion"); print("F over Fund 21:", int(t.over.sum()), f"gap ${t.gap[t.over].sum() / 1e6:.0f} million | G kind reading:", int(t.overkind.sum()), f"gap ${(t.says - t.kind)[t.overkind].sum() / 1e6:.0f} million")
    q = t[t.says > 1e6]; print("H with a balance that hasn't moved:", q[q.still > 0].over.agg(["mean", "size"]).round(3).tolist(), "others:", q[q.still == 0].over.agg(["mean", "size"]).round(3).tolist(), "| kind:", round(q[q.still > 0].overkind.mean(), 3), round(q[q.still == 0].overkind.mean(), 3)); return t


def payments(y, shuffle=None, lo=.02, hi=.06, a0=.80, a1=1.02, run=3):
    """Third part: loans whose yearly 'project spending' is the principal paid plus something that behaves like interest."""
    y = y.sort_values(["CDIACNumber", "ADTRReportingYearEnd"]).copy(); pay = y.pay.copy()
    if shuffle is not None:
        b = pd.qcut(y.PrincipalOutstandingBeginPeriod.rank(method="first"), 40, labels=False); pay = pay.groupby(b).transform(lambda v: v.sample(frac=1, random_state=shuffle).values)
    y["rest"] = y.pspent - pay; y["rate"] = y.rest / y.PrincipalOutstandingBeginPeriod; ok = y.rate.between(lo, hi) & (y.pspent > 1e5); g = y.groupby("CDIACNumber")
    step = ok & ok.groupby(y.CDIACNumber).shift(1, fill_value=False) & (y.ADTRReportingYearEnd - g.ADTRReportingYearEnd.shift(1)).eq(1) & (y.rest / g.rest.shift(1)).between(a0, a1); c = (~step).groupby(y.CDIACNumber).cumsum(); y["steps"] = step.groupby([y.CDIACNumber, c]).cumsum()
    return y[y.steps >= run - 1].groupby("CDIACNumber").agg(Issuer=("Issuer", "first"), kind=("Issuer Group", "first"), last=("ADTRReportingYearEnd", "max"), years=("steps", lambda v: int(v.max()) + 1))


def debtpay():
    a, g = table(); _, f, _ = load(); own = f.FundExpenditureDuringPeriodDescrpt.fillna("").str.contains(r"debt service|interest|principal|bond payment|coupon", case=False); k = ["CDIACNumber", "ADTRReportingYearEnd"]
    r = f[~f.FundName.fillna("").str.contains(RESERVE, case=False) & ~own].groupby(k).FundExpenditureDuringPeriodAmount.sum().rename("pspent"); y = a[~a.conduit].merge(r.reset_index(), on=k); y["pay"] = y.AdtrPrincipalPayment.fillna(0) + y.PrincipalRefundedOrRefinanced.fillna(0)
    t = payments(y); left = a[a.ADTRReportingYearEnd == 2025].set_index("CDIACNumber").project; t["left"] = t.index.map(left); n = [len(payments(y, s)) for s in range(10)]
    print("loans", len(t), "public bodies", t.Issuer.nunique(), "| shuffled", n, "| still shown unspent for 2025", f"${t.left.sum() / 1e6:.0f} million", "without the first district", f"${t.left[t.Issuer != t.groupby('Issuer').left.sum().idxmax()].sum() / 1e6:.0f} million"); print(t.sort_values("left", ascending=False).head(40).to_string()); print(t.kind.value_counts().to_string()); return t, y


if __name__ == "__main__": {"count": count, "schools": schools, "debtpay": debtpay}[sys.argv[1]]()
