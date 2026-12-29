"""F508: does a late or missing yearly report tell that a Connecticut company is about to close?
Data: filing history ah3s-bes7 and register n7gp-d28j from data.ct.gov. `python -m augur.closingsigns get`"""
import sys, os, time, requests, numpy as np, pandas as pd
W = "AUGUR_DATA/closingsigns/"
UA = {"User-Agent": "ResearchClient/1.0"}

def get():
    """All filings from 2017 on, one file per calendar year (date, company, kind, report year)."""
    for y in range(2017, 2027):
        out = f"{W}f{y}.csv"
        if os.path.exists(out): continue
        q = {"$select": "account,filing_type,filing_date,report_year", "$limit": 3000000,
             "$where": f"filing_date>='{y}-01-01' and filing_date<'{y + 1}-01-01'"}
        for k in range(4):
            try:
                with requests.get("https://data.ct.gov/resource/ah3s-bes7.csv", params=q, headers=UA, stream=True, timeout=600) as r:
                    r.raise_for_status()
                    with open(out + ".part", "wb") as f:
                        for c in r.iter_content(1 << 20): f.write(c)
                os.replace(out + ".part", out); break
            except Exception as e: print(y, type(e).__name__, flush=True); time.sleep(20)
        print(y, os.path.getsize(out) if os.path.exists(out) else "missing", flush=True)

OWN = "Certificate of Dissolution"
ENDS = {OWN, "Certificate of Dissolution/Revocation", "Certificate of Cancellation", "Statement of Withdrawal Registration", "Certificate of Withdrawal", "Certificate of Merger", "Statement of Dissolution"}

def base():
    F = pd.read_parquet(W + "llc.parquet", columns=["account", "filing_type", "d"]); L = pd.read_parquet(W + "reg.parquet")
    dom = L[L.business_name_in_state_country.isna() & (L.billingstate.fillna("CT") == "CT")]
    return F[F.account.isin(dom.id)].reset_index(drop=True), dom.set_index("id")

def table(Y, F, L, outcome=True):
    """One row per always-punctual LLC, seen on June 30 of year Y."""
    T = pd.Timestamp; look = T(Y, 6, 30); A = F[F.filing_type == "Annual Report"]; X = None
    for k in (3, 2, 1):                                                    # on time in each of the three years before
        a = A[(A.d >= T(Y - k, 1, 1)) & (A.d <= T(Y - k, 6, 30))].groupby("account").d.min().dt.dayofyear.rename(f"day{k}")
        X = a.to_frame() if X is None else X.join(a, how="inner")
    X["reg"] = pd.to_datetime(L.date_registration.str[:10], errors="coerce").reindex(X.index)
    first = F.groupby("account").d.min().reindex(X.index)
    X = X[(X.reg < T(Y - 3, 1, 1)) | (X.reg.isna() & (first < T(Y - 3, 1, 1)))]
    e = F[F.filing_type.isin(ENDS)]; gone = e[e.d <= look].groupby("account").d.max()
    back = F[(F.filing_type == "Certificate of Reinstatement") & (F.d <= look)].groupby("account").d.max()
    g = gone.reindex(X.index); b = back.reindex(X.index); X = X[g.isna() | (b >= g)].copy()
    now = A[(A.d >= T(Y, 1, 1)) & (A.d <= look)].groupby("account").d.min().dt.dayofyear
    X["day"] = now.reindex(X.index); leap = T(Y, 3, 31).dayofyear
    X["group"] = np.where(X.day.isna(), "silent", np.where(X.day <= leap, "on time", "April-June"))
    X["age"] = (look - X.reg).dt.days / 365.25; X["habit"] = X[["day1", "day2", "day3"]].mean(axis=1); X["later"] = X.day - X.habit
    r = F[(F.d > look - pd.Timedelta(days=365)) & (F.d <= look)]
    for n, t in dict(agentgone=["Agent Resignation"], agent=["Agent Change"], addr=["Business Address Change", "Agent Address Change"], people=["Interim Notice", "Certificate of Amendment"], name=["Amend Name"]).items():
        X[n] = X.index.isin(r[r.filing_type.isin(t)].account).astype(int)
    if outcome:
        w = F[(F.d > look) & (F.d <= T(Y + 1, 6, 30))]
        X["closed"] = X.index.isin(w[w.filing_type == OWN].account).astype(int)
        X["gone"] = ((X.closed == 1) | ~X.index.isin(w[w.filing_type == "Annual Report"].account)).astype(int)
    return X

if __name__ == "__main__": globals()[sys.argv[1]]()
