import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np
from augur.digittest import fixes
x=pd.read_pickle("AUGUR_DATA/noterules/pilot_digits.pkl")
x["m"]=(x.before+x.after)/2; x["ratio"]=x.value/x.m; x["same"]=(x.before.round()==x.after.round())
def best(v,m):
    if v<1: return 9.
    f=fixes(v); return min((abs(q-m)/m for q in f),default=9.)
x["d"]=[best(v,m) for v,m in zip(x.value,x.m)]
# one row per project-year-value: due and made (or two exemptions) with the same number are one typing
u=x.drop_duplicates(["y","auth","code","value"]).reset_index(drop=True)
print("odd",len(x),"distinct",len(u))
r=np.random.default_rng(7); N=400; T=(.10,.05,.03,.02,.01,.005)
job=u.col.isin(["ftes_now","ftes_before"])
for name,w in (("money",u[~job]),("jobs",u[job])):
    w=w.reset_index(drop=True); lg=np.log10(w.m.values); real=[(w.d<=t).sum() for t in T]; P=np.zeros((N,len(T)))
    for k in range(N):
        # same middle, ratio borrowed from another odd row on the same side (high/low) and of similar size
        d=np.empty(len(w))
        for i in range(len(w)):
            side=((w.ratio.values>1)==(w.ratio.values[i]>1)); c=np.where(side&(np.abs(lg-lg[i])<.5)&(np.arange(len(w))!=i))[0]
            if len(c)==0: c=np.where(side)[0]
            d[i]=best(w.m.values[i]*w.ratio.values[r.choice(c)]*np.exp(r.normal(0,.03)),w.m.values[i])
        P[k]=[(d<=t).sum() for t in T]
    print(name,"n",len(w))
    for t,a,p in zip(T,real,P.T): print(f"  within {t:.1%}: real {a:3d}  chance mean {p.mean():5.1f}  95% {np.quantile(p,.95):4.0f}  p={(1+(p>=a).sum())/(N+1):.3f}")
u.to_pickle("AUGUR_DATA/noterules/pilot_digits_u.pkl")
pd.set_option("display.width",220); pd.set_option("display.max_colwidth",38)
print(u[u.d<=.01].sort_values("d")[["col","y","auth","code","before","value","after","d"]].to_string(index=False))
