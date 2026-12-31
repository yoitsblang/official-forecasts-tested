"""F629: Connecticut licenses that are losing people. Rules: plans/trades.md.  python -m augur.trades"""
import glob, json, pandas as pd
F = "AUGUR_DATA/downloads/"      # cred/p*.csv: the whole table ngch-56tr from data.ct.gov, in parts
GROUPS = {"Fire sprinkler contractors": ["FIRE PROTECTION UNLIMITED CONTRACTOR"], "Fire sprinkler fitters": ["FIRE PROTECTION UNLIMITED JOURNEYPERSON"], "Home appraisers (residential)": ["CERTIFIED RESIDENTIAL REAL ESTATE APPRAISER"],
          "Septic cleaners": ["SUB-SURFACE SEWAGE CLEANER"], "Septic installers": ["SUB-SURFACE SEWAGE INSTALLER"], "Water distribution operators, all classes": ["DISTRIBUTION SYSTEM OPERATOR - CLASS " + x for x in ("I", "II", "III")],
          "Water treatment operators, all classes": ["WATER TREATMENT PLANT OPERATOR - CLASS " + x for x in ("I", "II", "III", "IV")], "Nursing home administrators": ["NURSING HOME ADMINISTRATOR"], "Crane operators": ["CRANE OPERATOR"]}


def load():
    d = pd.concat([pd.read_csv(p, dtype=str, usecols=["credentialid", "credential", "credentialtype", "status", "statusreason", "active", "issuedate", "effectivedate", "expirationdate", "type"]) for p in sorted(glob.glob(F + "cred/p*.csv"))]).drop_duplicates("credentialid")
    for c in ("issuedate", "effectivedate", "expirationdate"): d[c] = pd.to_datetime(d[c].str[:10], errors="coerce")
    d["credential"] = d.credential.str.strip().str.upper(); return d


def held(a, t): t = pd.Timestamp(t); return (a.issuedate <= t) & (a.expirationdate >= t)


if __name__ == "__main__":
    d = load(); a = d[d.issuedate.notna() & d.expirationdate.notna()]; n = pd.DataFrame({y: a[held(a, f"{y}-07-01")].groupby("credential").size() for y in range(2016, 2027)}).fillna(0).astype(int); n["active_now"] = d[d.active == "1"].groupby("credential").size()
    k = n[n[2016] >= 100]; low = k[k[2026] <= .8 * k[2016]]; print("credentials with 100+ holders in 2016:", len(k), "| 20% or more fewer in 2026:", len(low)); now = pd.Timestamp("2026-12-30"); R = []
    for g, names in GROUPS.items():
        x = a[a.credential.isin(names)]; r = {"trade": g, **{f"{y}-07-01": int(held(x, f"{y}-07-01").sum()) for y in range(2016, 2027)}, "2026-12-30": int(held(x, now).sum())}; h = x[held(x, now) & (x.issuedate > "1901-01-02")]
        r["middle_years"] = round(((now - h.issuedate).dt.days / 365.25).median(), 1); r["new_since_july_2021"] = int((x.issuedate >= "2021-07-01").sum()); r["change"] = round(r["2026-07-01"] / r["2016-07-01"] - 1, 3); R.append(r)
    pd.DataFrame(R).to_csv("research/trades/count.csv", index=False); print(pd.DataFrame(R).to_string()); json.dump(dict(names=len(k), fell20=len(low)), open("research/trades/all.json", "w"))
