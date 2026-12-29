"""F464: did the federal claims behind COVID disaster loans run out, and were they filed again from zero?

Colorado keeps every filing with its end, so the whole path is visible. Connecticut keeps a claim one year after it ended.
  python -m augur.sbaliens get      state files (Colorado wffy-3uut, ap62-sav4, 8upq-58vz; Connecticut xfev-8smz)
  python -m augur.sbaliens count
Loans over $25,000 come from USAspending's download (assistance number 59.008), files eidl_<state>_*.zip in the same folder.
"""
import glob, re, sys, urllib.parse, urllib.request, zipfile
import pandas as pd

P = "AUGUR_DATA/liens/"
DAY = pd.Timestamp("2026-12-28")
SBA = "upper(%s) like '%%SMALL BUSINESS ADMIN%%' or upper(%s) like '%%SMALL BUSINESS ADMN%%' or upper(%s)='SBA'"
FILES = {
    "co_sba_sp.csv": ("data.colorado.gov", "ap62-sav4", "spid,fileid,actiontype,recordstatus,organizationname,address1,city", SBA % (("organizationname",) * 3)),
    "co_filings.csv": ("data.colorado.gov", "wffy-3uut", "transactionid,masterdocumentid,transactiontype,filingdate,lapsedate,filingtype,documenttype,continuation,terminationflag,fileid", "filingdate>='2020-01-01' and documenttype like 'UCC%'"),
    "co_debtors.csv": ("data.colorado.gov", "8upq-58vz", "fileid,organizationname,lastname,firstname,city,state,zipcode,actiontypecode,recordstatus", None),
    "sba.csv": ("data.ct.gov", "xfev-8smz", None, SBA % (("sec_party_nm_bus",) * 3)),
    "ct_orig.csv": ("data.ct.gov", "xfev-8smz", "id_lien_flng_nbr,debtor_nm_bus,debtor_ad_str1,debtor_ad_city,debtor_ad_state,debtor_ad_zip,sec_party_nm_bus,dt_lapse,dt_accept", "cd_flng_type='ORIG FIN STMT' and tx_lien_descript in('OFS','STATE','PUBLIC-FINANCE') and debtor_nm_bus is not null"),
}


def get():
    for name, (host, sid, sel, where) in FILES.items():
        q = {"$limit": "3000000", "$order": ":id"}
        if sel: q["$select"] = sel
        if where: q["$where"] = where
        r = urllib.request.Request(f"https://{host}/resource/{sid}.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": "ResearchClient/1.0"})
        with urllib.request.urlopen(r, timeout=900) as a, open(P + name, "wb") as b:
            while (x := a.read(1 << 20)): b.write(x)
        print(name)


def key(s):
    s = re.sub(r"[^A-Z0-9]", "", str(s).upper().replace("&", "AND"))
    return re.sub(r"(LLC|INC|CORP|CORPORATION|INCORPORATED|LTD|LIMITED|COMPANY|CO|LP|LLP|PC|PLLC)$", "", s)


def loans(st):
    L = []
    for z in sorted(glob.glob(P + f"eidl_{st}_*.zip")):
        zf = zipfile.ZipFile(z)
        for n in zf.namelist():
            if "Assist" in n and n.endswith("csv"):
                use = ["assistance_award_unique_key", "action_date", "recipient_name", "face_value_of_loan", "cfda_number"]
                L += [k[k.cfda_number == "59.008"] for k in pd.read_csv(zf.open(n), dtype=str, chunksize=100000, usecols=use)]
    x = pd.concat(L, ignore_index=True).drop_duplicates()
    x["v"] = pd.to_numeric(x.face_value_of_loan, errors="coerce").fillna(0)
    g = x.groupby("assistance_award_unique_key").agg(v=("v", "sum"), d=("action_date", "min"), name=("recipient_name", "first"))
    g = g[g.v > 25000]; g["b"] = g.name.map(key)
    return g.groupby("b").agg(v=("v", "max"), d=("d", "min"))


def colorado():
    f = pd.read_csv(P + "co_filings.csv", dtype=str); s = pd.read_csv(P + "co_sba_sp.csv", dtype=str); D = pd.read_csv(P + "co_debtors.csv", dtype=str)
    for k in ("filingdate", "lapsedate"): f[k] = pd.to_datetime(f[k].str[:10], errors="coerce")
    first = f[f.transactiontype == "Initial Filing"]; a = f[f.transactiontype != "Initial Filing"]
    si = first[first.fileid.isin(set(s.fileid))].drop_duplicates("masterdocumentid").copy()
    si["cont"] = si.masterdocumentid.map(a[a.continuation == "true"].groupby("masterdocumentid").filingdate.min())
    term = a[a.terminationflag == "true"].groupby("masterdocumentid").filingdate.min(); si["term"] = si.masterdocumentid.map(term)
    si["end"] = si.filingdate + pd.DateOffset(years=5)
    si["s"] = "ran out"
    si.loc[si.end > DAY, "s"] = "not yet due"; si.loc[si.cont.notna() & (si.cont <= si.end), "s"] = "renewed"; si.loc[si.term.notna() & (si.term <= si.end), "s"] = "ended by SBA"
    D["b"] = D.organizationname.fillna(D.firstname.fillna("") + " " + D.lastname.fillna("")).map(key); D = D[D.b.str.len() > 3][["fileid", "b"]].drop_duplicates()
    m = si.merge(D, on="fileid"); old = si[si.filingdate.between("2020-04-01", "2021-12-28")]
    print("Colorado, SBA claims first filed April 2020 to December 28, 2021:", len(old), old.s.value_counts().to_dict())
    n = si[si.filingdate >= "2025-10-01"]; print("new since October 2025:", len(n), "on three days:", n.filingdate.isin(pd.to_datetime(["2025-11-24", "2026-08-11", "2026-09-23"])).sum(), n.filingdate.value_counts().head(3).to_dict())
    nm = m[m.filingdate >= "2025-10-01"]; j = nm.merge(m[m.filingdate < "2022-07-01"], on="b", suffixes=("", "_o"))
    k = j.sort_values("filingdate_o").groupby("masterdocumentid").agg(st=("s_o", lambda x: "+".join(sorted(set(x)))), end=("end_o", "max"), fd=("filingdate", "first"), orig=("filingdate_o", "min"), b=("b", "first"))
    r = k[(k.st == "ran out") & (k.fd > k.end)].drop_duplicates("b"); L = loans("CO")
    print("businesses whose claim had run out before the new one:", len(r), "days between, middle:", (r.fd - r.end).dt.days.median(), "over 365:", ((r.fd - r.end).dt.days > 365).sum())
    v = r.b.map(L.v); print("with a loan of the same name:", v.notna().sum(), "loan dollars", int(v.sum()), "| new filings with a loan name:", nm.assign(h=nm.b.isin(set(L.index))).groupby("masterdocumentid").h.max().mean())
    c = first[~first.fileid.isin(set(s.fileid)) & ~first.masterdocumentid.isin(set(term.index))].merge(D, on="fileid").merge(r[["b", "orig", "fd"]], on="b")
    c = c[(c.filingdate > c.orig) & (c.filingdate < c.fd) & (c.lapsedate > DAY)]
    print("of those, another lender filed in between and still stands:", c.b.nunique())
    print("renewed:", (old.s == "renewed").sum(), "-> filed again as share of renewed + filed again:", len(r) / (len(r) + (old.s == "renewed").sum()))
    return r


def connecticut():
    d = pd.read_csv(P + "sba.csv", dtype=str); d["acc"] = pd.to_datetime(d.dt_accept.str[:10]); d["lap"] = pd.to_datetime(d.dt_lapse.str[:10], errors="coerce")
    d["b"] = d.debtor_nm_bus.fillna(d.debtor_nm_first.fillna("") + " " + d.debtor_nm_last.fillna("")).map(key)
    o = d[d.cd_flng_type == "ORIG FIN STMT"].groupby("id_lien_flng_nbr").agg(acc=("acc", "min"), lap=("lap", "max"), b=("b", "first"), city=("debtor_ad_city", "first"))
    n = o[o.acc >= "2025-10-01"]; e = o[(o.lap <= DAY) & (o.acc >= "2020-10-01")]; L = loans("CT")
    print("\nConnecticut, new since October 2025:", len(n), "| days with 50 or more:", {str(k)[:10]: v for k, v in n.acc.value_counts().items() if v >= 50})
    v = n.b.map(L.v); dd = pd.to_datetime(n.b.map(L.d)); late = dd + pd.DateOffset(years=5) < n.acc
    print("with a loan of the same name:", v.notna().sum(), "dollars", int(v.sum()), "| loan more than five years old on the day of the new filing:", late.sum(), int(v[late].sum()))
    print("ended in the last 12 months:", len(e), "filed again:", e.b.isin(set(n.b)).sum(), "| renewed since 2025, first filed April 2020 to 2021:", ((o.acc >= "2020-04-01") & (o.acc < "2021-12-29") & (o.lap >= "2030-01-01")).sum())
    x = pd.read_csv(P + "ct_orig.csv", dtype=str); x = x[~x.sec_party_nm_bus.fillna("").str.upper().str.contains("SMALL BUSINESS ADM")]; x["b"] = x.debtor_nm_bus.map(key); x["acc"] = pd.to_datetime(x.dt_accept.str[:10]); x["lap"] = pd.to_datetime(x.dt_lapse.str[:10], errors="coerce")
    q = n[late].assign(loan=dd[late]).drop_duplicates("b"); c = x.merge(q[["b", "loan", "acc"]].rename(columns={"acc": "fd"}), on="b"); c = c[(c.acc > c.loan) & (c.acc < c.fd) & (c.lap > DAY)]
    print("another lender in between, still standing:", c.b.nunique(), "of", len(q), "| Stamford new filings:", (n.city.fillna("").str.upper() == "STAMFORD").sum())


if __name__ == "__main__":
    if sys.argv[1] == "get": get()
    else: colorado(); connecticut()
