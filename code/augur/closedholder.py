"""F595: active licenses whose holder the company register lists as closed. get | count. Plan: research/closedholder/PLAN.md"""
import sys, re, os, requests, time
import pandas as pd
D = "AUGUR_DATA/closedholder/"; UA = {"User-Agent": "ResearchClient/1.0"}; REG = "AUGUR_DATA/liens/ct_reg.csv"
SHUT = {"Forfeited", "Dissolved", "Revoked", "Withdrawn"}
CORP = re.compile(r"\b(LLC|L\.L\.C|INC|INCORPORATED|CORP|CORPORATION|LTD|LLP|LIMITED LIABILITY)\b", re.I)

def clean(s):
    s = re.sub(r"[^A-Z0-9 ]", "", str(s or "").upper().replace("&", " AND "))
    s = re.sub(r"\b(LIMITED LIABILITY COMPANY|LLC|L L C|INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LIMITED|LP|LLP|THE)\b", " ", s)
    return " ".join(s.split())

def get(ds, size=50000, **q):
    out, off = [], 0
    while True:
        for t in range(4):
            r = requests.get(f"https://data.ct.gov/resource/{ds}.json", params={**{"$" + k: v for k, v in q.items()}, "$limit": size, "$offset": off}, headers=UA, timeout=240)
            if r.ok: break
            time.sleep(8)
        r.raise_for_status(); j = r.json(); out += j; off += size
        if len(j) < size: return pd.DataFrame(out)

def holders():
    os.makedirs(D, exist_ok=True)
    a = get("gwv2-eswx", where="status='ACTIVE' AND credential not like 'LBD%'", order="credential")
    a = a.assign(src="liquor", lic=a.credential, kind="LIQUOR " + a.credential.str[:3], holder=a.backer, street=a.backer_address, street2=a.permit_address, city=a.backer_city, start=pd.to_datetime(a.effective_date, errors="coerce"), end=pd.to_datetime(a.expire_date, errors="coerce")).drop_duplicates("lic")
    b = get("ngch-56tr", where="active='1' AND type in('BUSINESS','CORPORATION','LIMITED LIABILITY COMPANY','LIMITED LIABILITY PARTNERSHIP','COMPANY','CORPORATION  LTD (LIMITED)')", order="credentialid")
    print(list(b.columns)); nm = b.businessname.where(b.businessname.fillna("") != "", b.name)
    b = b.assign(src="license", lic=b.credentialid, kind=b.credential.str.upper(), holder=nm, street=b.get("address1", ""), street2="", start=pd.to_datetime(b.get("effectivedate"), errors="coerce"), end=pd.to_datetime(b.expirationdate, errors="coerce"))
    c = ["src", "lic", "kind", "holder", "street", "street2", "city", "start", "end", "status"]
    x = pd.concat([a[c], b[[k for k in c if k in b]]], ignore_index=True); x["key"] = x.holder.map(clean); x["corp"] = x.holder.fillna("").str.contains(CORP); x.to_pickle(D + "holders.pkl"); print(len(x), x.corp.mean()); return x

def register(keys):
    P = []
    for r in pd.read_csv(REG, dtype=str, chunksize=200000, keep_default_na=False):
        r["key"] = r["name"].map(clean); P.append(r[r.key.isin(keys)])
    r = pd.concat(P); r.to_pickle(D + "reg.pkl"); return r

def st(s):  # street number and first word
    m = re.match(r"\s*(\d+)[A-Z\-]*\s+(?:[NSEW]\.? |NORTH |SOUTH |EAST |WEST )?([A-Z0-9]+)", str(s or "").upper()); return m and m[1] + " " + m[2]

def count():
    x = pd.read_pickle(D + "holders.pkl"); r = pd.read_pickle(D + "reg.pkl"); now = pd.Timestamp("2026-12-30")
    x = x[x.corp & (x.key != "") & (x.end >= now)]; real = r[~r.status.isin(["Rejected", "Expired Reservation", "Reserved", "Merged", "Converted Out", "Converted", "Cancelled"])]
    act = set(real[real.status.str.startswith("Active")].key); shut = set(real[real.status.isin(SHUT)].key) - act; x = x.assign(m=x.key.isin(act | shut), closed=x.key.isin(shut)); print("in force", len(x), "matched", x.m.sum(), round(x.m.mean(), 3)); x = x[x.m]
    n = real.groupby("key").size(); u = real[real.key.isin(shut)].drop_duplicates("key", keep="last").set_index("key"); one = x.closed & (x.key.map(n) == 1)
    S = x.street.map(st); S2 = x.street2.map(st); R = x.key.map(u.billingstreet).map(st); same = (S.notna() & (S == R)) | (S2.notna() & (S2 == R)); town = x.city.fillna("").str.upper().str.strip() == x.key.map(u.billingcity).fillna("-").str.upper().str.strip()
    x = x.assign(strong=one & (same | town), id=x.key.map(u.id), cstat=x.key.map(u.status), rstreet=x.key.map(u.billingstreet), rcity=x.key.map(u.billingcity)); x.to_pickle(D + "matched.pkl")
    print("CLOSED", x.closed.sum(), round(x.closed.mean(), 4), "strong", x.strong.sum(), round(x.strong.mean(), 4), "firms strong", x[x.strong].key.nunique()); print(x[x.strong].cstat.value_counts().to_dict())
    g = x.groupby("kind").agg(n=("lic", "size"), closed=("closed", "mean"), strong=("strong", "mean"), ns=("strong", "sum")); print(g[g.n >= 200].sort_values("strong", ascending=False).round(4).head(40).to_string()); print(x.groupby("src")[["closed", "strong"]].mean().round(4))

def cuts():
    """product rows out, likely successors out, filing history in"""
    import difflib, collections
    x=pd.read_pickle(D+"matched.pkl"); x=x[(x.src=="license")&~x.kind.str.contains("PESTICIDE PRODUCT|FIRE SAFE|CRANE")]; x.loc[x.cstat=="Withdrawn","strong"]=False
    s=x[x.strong].copy(); print("matched",len(x),"strong",len(s),round(len(s)/len(x),4),"firms",s.key.nunique(),s.cstat.value_counts().to_dict())
    ids=sorted(set(s.id)); F=[]
    for i in range(0,len(ids),40):
        q="account in("+",".join("'%s'"%k for k in ids[i:i+40])+")"; r=requests.get("https://data.ct.gov/resource/ah3s-bes7.json",params={"$where":q,"$limit":50000,"$select":"account,filing_date,type,filing_type,report_year"},headers=UA,timeout=120); r.raise_for_status(); F+=r.json()
    f=pd.DataFrame(F); f.to_pickle(D+"filings.pkl"); print(len(f)); print(f.filing_type.value_counts().head(30).to_dict())
    # successors: active company, same town, first word equal, similar name
    towns=set(s.rcity.str.upper().str.strip())|set(s.city.fillna("").str.upper().str.strip()); A=collections.defaultdict(list)
    fw={k.split()[0] for k in s.key}
    for r in pd.read_csv(REG,dtype=str,chunksize=200000,keep_default_na=False,usecols=["name","status","billingstreet","billingcity","date_registration"]):
        r=r[r.status.str.startswith("Active")]; k=r["name"].map(clean); r=r.assign(key=k); r=r[r.key.str.split().str[0].isin(fw)]
        for t in r.itertuples(): A[t.key.split()[0]].append((t.key,t.billingstreet,t.billingcity.upper().strip(),t.name,t.date_registration))
    def suc(t):
        b=None
        for k,stt,c,n,d in A[t.key.split()[0]]:
            q=difflib.SequenceMatcher(None,k,t.key).ratio(); a=st(stt) is not None and st(stt) in(st(t.street),st(t.street2),st(t.rstreet))
            if (q>=.8 and c in((t.city or "").upper().strip(),(t.rcity or "").upper().strip())) or (a and q>=.5):
                if not b or q>b[0]: b=(q,n,d)
        return b
    s["suc"]=[suc(t) for t in s.itertuples()]; print("with a likely successor",s.suc.notna().sum(),round(s.suc.notna().mean(),3)); s.to_pickle(D+"strong.pkl"); x.to_pickle(D+"clean.pkl")

def dates():
    s=pd.read_pickle(D+"strong.pkl"); x=pd.read_pickle(D+"clean.pkl"); f=pd.read_pickle(D+"filings.pkl"); f["d"]=pd.to_datetime(f.filing_date)
    c=f[f.filing_type.isin(["Certificate of Dissolution/Revocation","Certificate of Dissolution"])].sort_values("d").drop_duplicates("account",keep="last").set_index("account")
    s["cd"]=s.id.map(c.d); s["ct"]=s.id.map(c.filing_type); s["g"]=s.cstat.map({"Forfeited":"state","Revoked":"state","Dissolved":"owner"}); s=s[s.suc.isna()]
    print("after successor cut",len(s),s.key.nunique(),s.g.value_counts().to_dict(),pd.crosstab(s.g,s.ct.fillna("none")).to_dict())
    for g,t in s.groupby("g"):
        k=t[t.cd.notna()&t.start.notna()]; print(g,"dated",len(k),"license period began after closing",(k.start>k.cd).sum(),round((k.start>k.cd).mean(),3)); print("  closing year",k.cd.dt.year.value_counts().sort_index().to_dict()); print("  2026 by month",k[k.cd.dt.year==2026].cd.dt.month.value_counts().sort_index().to_dict()); print("  months closed, median",round(((pd.Timestamp("2026-12-30")-k.cd).dt.days/30.4).median(),1))
        print("  start year",k.start.dt.year.value_counts().sort_index().to_dict())
    a=s[s.g=="state"]; n=x.groupby("kind").size(); q=a.groupby("kind").size(); T=pd.DataFrame({"n":n,"state":q}).fillna(0); T["pct"]=(T.state/T.n*100).round(2); print(T[T.n>=200].sort_values("pct",ascending=False).head(24).to_string()); print("state-closed share",len(a),len(x),round(len(a)/len(x)*100,2)); s.to_pickle(D+"final.pkl")
    LQ=x.kind.str.contains("LIQUOR|BEER|WINE"); print("liquor",a.kind.str.contains("LIQUOR|BEER|WINE").sum(),LQ.sum())

def notices():
    """how long after the notice the state closes a company"""
    f=get("ah3s-bes7",select="account,filing_date,filing_type",where="filing_date>='2025-06-01' AND filing_type in('Notice of Intent to Dissolve/Revoke','Certificate of Dissolution/Revocation','Certificate of Reinstatement','Annual Report')",order="filing_date,account")
    f["d"]=pd.to_datetime(f.filing_date); f.to_pickle(D+"wave.pkl"); print(len(f)); print(pd.crosstab(f.d.dt.strftime("%Y-%m"),f.filing_type).to_string())
    n=f[f.filing_type.str.startswith("Notice")].sort_values("d").drop_duplicates("account",keep="last").set_index("account").d
    c=f[f.filing_type.str.contains("Dissolution/Rev")].sort_values("d").drop_duplicates("account",keep="last").set_index("account").d
    r=f[f.filing_type=="Annual Report"].sort_values("d").drop_duplicates("account",keep="last").set_index("account").d
    T=pd.DataFrame({"n":n}); T["c"]=T.index.map(c); T["r"]=T.index.map(r); T.loc[T.c<T.n,"c"]=pd.NaT; T.loc[T.r<T.n,"r"]=pd.NaT; w=(T.c-T.n).dt.days; print("delay",w.describe().round(1).to_dict(),w.value_counts().head(8).to_dict())
    T["m"]=T.n.dt.strftime("%Y-%m"); print(T.groupby("m").agg(n=("n","size"),closed=("c","count"),report=("r","count")).to_string()); T.to_pickle(D+"notices.pkl")

if __name__ == "__main__":
    if sys.argv[1] == "get": x = holders(); r = register(set(x[x.corp].key) - {""}); print("register rows", len(r))
    else: {"count": count, "cuts": cuts, "dates": dates, "notices": notices}[sys.argv[1]]()
