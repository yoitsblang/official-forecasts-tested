"""F377: providers whom Medicare revoked, in the Medicaid payment file and the Medicaid enrollment file. Rules: research/revoked/PLAN.md. No names leave the cache folder.

python -m augur.revoked listed   rule 6 (enrollment file) and the numbers of rule 7
python -m augur.revoked pay      the payment rows of the revoked numbers
python -m augur.revoked sums     the counts of the plan
python -m augur.revoked final    the numbers of the public page"""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.compute as C, pyarrow.parquet as pq

D, M = DATA / "enrolled", DATA / "medicaid"; pa.set_cpu_count(1); pa.set_io_thread_count(1); OUT = Path(__file__).resolve().parents[1] / "research/revoked"
RULE = [("felony", r"\(A\)\(3\)"), ("billing abuse or false information", r"\(A\)\((4|8)\)"), ("banned or ended elsewhere", r"\(A\)\((2|12)\)"), ("not licensed", r"Not Professionally Licensed|Not Properly Licensed"), ("all other", r".")]


def revoked(clean=False):
    r = pd.read_parquet(D / "revoked.parquet"); r = r[r.NPI.fillna("").str.fullmatch(r"[12]\d{9}")].copy(); r["day"] = pd.to_datetime(r.REVOCATION_EFCTV_DT); r["g"] = len(RULE) - 1
    x = pd.to_datetime(r.REENROLLMENT_BAR_EXPRTN_DT, errors="coerce"); r["clean"] = [any(abs((b - (a + pd.DateOffset(years=n))).days) <= 3 for n in range(1, 11)) if pd.notna(b) else False for a, b in zip(r.day, x)]      # rule 1b: the bar runs whole years from the effective date, so the date was not set backwards
    for i, (_, p) in reversed(list(enumerate(RULE))): r.loc[r.REVOCATION_RSN.str.contains(p, case=False, regex=True), "g"] = i
    a = r.groupby("NPI").agg(day=("day", "max"), clean=("clean", "all"), g=("g", "min"), state=("STATE_CD", "first"), kind=("PROVIDER_TYPE_DESC", "first"), why=("REVOCATION_RSN", "first"), org=("ORG_NAME", lambda x: bool((x.fillna("") != "").any()))); a["group"] = [RULE[i][0] for i in a.g]
    b = pd.read_parquet(M / "ban.parquet"); a["banned"] = a.index.astype("int64").isin(b.npi); return a[(a.day <= "2024-09-30") & (a.clean | (not clean))]


def listed():
    a = revoked(False); print(a.group.value_counts().to_dict(), "also on the ban list", a.banned.sum()); f = pq.ParquetFile(D / "segments.parquet"); ids = pa.array(a.index); o, dead, st = [], [], {}
    for b in f.iter_batches(batch_size=1_000_000, use_threads=False, columns=["NPI", "STATE_CD", "ENRL_START_DT", "ENRL_END_DT", "ENRL_STATUS_CD", "ENRL_STATUS_DESC", "PRVDR_TYPE_DESC"]):
        o.append(b.filter(C.fill_null(C.is_in(b.column(0), ids), False)).to_pandas()); dead.append(b.filter(C.fill_null(C.equal(b.column(4), "80"), False)).to_pandas())
        for x in b.select([1, 3]).to_pandas().assign(e=lambda x: x.ENRL_END_DT.isna()).groupby("STATE_CD").e.agg(["size", "sum"]).itertuples(): k = st.setdefault(x.Index, [0, 0]); k[0] += int(x.size) if not callable(x.size) else int(x[1]); k[1] += int(x[2])
    pd.concat(o, ignore_index=True).to_parquet(D / "seg_revoked.parquet"); pd.concat(dead, ignore_index=True).to_parquet(D / "seg_dead.parquet"); json.dump(st, open(D / "states.json", "w")); print("segments of revoked numbers", sum(map(len, o)), "deceased segments", sum(map(len, dead)), "states", len(st), {s: (n, round(e / n, 2)) for s, (n, e) in sorted(st.items())})


def pay():
    a = revoked(False); ids = pa.array(a.index); f = pq.ParquetFile(M / "spend.parquet"); o = []
    for b in f.iter_batches(batch_size=4_000_000, use_threads=False):
        k = b.filter(C.or_kleene(C.fill_null(C.is_in(b.column(0), ids), False), C.fill_null(C.is_in(b.column(1), ids), False))); o += [k.to_pandas()] if len(k) else []
    h = pd.concat(o, ignore_index=True); h.columns = ["bill", "serv", "code", "month", "people", "lines", "paid"]; h.to_parquet(D / "pay.parquet"); print("rows", len(h), f"${h.paid.sum():,.0f}")


def rows():
    a = revoked(); h = pd.read_parquet(D / "pay.parquet"); h = h[(h.serv != "5200000300") & (h.bill != "5200000300")].reset_index(drop=True); h["month"] = pd.to_datetime(h.month.astype(str).str[:7] + "-01")
    for c in ("bill", "serv"): h[c + "_gap"] = (h.month - h[c].map(a.day)).dt.days
    return a, h


def pick(a, h, lo, hi, whole=False):
    """rows in which the biller's or the caregiver's date lies lo to hi days back; the number counted is the biller if it is one of them, else the caregiver"""
    B, S = h.bill_gap.between(lo, hi), h.serv_gap.between(lo, hi)
    if whole: ok = a.index[a.day.between("2018-12-31", "2023-10-31")]; B &= h.bill.isin(ok); S &= h.serv.isin(ok)
    g = h[B | S].copy(); g["who"] = h.bill.where(B, h.serv)[B | S]; g["group"] = g.who.map(a.group); g["banned"] = g.who.map(a.banned); g["biller"] = B[B | S]; return g


def sums():
    a, h = rows(); R = dict(all_numbers=len(revoked(False)), date_not_backwards=len(revoked(True)), revoked_numbers=a.groupby(["group", "banned"]).size().unstack(fill_value=0).rename(columns={False: "not_on_ban_list", True: "on_ban_list"}).to_dict("index"), windows={}); f = lambda g: {k: dict(paid=round(v.paid.sum()), numbers_with_money=int((v.groupby("who").paid.sum() > 0).sum()), billed_by_them=round(v[v.biller].paid.sum())) for k, v in g.groupby("group")}
    for nm, lo, hi, w in (("31 days or more after", 31, 10 ** 6, False), ("366 days or more after", 366, 10 ** 6, False), ("year before (whole)", -365, 0, True), ("days 31 to 396 after (whole)", 31, 396, True)):
        g = pick(a, h, lo, hi, w); R["windows"][nm] = dict(not_on_ban_list=f(g[~g.banned]), on_ban_list=f(g[g.banned])); print("==", nm, f"{g.paid.sum():,.0f}", g.who.nunique()); [print("   ", k, v) for k, v in R["windows"][nm]["not_on_ban_list"].items()]
    json.dump(R, open(OUT / "audit.json", "w", encoding="utf8", newline="\n"), indent=1); g = pick(a, h, 366, 10 ** 6); g = g[~g.banned & g.group.isin([RULE[0][0], RULE[1][0]])]; r = pd.read_parquet(M / "register.parquet", columns=["npi", "state", "tax"]).set_index("npi"); g["st"] = g.who.astype("int64").map(r.state)
    print("by state", {k: round(v) for k, v in g.groupby("st").paid.sum().nlargest(12).items()}, "Connecticut", g[g.st == "CT"].paid.sum()); pd.set_option("display.width", 250); print(g.groupby("who").agg(paid=("paid", "sum"), first=("month", "min"), last=("month", "max"), rows=("paid", "size"), biller=("biller", "mean"), code=("code", lambda x: x.value_counts().index[0])).nlargest(20, "paid").join(a[["day", "group", "state", "kind", "org"]]).to_string())


def final():
    """the numbers of the public page: each payment row once, numbers not on the federal ban list (second count: December 27, 2026)"""
    a, h = rows(); R = json.load(open(OUT / "audit.json", encoding="utf8")); a = a[~a.banned]; ok = a.index[a.day.between("2018-12-31", "2023-10-31")]; big = h[h.bill.isin(ok) | h.serv.isin(ok)]; P = {}
    for nm, lo, hi, w in (("after_31_days", 31, 10 ** 6, False), ("after_366_days", 366, 10 ** 6, False), ("year_before", -365, 0, True), ("year_after", 31, 396, True)):
        B, S = h.bill_gap.between(lo, hi) & h.bill.isin(ok if w else a.index), h.serv_gap.between(lo, hi) & h.serv.isin(ok if w else a.index); m = pd.concat([h[B].groupby("bill").paid.sum(), h[S & (h.serv != h.bill)].groupby("serv").paid.sum()]); m = m.groupby(level=0).sum(); P[nm] = dict(paid=round(h[B | S].paid.sum()), numbers_with_money=int((m > 0).sum()), billed_by_the_number=round(h[B].paid.sum()), largest_number=round(m.max()))
        if w: P[nm]["without_the_largest_of_the_year_before"] = None; P[nm]["_m"] = m
    top = P["year_before"]["_m"].idxmax(); [P[k].update(without_the_largest_of_the_year_before=round(P[k]["paid"] - P[k]["_m"].get(top, 0))) for k in ("year_before", "year_after")]; [P[k].pop("_m") for k in ("year_before", "year_after")]
    r = pd.read_parquet(D / "revoked.parquet"); r["e"], r["x"] = pd.to_datetime(r.REVOCATION_EFCTV_DT), pd.to_datetime(r.REENROLLMENT_BAR_EXPRTN_DT); x = r.sort_values("e").groupby("NPI").x.max() - pd.DateOffset(years=10); q = {}
    for c in ("bill", "serv"): st = h[c].map(x); q[c] = h[c].isin(a.index) & (h[c + "_gap"] >= 31) & (h.month < st)
    P["before_the_notice_could_exist"] = dict(paid=round(h[q["bill"] | q["serv"]].paid.sum()), numbers=int(h.bill.where(q["bill"], h.serv)[q["bill"] | q["serv"]].nunique()))
    s = pd.read_parquet(D / "seg_revoked.parquet"); st = json.load(open(D / "states.json")); never = sorted(k for k, (n, e) in st.items() if e / n > .9); g = a[a.group.isin([RULE[0][0], RULE[1][0]]) & (a.day + pd.Timedelta(days=180) <= "2024-12-31")]; s = s[s.NPI.isin(g.index) & s.ENRL_STATUS_CD.isin(["02", "03", "04", "05"])]; t = s.NPI.map(g.day) + pd.Timedelta(days=180); s = s[(pd.to_datetime(s.ENRL_START_DT, errors="coerce").fillna(pd.Timestamp("1900-01-01")) <= "2024-12-31") & (pd.to_datetime(s.ENRL_END_DT, errors="coerce").fillna(pd.Timestamp("2200-01-01")) >= t)]
    P["still_listed_after_180_days"] = dict(eligible=len(g), listed=int(s.NPI.nunique()), states_that_hardly_ever_close=never, listed_without_those=int(s[~s.STATE_CD.isin(never)].NPI.nunique()), by_state=s.groupby("STATE_CD").NPI.nunique().sort_values(ascending=False).to_dict()); R["page"] = P; json.dump(R, open(OUT / "audit.json", "w", encoding="utf8", newline="\n"), indent=1); print(json.dumps(P, indent=1))


if __name__ == "__main__": globals()[sys.argv[1]]()
