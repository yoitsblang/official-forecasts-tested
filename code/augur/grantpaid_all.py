import sys;sys.path.insert(0,'.')
import pandas as pd,numpy as np,itertools,re
from augur import grantpaid as G
t,p,names=G.load()
L={'ADDITIONAL VETS':['Prop Tax Relief For Veterans'],'COLLEGES & HOSPITALS PILOT':['Reimb Twns-Priv Tax-Exmpt Prop'],'DISTRESSED':['Distressed Municipalities'],'MASHANTUCKET PEQUOT &  MOHEGAN':['Grants To Towns'],'MUNICIPAL TRANSITION (MOTOR VEHICLE)':['Motor Vehicle Tax Grants','Municipal Transition'],'STATE-OWNED PILOT':['Reimbrs Twns-Tx Los On St Prop'],'SUPPLEMENTAL REVENUE SHARING':['Supplemental Revenue Sharing'],'TIERED PILOT':['Tiered PILOT','MRSA- Tiered PILOT'],'TOTALLY DISABLED':['Reimbrs Prop Tx-Disabil Exmptn']}
p=p[p.t.notna()];own={'WEST HAVEN':r'ALLINGTOWN|WEST SHORE|FIRST CENTER|WEST HAVEN','WINDHAM':'WINDHAM|WILLIMANTIC','NORWICH':'NORWICH|TAFTVILLE','MIDDLETOWN':'MIDDLETOWN|WESTFIELD|SOUTH FIRE'}
rows=[]
for (g,y),x in t[t.fy.between(2020,2026)].groupby(['grant_name','fy']):
    if g not in L: print('skip',g,y,len(x),round(x.v.sum()));continue
    main=x[x.t.isin(names)].groupby('t').v.sum();dist=x[~x.t.isin(names)&(x.v>0)];yy=2025 if g.startswith('SUPPL') and y==2024 else y
    if g.startswith('SUPPL') and y==2024: continue
    q=p[p.fiscal_year.eq(yy)&p.department.isin(L[g])].groupby('t').s.sum()
    for a in sorted(set(main[main>0].index)|set(q.index)):
        f,pd_=main.get(a,0.),q.get(a,0.);gap=pd_-f;why='same' if abs(gap)<=1 else None
        if not why:
            d=dist[dist.t.str.contains(own.get(a,re.escape(a)))].v.tolist()
            if any(abs(sum(c)-gap)<=2 for r in range(1,min(len(d),9)+1) for c in itertools.combinations(d,r)): why='district'
        if not why:
            z=p[p.t.eq(a)&p.fiscal_year.isin([y,y+1])&~p.department.isin(L[g])]
            if (abs(z.s+gap)<=1).any(): why='other label: '+z[abs(z.s+gap)<=1].department.iloc[0]
        rows.append((g,y,a,f,pd_,gap,why))
r=pd.DataFrame(rows,columns='grant fy town file paid gap why'.split());r['why']=r.why.fillna('open')
print(r.groupby([r.why.str[:11]]).agg(n=('gap','size'),listed=('file','sum'),paid=('paid','sum')).round(0).to_string());print(r[r.why.eq('open')].groupby(['grant','fy']).agg(n=('gap','size'),gap=('gap',lambda z:z.abs().sum()/2)).round(0).to_string())
k=r[r.why.eq('open')&~((r.grant.eq('ADDITIONAL VETS')&r.fy.eq(2024))|(r.grant.str.contains('PEQUOT')&r.fy.between(2020,2023))|r.grant.eq('STATE-OWNED PILOT'))];print(k.round().to_string());print(r[r.why.str.startswith('other')].to_string())
r.to_pickle(G.D+'final.pkl')
