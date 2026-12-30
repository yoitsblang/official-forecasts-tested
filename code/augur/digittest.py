"""F567, digit test (failed): the search and its first shuffle. The fair chance test is digitchance.py, the exact due-against-made test digitexact.py; see research/pilotdue/PLAN.md."""
import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np
from augur import pilotdue as p
def fixes(v):
    s=str(int(round(v))); o=set()
    for i in range(len(s)):
        o.add(s[:i]+s[i+1:])
        for d in "0123456789": o.add(s[:i]+d+s[i:])
    for d in "0123456789": o.add(s+d)
    o|={s+"00",s[:-2]}
    return {int(x) for x in o if x and x!=s and int(x)>0}
def scan(a,cols,rng=None):
    out=[]
    for c in cols:
        w=a.pivot_table(index=["authority_name","project_code"],columns="y",values=c,aggfunc="sum")
        for y in range(2018,2024):
            b,v,n=w[y-1],w[y],w[y+1]; k=(b>0)&(n>0)&(v>0)&(np.maximum(b,n)<=1.3*np.minimum(b,n)); m=(b+n)/2
            if rng is not None:   # placebo: the odd value comes from another project
                v=v.copy(); v[k]=rng.permutation(np.array(v[k].values,dtype=float,copy=True))
            k&=((v>3*np.maximum(b,n))|(v<np.minimum(b,n)/3))&(np.maximum(v,m)>=(20 if "jobs" in c or "ftes" in c or "employment" in c else 1000))
            for i in w.index[k]:
                f=[x for x in fixes(v[i]) if abs(x-m[i])<=.1*m[i]]; out.append((c,y,*i,b[i],v[i],n[i],min(f,key=lambda x:abs(x-m[i])) if f else None))
    return pd.DataFrame(out,columns="col y auth code before value after fix".split())
if __name__=="__main__":
    a=p.load(); a=a.rename(columns={"current_of_ftes":"ftes_now","of_ftes_before_ida_status":"ftes_before"})
    for c in ("ftes_now","ftes_before","total_project_amount"): a[c]=pd.to_numeric(a[c],errors="coerce")
    cols=[c for c in a if c.endswith("exemption_amount")]+[r+s for r in p.R for s in("_due","_made")]+["ftes_now","ftes_before","total_project_amount"]
    x=scan(a,cols); g=x[x.fix.notna()]; pd.set_option("display.width",230); pd.set_option("display.max_rows",300); pd.set_option("display.max_colwidth",42)
    print("odd",len(x),"digit slips",len(g)); print(x.groupby("col").agg(odd=("y","size"),slip=("fix","count"))); g=g.assign(shift=(g.value-(g.before+g.after)/2)); money=[c for c in cols if c not in("ftes_now","ftes_before","total_project_amount")]
    gm=g[g.col.isin(money)]; print("money slips",len(gm),"job/size slips",len(g)-len(gm)); print("distinct project-years",gm.groupby(["y","auth","code"]).ngroups)
    ex=[c for c in cols if c.endswith("exemption_amount")]; tot=a.groupby("y")[ex].sum().sum(axis=1); sh=g[g.col.isin(ex)].groupby("y")["shift"].agg(["sum",lambda q:q.abs().sum()]); sh.columns=["net","abs"]; sh["total"]=tot; sh["net%"]=100*sh.net/sh.total; sh["abs%"]=100*sh["abs"]/sh.total; print(sh.round(3))
    r=np.random.default_rng(1); z=[scan(a,cols,r) for _ in range(2)]; print("placebo: odd",[len(q) for q in z],"slips",[int(q.fix.notna().sum()) for q in z])
    x.to_pickle("AUGUR_DATA/noterules/pilot_digits.pkl")
