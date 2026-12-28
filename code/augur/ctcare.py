"""F382: does every Connecticut child care center get its yearly unannounced visit? Rules: research/ctcare/PLAN.md. python -m augur.ctcare [get|count]"""
import io, json, sys, time
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, requests

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "research/ctcare/audit.json"; C = DATA / "ctcare"; F = dict(lic=("h8mr-dn95", "credentialidnt,name,licensenumber,licensetype,status,statusreason,effectivedate,expirationdate,firsteffectivedate,credentiallastmodifieddate,address2,city,maximumcapacity"), insp=("6rnk-h6iy", "caseidnt,caseactionidnt,respondentcredentialidnt,licensenumber,inspectiontype,inspectionstatus,actiontype,visitdate,closedate,caselastmodifieddate"), inv=("tett-bw6q", "caseidnt,respondentcredentialidnt,licensenumber,dateopened,dateclosed"), vio=("ccit-2ev8", "caseidnt,casetype,visitdate"))


def get():
    C.mkdir(parents=True, exist_ok=True)
    for k, (i, cols) in F.items(): b = requests.get(f"https://data.ct.gov/resource/{i}.csv", params={"$limit": 500000, "$select": cols}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=200).content; d = pd.read_csv(io.BytesIO(b), dtype=str, keep_default_na=False); d.to_parquet(C / f"{k}.parquet"); print(k, d.shape)


def load():
    L, I, V, W = (pd.read_parquet(C / f"{k}.parquet") for k in ("lic", "insp", "inv", "vio")); dt = lambda s: pd.to_datetime(s, errors="coerce")
    for c in ("effectivedate", "expirationdate", "firsteffectivedate", "credentiallastmodifieddate"): L[c] = dt(L[c])
    I["day"] = dt(I.visitdate); I["said"] = I.inspectiontype.str.contains(r"(?<!UN)ANNOUNCED"); I = I.sort_values("said", kind="stable").drop_duplicates(["caseidnt", "caseactionidnt"]); un = I[~I.inspectiontype.str.contains(r"(?<!UN)ANNOUNCED") & I.day.notna()]; a = un[["respondentcredentialidnt", "day"]].assign(k="visit", full=un.inspectiontype.str.contains("FULL") & un.actiontype.str.startswith("1"))
    v = V.drop_duplicates("caseidnt").assign(day=lambda z: dt(z.dateopened)); b = v[["respondentcredentialidnt", "day"]].assign(k="case", full=False); who = pd.concat([I[["caseidnt", "respondentcredentialidnt"]], V[["caseidnt", "respondentcredentialidnt"]]]).drop_duplicates("caseidnt"); w = W.assign(day=dt(W.visitdate)).dropna(subset=["day"]).drop_duplicates(["caseidnt", "day"]).merge(who, on="caseidnt"); ann = set(I[I.inspectiontype.str.contains(r"(?<!UN)ANNOUNCED")].caseidnt); c = w[~w.caseidnt.isin(ann)][["respondentcredentialidnt", "day"]].assign(k="finding", full=False)
    return L, I, pd.concat([a, b, c]).rename(columns={"respondentcredentialidnt": "id"}).query("day < '2026-12-28'")


def now(L, E, end, types=("Child Care Center", "Group Child Care Home")):
    A = L[L.licensetype.isin(types) & (L.status == "ACTIVE")].copy(); end = pd.Timestamp(end); A = A[A.firsteffectivedate <= end - pd.DateOffset(months=13)]; R = dict(licensed=len(A)); full = E[E.k == "visit"]
    for n, e in (("strict", full), ("generous", E), ("full_only", full[full.full])): last = A.credentialidnt.map(e[e.day <= end].groupby("id").day.max()); R[n] = dict(never=int(last.isna().sum()), **{f"none_in_{m}_months": int((last.isna() | (last < end - pd.DateOffset(months=m))).sum()) for m in (12, 13, 15, 18, 24)}); A["last_" + n] = last
    return R, A


def years(L, E, types=("Child Care Center", "Group Child Care Home"), town=None):
    A = L[L.licensetype.isin(types)]; A = A if town is None else A[A.city.str.upper().str.strip() == town]; out = {}
    for y in range(2012, 2027):
        a, b = pd.Timestamp(y, 1, 1), pd.Timestamp(y, 12, 31); gone = np.where(A.status == "ACTIVE", pd.Timestamp("2099-01-01"), A[["expirationdate", "credentiallastmodifieddate"]].min(axis=1)); q = A[(A.firsteffectivedate < a) & (pd.to_datetime(gone) > b)]; act = q.status == "ACTIVE"; r = dict(licensed=len(q), still_active=int(act.sum()))
        for n, e in (("strict", E[E.k == "visit"]), ("generous", E)): s = ~q.credentialidnt.isin(e[(e.day >= a) & (e.day <= b)].id); r[n] = int(s.sum()); r[n + "_active"] = int((s & act).sum())
        out[y] = r
    return out


def count():
    L, I, E = load(); R = dict(checked=time.strftime("%Y-%m-%d"), visits=int((E.k == "visit").sum()), visit_rows_without_date=int(I.day.isna().sum()), active={k: int(v) for k, v in L[L.status == "ACTIVE"].licensetype.value_counts().items()}); R["now"], A = now(L, E, "2026-12-27"); R["sixty_days_back"], _ = now(L, E, "2026-10-28"); R["by_type"] = {t: now(L, E, "2026-10-28", (t,))[0] for t in ("Child Care Center", "Group Child Care Home", "Family Child Care Home")}; R["years"] = years(L, E); R["years_family"] = years(L, E, ("Family Child Care Home",)); R["stamford_years"] = years(L, E, town="STAMFORD")
    json.dump(R, open(OUT, "w", encoding="utf8", newline="\n"), indent=1, default=int); [print(k, v) if k not in ("by_type", "years", "years_family", "stamford_years") else (print("--", k), [print("  ", a, b) for a, b in v.items()]) for k, v in R.items()]; A.to_parquet(C / "now.parquet"); return A


if __name__ == "__main__": [dict(get=get, count=count)[k]() for k in (sys.argv[1:] or ["get", "count"])]
