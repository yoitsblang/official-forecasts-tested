"""F591: Connecticut's data broker list against California's.

get     today's copy of Connecticut's list (license table, type DBR)
match   which Connecticut names stand on California's list, and the near misses to read by hand
"""
import glob, os, re, sys, time
import pandas as pd
import requests

D = 'AUGUR_DATA/databrokers/'
SUFFIX = r'\b(?:inc|incorporated|llc|corp|corporation|co|company|ltd|limited|llp|lp|plc|pty|gmbh|the|us|usa|dba)\b'


def key(x):
    x = re.sub(r'[^a-z0-9 ]', '', re.sub(r"[.,'’]", '', str(x).lower()).replace('&', ' and ').replace('-', ' '))
    return re.sub(r'\s+', '', re.sub(SUFFIX, ' ', x))


def get():
    os.makedirs(D, exist_ok=True); f = D + time.strftime('ct_%Y-%m-%d.csv')
    r = requests.get('https://data.ct.gov/resource/ngch-56tr.csv', params={'$where': "credentialtype='DBR'", '$limit': 5000}, headers={'User-Agent': 'ResearchClient/1.0'}, timeout=120)
    r.raise_for_status(); open(f, 'wb').write(r.content); c = pd.read_csv(f, dtype=str); print(f, len(c), c.status.value_counts().to_dict())


def names(r, a, b):
    out = {key(r[a])}
    if isinstance(r[b], str): out |= {key(x) for x in re.split(r'[,;/]| and ', r[b])}
    out |= {key(x) for x in re.findall(r'\(([^)]+)\)', str(r[a]))}
    return {x for x in out if len(x) > 3 and x not in {'doesnotapply', 'none', 'notapplicable'}}


def match():
    ct = pd.read_csv(sorted(glob.glob(D + 'ct_*.csv'))[-1], dtype=str); ca = pd.read_csv(D + 'ca_registry.csv', dtype=str, encoding='utf8', encoding_errors='replace')
    a, b = ca.columns[1], ca.columns[2]; ca = ca[ca[a].notna()]; K = {}
    for i, r in ca.iterrows():
        for x in names(r, a, b): K.setdefault(x, set()).add(i)
    print('Connecticut', len(ct), ct.status.value_counts().to_dict(), 'California', len(ca), 'distinct names', ca[a].map(key).nunique()); R = []
    for i, r in ct.iterrows():
        h = set().union(*[K.get(x, set()) for x in names(r, 'name', 'dba')]); near = ''
        if not h:
            w = key(' '.join(re.sub(r'[^A-Za-z0-9 ]', ' ', r['name']).split()[:2]))[:12]; v = key(r['name'].split()[0])
            near = ' | '.join(sorted({f'{ca.loc[j, a]} ({ca.loc[j, b]})' for k, s in K.items() if (len(v) > 4 and k.startswith(v)) or k.startswith(w) or (len(k) > 5 and k in key(r["name"])) for j in s}))[:300]
        R.append(dict(ct=r['name'], dba=r.dba, status=r.status, ca=sorted(h), near=near))
    m = pd.DataFrame(R); m.to_pickle(D + 'match.pkl'); print('same name', m.ca.map(len).gt(0).sum(), 'California rows matched', len(set().union(*m.ca.map(set))))
    for r in m[m.ca.map(len) == 0].itertuples(): print('  no:', r.ct, '|', r.dba, '|', r.status, '->', r.near)


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
