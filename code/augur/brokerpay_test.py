import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from augur import brokerpay as B
def run(y0):
    p=B.year(y0); k=["plan","boxes"]; p=p[~p.duplicated(k,keep=False)][k+["rate","p90"]].rename(columns=dict(rate="r0",p90="q0"))
    a,b,m=B.pair(y0+1); m=m.merge(p,on=k); h=m[(m.r0>m.q0)&m.named&(m.rate>0)]; r=h.rate2/h.rate; d=h.pay2/h.pay; rng=np.random.default_rng(1)
    print("\nhigh in",y0,", change",y0+1,"to",y0+2,"n",len(h))
    G={}
    for c in (0,1):
        for i in (0,1):
            w=(h.change==bool(c))&(h.carrier==bool(i)); G[c,i]=r[w].values; print("broker",["kept","changed"][c],"insurer",["kept","changed"][i],"n",w.sum(),"rate",round(r[w].median(),3),"dollars",round(d[w].median(),3),"share falling >10%",round((r[w]<.9).mean(),3),"rising >10%",round((r[w]>1.1).mean(),3))
    for n,(x,z) in dict(both_vs_insurer=((1,1),(0,1)),broker_vs_none=((1,0),(0,0)),insurer_vs_none=((0,1),(0,0))).items():
        s=[np.median(rng.choice(G[x],len(G[x])))/np.median(rng.choice(G[z],len(G[z]))) for _ in range(2000)]; print(n,round(np.median(G[x])/np.median(G[z]),3),np.round(np.quantile(s,[.025,.975]),3))
run(2021); run(2022)
