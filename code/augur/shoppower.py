"""F509: what Connecticut businesses paid outside electricity suppliers, against the utilities' Standard Service. Needs AUGUR_DATA/eia861/sales.parquet (PUDL core_eia861__yearly_sales)."""
import pandas as pd, numpy as np
pd.set_option('display.width',200)
E={2021:(8.391,7.003),2022:(11.484,12.05),2023:(24.172,13.82),2024:(14.714,8.995),2025:(11.19,9.748)}; U={2021:(9.3694,8.0103),2022:(10.6731,10.62),2023:(21.94,14.33),2024:(17.0625,11.9101),2025:(13.57,11.68)}
d=pd.read_parquet("AUGUR_DATA/eia861/sales.parquet"); d['y']=pd.to_datetime(d.report_date).dt.year; c=d[(d.state=='CT')&d.y.isin(E)&(d.data_observed)].copy()
for k in('customers','sales_mwh','sales_revenue'): c[k]=c[k].astype(float).fillna(0)
v=c[c.service_type=='delivery']; w=v.assign(cl=v.utility_name_eia.str.contains('Connecticut Light')).groupby(['y','customer_class','cl'],observed=True).sales_mwh.sum().unstack(); share=w[True]/(w[True]+w[False])
h=.5
Y={(y,k):share.get((y,k),.8)*np.mean(E[y])+(1-share.get((y,k),.8))*np.mean(U[y]) for y in E for k in('commercial','residential')}
e=c[(c.service_type=='energy')&c.customer_class.isin(['commercial','residential'])&(c.sales_mwh>0)].copy(); e['cents']=e.sales_revenue/e.sales_mwh/10; e['yard']=[Y[(y,k)] for y,k in zip(e.y,e.customer_class.astype(str))]; e['extra']=(e.cents-e.yard)*e.sales_mwh*10; e['avg']=e.sales_mwh/e.customers.replace(0,np.nan)
print({k:round(x,2) for k,x in Y.items()}); print(share.round(3).to_dict())
r=e[e.customer_class=='residential'].groupby('y').agg(mwh=('sales_mwh','sum'),rev=('sales_revenue','sum'),extra=('extra','sum')); r['M']=r.extra/1e6; print('HOMES',r.M.round(1).to_dict(),'| counsel 2021 +35.9, 2022 -12.4 (partial), 2023 about -110, 2024 about +10 to 20')
x=e[e.customer_class=='commercial']; x['small']=(x.avg<100)&(x.customers>=100)
for s,g in x.groupby('small'):
    t=g.groupby('y').agg(n=('cents','size'),cust=('customers','sum'),mwh=('sales_mwh','sum'),rev=('sales_revenue','sum'),yard=('yard','first'),extra=('extra','sum'),above=('extra',lambda q:(q>0).sum())); t['cents']=t.rev/t.mwh/10; t['pct']=100*(t.cents/t.yard-1); print('small' if s else 'large'); print(t.round(1))
z=x[(x.customers>=100)&(x.avg<60)]; t=z.groupby('y').agg(n=('cents','size'),cust=('customers','sum'),mwh=('sales_mwh','sum'),rev=('sales_revenue','sum'),yard=('yard','first'),extra=('extra','sum')); t['cents']=t.rev/t.mwh/10; print('below 60 MWh'); print(t.round(1))
q=x[(x.customers>=100)].copy(); q['p']=100*(q.cents/q.yard-1); print(q[q.p>30].sort_values(['y','p'])[['y','utility_name_eia','customers','sales_mwh','cents','yard','extra']].round(1).to_string())
