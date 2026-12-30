import sys; sys.path.insert(0,'.')
import pandas as pd, numpy as np
from augur.digittest import fixes
from augur import pilotdue as p
a=p.load(); n=0; tested=0; out=[]
for r in p.R:
    d=a[r+"_due"].round(); m=a[r+"_made"].round(); k=(d>0)&(m>0)&((d-m).abs()>1)&(np.maximum(d,m)>=1000); tested+=k.sum()
    for i in a.index[k]:
        if int(m[i]) in fixes(d[i]) or int(d[i]) in fixes(m[i]): out.append((a.y[i],a.authority_name[i][:34],a.project_code[i],r,d[i],m[i]))
o=pd.DataFrame(out,columns="y auth code to due made".split()); pd.set_option("display.width",200)
print("cells where due and made differ",tested,"exact one-digit",len(o)); print(o.sort_values("due",ascending=False).to_string(index=False))
# chance: same due, made taken from other differing cells scaled to the same ratio with random digits
r=np.random.default_rng(3); c=0; B=200
D=[];Q=[]
for q in p.R:
    d=a[q+"_due"].round(); m=a[q+"_made"].round(); k=(d>0)&(m>0)&((d-m).abs()>1)&(np.maximum(d,m)>=1000); D+=list(d[k]); Q+=list((m/d)[k])
D=np.array(D);Q=np.array(Q); hits=[]
for b in range(B):
    mm=np.round(D*Q*np.exp(r.normal(0,.03,len(D)))); hits.append(sum(int(x) in fixes(y) or int(y) in fixes(max(x,1)) for x,y in zip(mm,D)))
print("chance mean",np.mean(hits),"max",max(hits))
