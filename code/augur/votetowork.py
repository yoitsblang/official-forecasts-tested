"""F705: from a yes vote for a school building loan to the money. Plan: research/votetowork/PLAN.md   python -m augur.votetowork practice|exam"""
import json, re, sys
import numpy as np, pandas as pd
F = "AUGUR_DATA/"


def norm(s):
    s = re.sub(r"\([^)]*\)", " ", str(s).lower()); s = re.sub(r"[^a-z0-9 ]", " ", s); s = re.sub(r"\bmt\b", "mount", s); s = re.sub(r"\b(school facilities improvement district|sfid|improvement district|no|number)\b.*$", "", s)
    for a, b in ((r"\bunified school district\b|\bunified sd\b|\busd\b", "u"), (r"\bunion high school district\b|\bjoint union high school district\b|\bhigh school district\b", "h"), (r"\bcommunity college district\b|\bjoint community college district\b|\bccd\b", "c"), (r"\b(union|joint|elementary|school|district|city|of|the|county|public|schools)\b", " ")): s = re.sub(a, " " + b + " ", s)
    return " ".join(s.split())


def votes():
    d = pd.DataFrame(json.load(open(F + "caadtr/elections_full.json", encoding="utf-8"))); d["date"] = pd.to_datetime(d.ElectionDate); d = d[d.TypeTaxDebt.fillna("").str.contains("General Obligation") & d.ElectionResult.eq("Pass") & d.FinancePurpose.fillna("").str.contains("K-12|College|School") & ~d.AgencyName.str.startswith(("State of", "Los Angeles Unified"))].copy()
    d["amt"] = pd.to_numeric(d.Amount.astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce"); d["key"] = d.AgencyName.map(norm); d["y"] = d.date.dt.year; d["co"] = d.AgencyCounty.fillna("").str.split(";").str[0].str.strip().str.lower(); d["key"] = d.key + " @" + d.co
    full = pd.DataFrame(json.load(open(F + "caadtr/elections_full.json", encoding="utf-8"))); bad = set(map(tuple, full[full.ElectionResult.eq("Fail")][["ElectionDate", "AgencyName", "MeasureName"]].values)); th = d.ThresholdValue.map({"55%": 55, "Two-thirds": 66.6, "Majority": 50}).fillna(50)
    d = d[np.array([t not in bad for t in map(tuple, d[["ElectionDate", "AgencyName", "MeasureName"]].values)]) & (d.YesPct >= th - .05)].drop_duplicates(["ElectionDate", "key", "MeasureName", "amt"]); SAME = {"evergreen @santa clara": "evergreen evergreen @santa clara", "santa barbara h @santa barbara": "santa barbara secondary high @santa barbara", "redwood shores @san mateo": "belmont redwood shores @san mateo"}; d["key"] = d.key.replace(SAME)
    return d[d.amt > 0].groupby(["key", "y"]).agg(name=("AgencyName", "first"), county=("AgencyCounty", "first"), date=("date", "min"), amt=("amt", "sum"), n=("amt", "size"), yes=("YesPct", "mean")).reset_index(), d


def sales():
    d = pd.read_csv(F + "caaudit/cdiac_issues.csv", low_memory=False); d = d[d["Issuer Group"].isin(["K-12 School Districts", "Community College Districts"]) & (d["Debt Type"] == "General Obligation Bond") & (d["Sold Status"] == "Sold")].copy(); n = lambda c: pd.to_numeric(d[c].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce").fillna(0)
    d["new"] = (n("Principal Amount") - n("Refunding Amount")).clip(lower=0); d["sale"] = pd.to_datetime(d["Sale Date"], errors="coerce"); d["key"] = d.Issuer.map(norm); t = d["Issue Name"].fillna("") + " " + d["Project/Series Name"].fillna("")
    a = t.str.extract(r"((?:19|20)\d\d)\s+(?:Measure\s+\w+\s+)?Elec", flags=re.I)[0]; b = t.str.extract(r"Elec(?:t(?:ion)?)?\s*(?:of)?\s*(?:[A-Za-z]+\s+\d*,?\s*)?((?:19|20)\d\d)", flags=re.I)[0]; d["y"] = pd.to_numeric(a.fillna(b), errors="coerce"); d["key"] += " @" + d["Issuer County"].fillna("").str.split("[;,]").str[0].str.strip().str.lower(); return d[["key", "Issuer", "Issue Name", "sale", "new", "y"]]



def base(k): return " ".join(w for w in k.split("@")[0].split() if w not in ("u", "h", "c", "unified", "facilities", "junior", "college", "kern", "orange", "fresno", "co", "hcs", "cccfa", "cscrpa", "middle", "local", "funding", "authority"))


def table(a, b, upto="2027-01-01"):
    """one line per district and vote year: days to the first loan, money borrowed after 1, 2, 3, 5, 10 years"""
    v, _ = votes(); s = sales(); v = v[(v.date >= a) & (v.date <= b)].copy(); s = s[(s.new > 0) & s.y.notna() & (s.sale < upto)].copy(); have = set(zip(v.key, v.y)); bb = {}
    for k, y in have: bb.setdefault((base(k), y), set()).add(k)
    def fix(k, y):
        if (k, y) in have: return k
        c = bb.get((base(k), y), set()) if base(k) else set(); q = [x for x in c if x.split("@")[1] == k.split("@")[1]]; q = q or [x for x in c if x.split("@")[0] == k.split("@")[0]] or list(c); return q[0] if len(q) == 1 else k
    s["key"] = [fix(k, y) for k, y in zip(s.key, s.y)]; m = s.merge(v[["key", "y", "date", "amt"]], on=["key", "y"]); m["d"] = (m.sale - m.date).dt.days; m = m[m.d >= 0]; g = m.groupby(["key", "y"])
    v = v.merge(g.d.min().rename("first").reset_index(), how="left", on=["key", "y"])
    for t in (1, 2, 3, 5, 10): v = v.merge(m[m.d <= 365.25 * t].groupby(["key", "y"]).new.sum().rename(f"b{t}").reset_index(), how="left", on=["key", "y"]); v[f"b{t}"] = np.minimum(v[f"b{t}"].fillna(0) / v.amt, 1.0).where(v.date + pd.Timedelta(days=int(365.25 * t)) <= pd.Timestamp(upto))
    al = s.merge(v[["key", "y"]], on=["key", "y"], how="left", indicator=True); return v, s, al[(al._merge == "left_only") & al.y.between(v.y.min(), v.y.max())]


def show(v, al, lab):
    w = v.amt; print(f"## {lab}: {len(v)} votes, ${w.sum()/1e9:.1f} billion; loans with a year but no vote: {len(al)}"); f = v["first"]
    for d, n in ((183, "6 months"), (365, "12 months"), (731, "2 years"), (1096, "3 years"), (1826, "5 years")): k = v.date + pd.Timedelta(days=d) <= pd.Timestamp("2027-01-01"); print(f"  first loan within {n}: {(f[k] <= d).mean():.0%} of {k.sum()}", end=";")
    print()
    for t in (1, 2, 3, 5, 10): k = v[f"b{t}"].notna(); print(f"  borrowed after {t} years: {100*(v[f'b{t}']*w)[k].sum()/w[k].sum():.1f}% of the money, middle vote {100*v[f'b{t}'][k].median():.0f}% ({k.sum()} votes)") if k.any() else None
    print(pd.DataFrame({"n": v.groupby("y").size(), "bn": (v.groupby("y").amt.sum() / 1e9).round(2), "in 12m": (v["first"] <= 365).groupby(v.y).mean().round(2), "b2": v.assign(x=v.b2 * w).groupby("y").x.sum().div(v.groupby("y").amt.sum()).round(2), "b5": v.assign(x=v.b5 * w).groupby("y").x.sum().div(v.groupby("y").amt.sum()).round(2), "b10": v.assign(x=v.b10 * w).groupby("y").x.sum().div(v.groupby("y").amt.sum()).round(2)}).to_string())



def feats(v):
    k = v.key.str.split("@").str[0]; end = lambda c: k.str.contains(rf"\b{c}\b").astype(float); return np.column_stack([np.ones(len(v)), np.log(v.amt / 1e7), np.log(v.amt / 1e7) ** 2, end("u"), end("h"), end("c"), v.yes - 65, (v.date.dt.month >= 11).astype(float)]).astype(float)


def forecast(tr, te):
    for c, n in (("b2", "share borrowed after two years"), ("in12", "first loan within 12 months")):
        for q in (tr, te): q["in12"] = (q["first"] <= 365).astype(float)
        a, b = tr[tr[c].notna()], te[te[c].notna()]; w = np.linalg.lstsq(feats(a), a[c].values, rcond=None)[0]; p = np.clip(feats(b) @ w, 0, 1); m0, m1 = (b[c] - a[c].mean()).abs().mean(), (b[c] - p).abs().mean(); print(f"forecast {n}: miss {m1:.3f} against {m0:.3f} for the plain average ({1-m1/m0:+.1%}); money: forecast {(p*b.amt).sum()/b.amt.sum():.3f}, real {(b[c]*b.amt).sum()/b.amt.sum():.3f}; weights", w.round(3))


if __name__ == "__main__":
    v, s, al = table("2002-01-01", "2016-12-31")
    if sys.argv[1] == "practice": show(v, al, "Practice 2002 to 2016"); forecast(v[v.y <= 2010].copy(), v[v.y > 2010].copy()); z = v[v["first"].isna() | (v["first"] > 1826)]; print(len(z), z.amt.sum() / 1e9)
    else:
        e, s, al = table("2018-11-01", "2022-12-31"); show(e, al, "Exam, November 2018 to 2022"); forecast(v.copy(), e.copy()); z = e[e["first"].isna()]; print(z[["name", "date", "amt", "yes"]].to_string()); print(al[["Issuer", "y"]].drop_duplicates().to_string())
        # later: the 2024 votes as a second test, votes of 2026 sealed, and the chain from vote to spending
        n, _, _ = table("2024-01-01", "2024-12-31"); print("votes of 2024:"); show(n, al[:0], "2024"); forecast(v.copy(), n.copy())
        a = pd.concat([v, e]).copy(); w26, _, _ = table("2026-01-01", "2026-12-31"); w = np.linalg.lstsq(feats(a), a.b2.values, rcond=None)[0]; w26["share2"] = np.clip(feats(w26) @ w, 0, 1).round(3); print(f"votes of 2026 so far: {len(w26)}, ${w26.amt.sum()/1e9:.2f} billion, expected borrowed after two years ${(w26.share2*w26.amt).sum()/1e9:.2f} billion")
        import hashlib, os; os.makedirs("public_repo/live/votetowork", exist_ok=True); q = w26[["name", "county", "date", "amt", "yes", "share2"]].copy(); q["date"] = q.date.dt.date; q.columns = ["district", "county", "vote", "allowed", "yes_pct", "expected_share_borrowed_after_2_years"]; q.to_csv("public_repo/live/votetowork/june2026.csv", index=False, lineterminator="\n"); print("sealed", hashlib.sha256(open("public_repo/live/votetowork/june2026.csv", "rb").read()).hexdigest())
        al2 = pd.concat([v, e]); b = [0] + [(al2[f"b{t}"] * al2.amt)[al2[f"b{t}"].notna()].sum() / al2.amt[al2[f"b{t}"].notna()].sum() for t in (1, 2, 3)]; b5 = (al2.b5 * al2.amt).sum() / al2.amt[al2.b5.notna()].sum(); b10 = (al2.b10 * al2.amt).sum() / al2.amt[al2.b10.notna()].sum(); B = np.interp(np.arange(0, 11, .25), [0, 1, 2, 3, 5, 10], b + [b5, b10]); S = lambda t: np.interp(t, [0, 1, 2, 3, 4, 5, 7], [0, .225, .508, .754, .876, .96, 1]); G = np.arange(0, 11, .25)
        for t in (1, 2, 3, 4, 5, 7, 10): i = int(t * 4); print(f"  {t} years after the vote: borrowed {B[i]:.0%}, spent {(np.diff(B[:i+1]) * S(t - (G[:i] + .125))).sum():.0%}")
