import sys,subprocess,re,random; sys.path.insert(0,'.')
import pandas as pd, numpy as np; from augur import overbudget as O
pd.set_option('display.width',200)
d,b=O.count(); b['ps']=b.k.str.contains('personalservices')
z=b[['id','c','y','over','under','dif','bud','ps']]; m=z.merge(z[['id','y','over','under','bud']].assign(y=z.y-1),on=['id','y'],suffixes=('','_n')); m['kind']=np.where(m.y%2==0,'same two-year budget','new budget')
print(m[m.over].groupby('kind').over_n.agg(['sum','size','mean'])); print(m[~m.over].groupby('kind').over_n.agg(['sum','size','mean']))
print('no PS'); q=m[m.over&~m.ps]; print(q.groupby('kind').over_n.agg(['sum','size','mean'])); print('two eras'); print(m[m.over].assign(era=m.y>=2019).groupby(['era','kind']).over_n.agg(['sum','size','mean']))
print('under repeats'); print(m[m.under].groupby('kind').under_n.agg(['sum','size','mean']))
# backwards: over_n given, share over the year before
print('back'); print(m[m.over_n].groupby('kind').over.agg(['sum','size','mean']))
# budget raised next year for lines that ran over?
m['rb']=m.bud_n/m.bud-1; print(m[m.over].groupby('kind').rb.median(), m[~m.over].groupby('kind').rb.median())
# agency-level bootstrap
r=np.random.default_rng(1); cs=m.c.unique(); o=m[m.over]; g={c:o[o.c==c] for c in cs}; D=[]
for _ in range(2000):
    x=pd.concat([g[c] for c in r.choice(cs,len(cs))]); t=x.groupby('kind').over_n.mean(); D.append(t.iloc[1]-t.iloc[0])
print('gap 95%',np.percentile(D,[2.5,97.5]).round(3))
x=b[b.c=='MHA53000']; print(x[x.k=='personalservices'].sort_values('y')[['y','bud','act','dif']].to_string()); 
# eye check through another reader
pt={}
def has(book,p,v):
    k=(book,p)
    if k not in pt: pt[k]=subprocess.run(['pdftotext','-layout','-f',str(int(p)),'-l',str(int(p)),O.D+book+'.pdf','-'],capture_output=True,text=True,encoding='utf8',errors='ignore').stdout
    return f'{int(v):,}' in pt[k]
D1=b[b.k.eq('professionalservices')&b.c.eq('MHA53000')]; R=b.sample(40,random_state=5)
for nm,X in (('doctors',D1),('random',R)):
    ok=[(has(O.BUD[r.y][0],r.pb,r.bud),has(O.ACT[r.y][0],r.pa,r.act)) for r in X.itertuples()]; print(nm,len(ok),'budget seen',sum(a for a,_ in ok),'actual seen',sum(c for _,c in ok))
print(D1.sort_values('y')[['y','bud','act','dif','pb','pa']].to_string(), D1.bud.sum(), D1.act.sum())
