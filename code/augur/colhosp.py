"""F458: does what the state pays towns for private colleges and hospitals fit the property in the towns own files?
Payment = share x tax rate x (45% of state property + 77% of college and hospital property). Solves for the last part, fiscal 2025 to 2027.
Real estate rate only: Stamford and Norwalk have a rate per district (the town-wide row is for other property)."""
import sys; sys.path.insert(0,'.')
from augur import stateland as s
import pandas as pd, numpy as np
pd.set_option("display.width",260); pd.set_option("display.max_rows",300)
ch=pd.read_pickle("AUGUR_DATA/ctspace/ch.pkl")  # made by the first part of the study
yes=r"YALE|FAIRFIELD UNIV|SACRED HEART UNIV|GOODWIN|UNIV.* OF HARTFORD|CONNECTICUT COLLEGE|TRINITY COLLEGE|UNIVERSITY OF NEW HAVEN|QUINNIPIAC|SAINT JOSEPH|MITCHELL COLL|ALBERTUS|WESLEYAN|UNIVERSITY OF BRIDGEPORT|HOLY APOSTLES|HARTFORD SEMINARY|HARTFORD INTERNATIONAL|RENSSELAER|HOSPITAL|MIDSTATE MED|DAY KIMBALL|HARTFORD HEALTHCARE|INSTITUTE OF LIVING|MIDDLESEX HEALTH|STAMFORD HEALTH|NUVANCE|LAWRENCE . MEM|GAYLORD H|GAYLORD F|ST FRANCIS HOSP|ST\.? VINCENT|MASONIC"
no=r"VETERAN|STATE OF|LLC|HOSPITALITY|ACRES|TOWNE|VETERINAR|MENTAL|LESSEE|GEER|CHURCH|TEMPLE|LODGE|CLUB"
words=["UNIVERSITY","COLLEGE","HOSPITAL","HEALTH","YALE","SEMINARY","MIDSTATE","NUVANCE","QUINNIPIAC","WESLEYAN","INSTITUTE OF LIV","MASONIC","ST VINCENT","ST. VINCENT","GAYLORD","HOLY APOSTLES","ALBERTUS","SAINT FRANCIS","ST FRANCIS"]
w=" or ".join(f"upper(owner) like '%{a}%'" for a in words); st="upper(owner) like '%STATE OF CONN%' or upper(owner) like '%CONNECTICUT STATE%' or upper(owner) like '%CONN STATE%' or upper(owner) like '%UNIVERSITY OF CONN%' or upper(owner) like '%STATE OF CT%'"
H,T={},{}
for i,y in (("pqrn-qghw",2024),("rny9-6ak2",2025),("ibe8-9i3q",2026)):
    c=s.get(i,select="pid,link,property_city,location,owner,assessed_total",where=w,limit=60000) if i!="ibe8-9i3q" else s.get(i,select="pid,property_city,location,owner,assessed_total",where=w,limit=60000)
    c["O"]=c.owner.str.upper(); c=c[c.O.str.contains(yes)&~c.O.str.contains(no)].drop_duplicates(["property_city","pid","location","assessed_total"]); c["k"]=c.property_city.str.lower().str.strip(); c["a"]=pd.to_numeric(c.assessed_total).fillna(0); H[y]=c.groupby("k").a.sum()/1e6
    g=s.get(i,select="pid,property_city,location,owner,assessed_total",where=st,limit=60000).drop_duplicates(["property_city","pid","location","assessed_total"]); g["k"]=g.property_city.str.lower().str.strip(); g["a"]=pd.to_numeric(g.assessed_total).fillna(0); T[y]=g.groupby("k").a.sum()/1e6
h=pd.DataFrame(H).add_prefix("H"); t=pd.DataFrame(T).add_prefix("T")
p=s.get("sdcm-adr4",select="grantee,fiscal_year,tiered_pilot",limit=2000); p["v"]=pd.to_numeric(p.tiered_pilot); p["k"]=p.grantee.str.lower().str.strip(); P=p.pivot_table(index="k",columns="fiscal_year",values="v")
a=s.get("emyx-j53e",where="fiscal_year in('2024','2025','2026')",limit=5000); a=a[a.service_district_code==a.town_code]; a["r"]=pd.to_numeric(a.mill_rate_real_personal.fillna(a.mill_rate)); a["k"]=a.municipality.str.lower().str.strip(); R=a.pivot_table(index="k",columns="fiscal_year",values="r")
R.loc["norwalk"]=[25.1611,23.5914,23.9459]; R.loc["stamford"]=[27.17,23.36,23.92]  # the state seems to have used the town-wide 27.17 for fiscal 2025
d=ch[["st","ch21"]].join(h).join(t); out=[]
for k in d.index:
    if k not in P.index or k not in R.index: continue
    r=dict(k=k,ch21=round(d.ch21[k]/1e6,2))
    for sh in (.33,.43,.53):
        for fy,gl,ry in ((2025,2024,"2024"),(2026,2024,"2025"),(2027,2025,"2026")):
            f=1 if fy==2025 else (d[f"T{gl}"][k]/d["T2024"][k] if d["T2024"][k]>0 else 1); 
            r[f"{int(sh*100)}_{fy-2000}"]=round((P.loc[k,str(fy)]/sh-d.st[k]*f*R.loc[k,ry]/1000)/(.77*R.loc[k,ry]/1000)/1e6,1)
    r.update({c:round(d[c][k],1) for c in ("H2024","H2025","H2026")}); out.append(r)
o=pd.DataFrame(out).sort_values("ch21",ascending=False); print(o.to_string(index=False)); o.to_pickle("AUGUR_DATA/ctspace/ch3y.pkl")
