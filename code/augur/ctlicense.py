"""F376: Medicaid payments (HHS file) for care by people whose Connecticut license had ended. Rules: research/ctlicense/PLAN.md. No names leave the cache folder.

python -m augur.ctlicense get    state license register and the Connecticut part of the federal provider register
python -m augur.ctlicense pay    the payment rows of those providers
python -m augur.ctlicense sums   the counts of the plan
python -m augur.ctlicense where  the state each person was enrolled in at the time"""
from __future__ import annotations
import io, re, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.compute as C, pyarrow.csv as pc, pyarrow.parquet as pq, requests

M = DATA / "medicaid"; D = DATA / "ctlicense"; D.mkdir(exist_ok=True); pa.set_cpu_count(2)
TREAT = ["1", "2", "3", "5", "7", "8", "12", "13", "14", "16", "18", "19", "23", "27", "44", "45", "46", "48", "58", "59", "BA", "17"]      # credential types that treat (rule 2)
OTHER = ["10", "11", "26", "49", "63", "MSW", "43"]      # also health: a live one keeps a person out (rule 3)
LIVE = ("ACTIVE", "PENDING", "APPROVED", "QUALIFIED", "CURRENT", "HOLD"); HARD = re.compile("SUSPEND|REVOK|SURREND|AGREED NOT|VOLUNTARY SURR")
norm = lambda s: re.sub(r"[^A-Z]", "", str(s).upper()); num = lambda s: re.sub(r"\D", "", str(s)).lstrip("0")


def get():
    S = requests.Session(); S.headers["User-Agent"] = "ResearchClient/1.0"; w = "type='INDIVIDUAL' and credentialtype in(" + ",".join(f"'{t}'" for t in TREAT + OTHER) + ")"; U = "https://data.ct.gov/resource/ngch-56tr.csv"
    n = int(S.get(U.replace(".csv", ".json"), params={"$select": "count(*) as n", "$where": w}, timeout=100).json()[0]["n"])
    f = lambda o: pd.read_csv(io.BytesIO(S.get(U, params={"$select": "credentialid,name,credentialtype,credentialnumber,credential,status,statusreason,issuedate,expirationdate,state", "$where": w, "$order": "credentialid", "$limit": 50000, "$offset": o}, timeout=110).content), dtype=str, keep_default_na=False)
    with ThreadPoolExecutor(3) as ex: d = pd.concat(ex.map(f, range(0, n, 50000)), ignore_index=True)
    print("licenses", n, len(d), "people", d.name.nunique()); d.to_parquet(D / "licenses.parquet")
    z = zipfile.ZipFile(M / "nppes.zip"); x = [i for i in z.namelist() if i.startswith("npidata") and "header" not in i][0]; L = [f"Provider License Number_{k}" for k in range(1, 16)]; T = [f"Provider License Number State Code_{k}" for k in range(1, 16)]
    W = ["NPI", "Entity Type Code", "Provider Last Name (Legal Name)", "Provider First Name", "Provider Other Last Name", "Provider Business Practice Location Address State Name", "Healthcare Provider Taxonomy Code_1"] + L + T; out = []
    with z.open(x) as g:
        for t in pc.open_csv(g, read_options=pc.ReadOptions(block_size=1 << 25, use_threads=False), convert_options=pc.ConvertOptions(include_columns=W, column_types={k: pa.string() for k in W})):
            t = pa.Table.from_batches([t]); t = t.filter(C.and_(C.equal(t.column(W[1]), "1"), C.equal(t.column(W[5]), "CT"))); out += [t] if len(t) else []
    r = pa.concat_tables(out).to_pandas(); r.to_parquet(D / "providers.parquet"); print("people with a practice address in Connecticut", len(r))


def match():
    d = pd.read_parquet(D / "licenses.parquet"); r = pd.read_parquet(D / "providers.parquet").fillna(""); p = d.name.str.upper().str.replace(r"[.,]", " ", regex=True).str.split()
    d["no"], d["exp"] = d.credentialnumber.map(num), pd.to_datetime(d.expirationdate, errors="coerce"); d["full"] = d.name.str.upper().map(norm); d["live"] = d.status.str.startswith(LIVE); d["hard"] = (d.status + " " + d.statusreason).str.contains(HARD)
    d["toks"] = p.map(lambda x: set(map(norm, x)) if isinstance(x, list) else set()); byno = {k: g for k, g in d[d.credentialtype.isin(TREAT) & (d.no != "")].groupby("no")}; byname = {}
    for i, t in enumerate(d.toks):
        for w in t: byname.setdefault(w, []).append(i) if len(w) > 2 else None
    LN, LS = [c for c in r if c.startswith("Provider License Number_")], [c for c in r if "State Code_" in c]; out = []; S = dict(people=len(r), ct_license=0, only_ct=0, number_and_name=0)
    for x in r.itertuples(index=False, name=None):
        q = dict(zip(r.columns, x)); s = [(q[a], q[b]) for a, b in zip(LN, LS) if q[b]]
        if not any(b == "CT" for _, b in s): continue
        S["ct_license"] += 1
        if any(b != "CT" for _, b in s): continue
        S["only_ct"] += 1; la, fi, ol = norm(q[r.columns[2]]), norm(q[r.columns[3]]), norm(q[r.columns[4]]); hit = None
        lp = {norm(w) for w in re.split(r"[\s-]+", q[r.columns[2]])} | {la}
        for a, _ in s:
            g = byno.get(num(a)); 
            if g is None: continue
            for i, t in zip(g.index, g.toks):
                if (lp & t) and any(w[:1] == fi[:1] for w in t - lp): hit = i; break
            if hit is not None: break
        if hit is None: continue
        S["number_and_name"] += 1; me = d.loc[hit]; big = max((w for w in lp if len(w) > 2), key=len, default=None); fam = set([hit])
        for l in {big, ol} - {None, ""}: fam |= {i for i in byname.get(l, []) if any(w == fi for w in d.toks.iat[i])}      # every health credential under the same last (or other last) and first name
        g = d.loc[list(fam)]; out.append(dict(npi=int(q["NPI"]), type=me.credentialtype, credential=me.credential, live=bool(g.live.any()), end=g.exp.max(), end_own=me.exp, hard=bool(g.hard.any()), status=me.status, reason=me.statusreason, n_lic=len(g), tax=q[r.columns[6]]))
    m = pd.DataFrame(out); print(S, "ended", (~m.live).sum(), "of them suspended, revoked or given up", (~m.live & m.hard).sum()); m.to_parquet(D / "match.parquet"); return m


def pay():
    m = match(); ids = pa.array(m.npi.astype(str)); f = pq.ParquetFile(M / "spend.parquet"); out = []
    for b in f.iter_batches(batch_size=4_000_000, use_threads=False):
        s = C.fill_null(C.is_in(b.column(1), ids), False); a = C.fill_null(C.is_in(b.column(0), ids), False); k = b.filter(C.or_(s, C.and_(a, C.is_null(b.column(1))))); out += [k.to_pandas()] if len(k) else []
    h = pd.concat(out, ignore_index=True); h.columns = ["bill", "serv", "code", "month", "people", "lines", "paid"]; h["who"] = h.serv.fillna(h.bill).astype("int64"); h.to_parquet(D / "pay.parquet"); print("rows", len(h), f"${h.paid.sum():,.0f}", "people paid", h.who.nunique(), "of", len(m))


def sums():
    m = pd.read_parquet(D / "match.parquet").set_index("npi"); h = pd.read_parquet(D / "pay.parquet"); e = m[~m.live & m.end.notna()]; h = h[h.who.isin(e.index)].copy(); h["month"] = pd.to_datetime(h.month + "-01"); h["gap"] = (h.month - h.who.map(e.end)).dt.days; h["hard"] = h.who.map(e.hard); h["cred"] = h.who.map(e.credential)
    for nm, a, b in (("after (93 days or more)", 93, 10 ** 6), ("a year or more after", 366, 10 ** 6), ("the year before", -365, 0)):
        for w, q in (("license ended", ~h.hard), ("suspended, revoked, given up", h.hard)):
            g = h[h.gap.between(a, b) & q]; print(f"{nm:25}{w:30}${g.paid.sum():>12,.0f} {g.who.nunique():>4} people {len(g):>6} rows {g.lines.sum():>8,} lines")
    g = h[h.gap >= 93]; print("by year", g.groupby(g.month.dt.year).paid.sum().round().to_dict()); print(g.groupby("cred").paid.agg(["sum", "size"]).sort_values("sum", ascending=False).head(12)); t = g.groupby("who").agg(paid=("paid", "sum"), first=("month", "min"), last=("month", "max"), biller=("bill", lambda x: x.value_counts().index[0] if x.notna().any() else None), code=("code", lambda x: x.value_counts().index[0])).nlargest(25, "paid").join(e[["credential", "end", "status", "reason", "n_lic"]]); pd.set_option("display.width", 230); print(t.to_string()); print("top 10 share", t.paid.head(10).sum() / g.paid.sum())


def where():
    """which state had each person enrolled in the month of care (federal enrollment file)? Added after the first look: most were people who had moved away."""
    m = pd.read_parquet(D / "match.parquet").set_index("npi"); h = pd.read_parquet(D / "pay.parquet"); e = m[~m.live & m.end.notna()]; h = h[h.who.isin(e.index)].copy(); h["month"] = pd.to_datetime(h.month + "-01"); h = h[(h.month - h.who.map(e.end)).dt.days >= 93]
    r = pd.read_parquet(M / "register.parquet", columns=["npi", "state"]).set_index("npi").state; h["bst"] = pd.to_numeric(h.bill, errors="coerce").map(r).fillna("none given"); R = dict(all=[round(h.paid.sum()), int(h.who.nunique())], biller_in_connecticut=[round(h[h.bst == "CT"].paid.sum()), int(h[h.bst == "CT"].who.nunique())]); g = h[h.bst == "CT"]; ids = pa.array(sorted({str(x) for x in g.who})); o = []
    for b in pq.ParquetFile("AUGUR_DATA/enrolled/segments.parquet").iter_batches(batch_size=1_000_000, use_threads=False, columns=["NPI", "STATE_CD", "ENRL_START_DT", "ENRL_END_DT", "ENRL_STATUS_CD"]): k = b.filter(C.fill_null(C.is_in(b.column(0), ids), False)); o += [k.to_pandas()] if len(k) else []
    s = pd.concat(o, ignore_index=True); s["npi"] = s.NPI.astype("int64"); s["a"] = pd.to_datetime(s.ENRL_START_DT, errors="coerce").fillna(pd.Timestamp("1900-01-01")); s["z"] = pd.to_datetime(s.ENRL_END_DT, errors="coerce").fillna(pd.Timestamp("2100-01-01")); s = s[s.ENRL_STATUS_CD.isin(["02", "03", "04", "05"])][["npi", "STATE_CD", "a", "z"]].drop_duplicates()
    q = g.groupby(["who", "month"]).paid.sum().reset_index(); x = q.merge(s, left_on="who", right_on="npi"); x = x[(x.a <= x.month + pd.offsets.MonthEnd(0)) & (x.z >= x.month)]; q = q.merge(x.groupby(["who", "month"]).STATE_CD.agg(frozenset).reset_index(), how="left", on=["who", "month"])
    q["w"] = q.STATE_CD.map(lambda v: "no state" if not isinstance(v, frozenset) else "Connecticut only" if v == {"CT"} else "Connecticut and others" if "CT" in v else "other states only"); R["biller_in_connecticut_by_enrollment"] = {k: [round(v.paid.sum()), int(v.who.nunique())] for k, v in q.groupby("w")}
    import json; json.dump(R, open("research/ctlicense/audit.json", "w", encoding="utf8", newline="\n"), indent=1); print(R)


if __name__ == "__main__": globals()[sys.argv[1]]()
