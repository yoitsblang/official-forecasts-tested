"""F644, second test: the same districts in the federal school statistics (Common Core of Data).  python -m augur.lunchline_federal"""
import numpy as np, pandas as pd
from augur.lunchline import *
L="AUGUR_DATA/lunchline/"; e=pd.read_csv(L+"ent.csv",dtype=str); e=e[e.entity_type=="School District"]; print("districts with code",e.nces_public_district_code.notna().mean(), e.nces_public_state_code.dropna().head(3).tolist(), e.nces_public_district_code.dropna().head(3).tolist())
e["leaid"]=e.nces_public_state_code.str.zfill(2)+e.nces_public_district_code.str.zfill(5); 
import re
def nm(x):
    t=" "+re.sub(r"[^a-z0-9 ]"," ",str(x).lower().replace("'",""))+" "; t=re.sub(r"\b(school|schools|district|dist|sch|sd|isd|usd|cusd|public|the|of|community|comm|unified|independent|consolidated|cons|city|county|co|board|education|bd|ed|area|local|central|csd|regional|reg|no|number|unit|elementary|elem|high|union|township|twp|system|corp|corporation|inc|department|dept|r|c|cisd|ufsd|exempted|village|parish|joint|jt|s|d)\b"," ",t); t=re.sub(r"\b0+(\d)",r"\1",t); return " ".join(sorted(t.split()))
v=pd.read_csv(L+"lea.csv",dtype=str); v["k"]=v.NAME.map(nm)+"|"+v.STATE; e["k"]=e.entity_name.map(nm)+"|"+e.physical_state; code=e[e.leaid.str.len()==7]; w=e[e.leaid.isna()|(e.leaid.str.len()!=7)].drop(columns="leaid").merge(v[["k","LEAID"]],on="k").rename(columns={"LEAID":"leaid"}); print("by code",len(code),"by name pairs",len(w)); chk=code.merge(v[["k","LEAID"]],on="k"); print("name match right where the code is known:",round((chk.leaid==chk.LEAID).mean(),3),len(chk)); e=pd.concat([code,w])[["entity_number","leaid"]].drop_duplicates()
a=load(2018,2024); a=a[(a.t=="School District")&(a.full_time_students>=200)].merge(e,left_on="epc_organization_id",right_on="entity_number"); R=[]
for y,f in ((2018,"1718"),(2019,"1819"),(2022,"2122"),(2024,"2324")):
    n=pd.read_csv(L+f"nces{f}.csv",dtype={"LEAID":str}); n["LEAID"]=n.LEAID.str.zfill(7)
    for c in ("TOTFRL","MEMBER"): n[c]=pd.to_numeric(n[c],errors="coerce"); 
    n["ok"]=(n.TOTFRL>=0)&(n.MEMBER>0); g=n[n.MEMBER>0].groupby("LEAID").agg(ok=("ok","mean"),mem=("MEMBER","sum")); h=n[n.ok].groupby("LEAID").agg(frl=("TOTFRL","sum"),m2=("MEMBER","sum")); g=g.join(h); g=g[(g.ok>.95)&(g.frl>0)]; g["fs"]=g.frl/g.m2
    q=a[a.y==y].merge(g.reset_index(),left_on="leaid",right_on="LEAID"); q["dm"]=(np.log(q.full_time_students/q.mem)).abs(); q=q[q.dm<.2].sort_values("dm").drop_duplicates("epc_organization_id"); R.append(q); print(y,"form districts",(a.y==y).sum(),"matched",len(q),"corr",round(np.corrcoef(q.share,q.fs)[0,1],3),"middle gap points",round(((q.share-q.fs)*100).median(),1),"within 2 points",round(((q.share-q.fs).abs()<=.02).mean(),2))
d=pd.concat(R); d["fb"]=np.floor(d.fs*100+.5+1e-9)
for u in ("Urban","Rural"):
    q=d[d.is_urban==u]
    for nm,c in (("form",q.b),("federal count",q.fb)):
        h=c.value_counts(); z=line(h,50); print(u,nm,"47-53:",h.reindex(range(46,55)).fillna(0).astype(int).tolist(),"below %d/%d above %d/%d ratio %.2f"%(z[0],round(z[1]),z[2],round(z[3]),z[2]/z[0]), "| 35:",[round(x) for x in line(h,35)],"| 75:",[round(x) for x in line(h,75)])
# where do those on 50-51 on the form stand in the federal count, against those at 46-47, 54-55
for u in ("Urban","Rural"):
    q=d[d.is_urban==u].copy(); q["gap"]=(q.share-q.fs)*100
    print(u,{k:(int(q.b.isin([k,k+1]).sum()),"form higher by >1 pt: %.0f%%"%(100*(q[q.b.isin([k,k+1])].gap>1).mean()),"lower: %.0f%%"%(100*(q[q.b.isin([k,k+1])].gap<-1).mean())) for k in (42,44,46,48,50,52,54,56)})
    x=q[q.fb.isin([47,48,49])]; y=q[q.fb.isin([42,43,44])]; z=q[q.fb.isin([57,58,59])]; print("   federal 47-49, form says 50+: %.0f%% of %d"%(100*(x.b>=50).mean(),len(x)),"| federal 42-44, form 3 points higher or more, 45+: %.0f%% of %d"%(100*(y.b>=45).mean(),len(y)),"| federal 57-59, form 60+: %.0f%% of %d"%(100*(z.b>=60).mean(),len(z)), "| federal 50-52, form under 50: %.0f%%"%(100*(q[q.fb.isin([50,51,52])].b<50).mean()),"| federal 45-47, form under 45: %.0f%%"%(100*(q[q.fb.isin([45,46,47])].b<45).mean()),"| federal 60-62, form under 60: %.0f%%"%(100*(q[q.fb.isin([60,61,62])].b<60).mean()))
d[["epc_organization_id","y","is_urban","share","fs","b","fb"]].to_parquet(L+"matched.parquet")
