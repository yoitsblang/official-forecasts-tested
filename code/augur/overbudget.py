"""F454: Connecticut's General Fund budget by account against real spending, from the budget books of the legislature's budget office.
read: python -I augur/overbudget.py read   (needs pymupdf)   count: python augur/overbudget.py count"""
import sys, re, json, collections, difflib
D = 'AUGUR_DATA/overbudget/'
NC = {'2014BB-20130926': 6, '2015BB-20141015': 6, '2016BB-20151007': 6, '2018BB-20180214': 7, '2019BB-20180920': 7, '2020BB-20191022': 7, '2021BB-20210927': 7, '2022BB-20220809': 7, '2023BB-20231005': 7, '2025BB-20250827': 7, '2026BB-20260731': 7}
BUD = {2014: ('2014BB-20130926', 4), 2015: ('2015BB-20141015', 4), 2016: ('2016BB-20151007', 4), 2017: ('2018BB-20180214', 2), 2018: ('2018BB-20180214', 5), 2019: ('2019BB-20180920', 5), 2020: ('2020BB-20191022', 5), 2021: ('2020BB-20191022', 6), 2022: ('2021BB-20210927', 5), 2023: ('2022BB-20220809', 5), 2024: ('2023BB-20231005', 5), 2025: ('2023BB-20231005', 6)}
ACT = {2014: ('2016BB-20151007', 0), 2015: ('2018BB-20180214', 0), 2016: ('2019BB-20180920', 0), 2017: ('2020BB-20191022', 0), 2018: ('2020BB-20191022', 1), 2019: ('2021BB-20210927', 0), 2020: ('2022BB-20220809', 0), 2021: ('2023BB-20231005', 0), 2022: ('2023BB-20231005', 1), 2023: ('2025BB-20250827', 0), 2024: ('2026BB-20260731', 0), 2025: ('2026BB-20260731', 1)}
HEAD = re.compile(r'^(Other Current Expenses|Other Than Payments to Local Governments|Grant Payments to Local Governments|Grant Payments - |Account|Fund|FY |Actual|Governor|Legislative|Estimated|Appropriation|Budget Summary|\d+$|General Fund$)|continued', re.I)
NUM = re.compile(r'^\(?-?[\d,]+\)?$|^-$')
val = lambda s: 0 if s == '-' else (-1 if s.startswith('(') or s.startswith('-') else 1) * int(re.sub(r'\D', '', s))
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().replace('&', 'and'))
def read():
    import fitz
    out = {}
    for b, n in NC.items():
        d = fitz.open(D + b + '.pdf'); L = []
        for i, p in enumerate(d):
            rows = []
            for w in sorted(p.get_text('words'), key=lambda w: (w[1] + w[3]) / 2):
                y = (w[1] + w[3]) / 2
                if rows and y - rows[-1][0] < 3.2: rows[-1][1].append((w[0], w[4]))
                else: rows.append([y, [(w[0], w[4])]])
            L += [(i + 1, [t for x, t in sorted(r[1])]) for r in rows]
        code = None; on = False; T = {}; cur = []
        for pg, t in L:
            s = ' '.join(t); m = re.fullmatch(r'[A-Z]{2,4}\d{5}', s.strip())
            if m: code = m[0]; continue
            if s.startswith('Budget Summary'): on, cur = True, []; continue
            if not on: continue
            k = len(t)
            while k and NUM.match(t[k - 1]) and len(t) - k < n: k -= 1
            v = [val(x) for x in t[k:]]; name = ' '.join(t[:k])
            if re.match(r'Agency Total - General Fund', name) and len(v) == n:
                if code and code not in T: T[code] = dict(page=pg, total=v, rows=cur)
                on = False; continue
            if re.match(r'(Agency (Grand )?Total|Total - )', name): on = False; continue
            if re.match(r'(Additional Funds Available|Position Summary|Permanent Full)', name): on = False; continue
            cur.append((pg, name, v if len(v) == n else None))
        R = {}
        for c, x in T.items():
            r = []
            for j, (pg, name, v) in enumerate(x['rows']):
                if v is None: continue
                a = x['rows'][j - 1] if j else None; z = x['rows'][j + 1] if j + 1 < len(x['rows']) else None
                pre = a[1] if a and a[2] is None and a[1] and not HEAD.search(a[1]) else ''; post = z[1] if z and z[2] is None and z[1] and not HEAD.search(z[1]) else ''
                r.append(dict(p=pg, name=name, pre=pre, post=post, v=v))
            R[c] = dict(page=x['page'], total=x['total'], rows=r, ok=[sum(q['v'][i] for q in r) == x['total'][i] for i in range(n)])
        out[b] = R; bad = {c: [sum(q['v'][i] for q in x['rows']) - x['total'][i] for i in range(n)] for c, x in R.items() if not all(x['ok'])}
        print(b, 'agencies', len(R), 'accounts', sum(len(x['rows']) for x in R.values()), 'GF total', [round(sum(x['total'][i] for x in R.values()) / 1e6) for i in range(n)], 'not adding up', {c: v for c, v in list(bad.items())[:12]}, len(bad))
    json.dump(out, open(D + 'tables.json', 'w'))
def match():
    T = json.load(open(D + 'tables.json')); voc = collections.defaultdict(collections.Counter)
    for b, R in T.items():
        for c, x in R.items():
            for r in x['rows']: voc[c][norm(r['name'])] += 1
    def key(b, c, r):   # own name, or the joined name when that exists in another book
        o = norm(r['name']); alt = [norm(r['pre'] + ' ' + r['name']), norm(r['name'] + ' ' + r['post']), norm(r['pre'] + ' ' + r['name'] + ' ' + r['post'])]
        other = lambda k: any(norm(q['name']) == k for bb, R in T.items() if bb != b and c in R for q in R[c]['rows'])
        for k in alt:
            if k != o and other(k): return k
        if not r['name'] and (r['pre'] or r['post']): return norm(r['pre'] + ' ' + r['post'])
        return o
    def names(r): return [x for x in {norm(r['name']), norm(r['pre'] + ' ' + r['name']), norm(r['name'] + ' ' + r['post']), norm(r['pre'] + ' ' + r['name'] + ' ' + r['post']), norm(r['pre'] + ' ' + r['post'])} if x]
    SKIP = re.compile('nonfunctionalchange|gaapadjust|changetoaccruals')
    def col(src, y):
        b, i = src[y]; o = {}
        for c, x in T[b].items():
            for r in x['rows']:
                if any(SKIP.search(q) for q in names(r)): continue
                k = (c, key(b, c, r)); a = o.get(k); o[k] = dict(v=r['v'][i] + (a['v'] if a else 0), p=r['p'], names=names(r) + (a['names'] if a else []), name=' '.join(w for w in (r['name'] or r['pre'] + ' ' + r['post']).split()))
        return o
    def like(x, z):
        best = 0
        for p in x['names']:
            for q in z['names']:
                if p == q: return 1
                if min(len(p), len(q)) >= 12 and (p.startswith(q) or q.startswith(p) or p.endswith(q) or q.endswith(p)): best = max(best, .95)
                elif min(len(p), len(q)) >= 12: best = max(best, difflib.SequenceMatcher(None, p, q).ratio())
        return best
    rows = []; canon = {}
    for y in BUD:
        B, A = col(BUD, y), col(ACT, y); pair = [(k, k) for k in B if k in A]; ub = [k for k in B if k not in A and B[k]['v']]; ua = [k for k in A if k not in B and A[k]['v']]
        S = sorted(((like(B[p], A[q]), p, q) for p in ub for q in ua if p[0] == q[0]), reverse=True); done = set()
        for sc, p, q in S:
            if sc >= .88 and p not in done and ('a', q) not in done: done |= {p, ('a', q)}; pair.append((p, q))
        for p, q in pair + [(p, None) for p in ub if p not in done] + [(None, q) for q in ua if ('a', q) not in done]:
            k = p or q; r = B.get(p) or A[q]
            rows.append(dict(kk=[x[1] for x in (p, q) if x], y=y, c=k[0], k=max((x for x in (p, q) if x), key=lambda x: len(x[1]))[1], name=r['name'], names=(B[p]['names'] if p else []) + (A[q]['names'] if q else []), bud=B[p]['v'] if p else None, act=A[q]['v'] if q else None, pb=B[p]['p'] if p else None, pa=A[q]['p'] if q else None))
    # one identity per account over the years: same resolved name; then near-same names, but never two that stand in the same year
    yrs = collections.defaultdict(set); par = {}
    for r in rows:
        r['q'] = {(r['c'], x) for x in r.pop('kk')}
        for q in r['q']: yrs[q].add(r['y']); par.setdefault(q, q)
    def root(q):
        while par[q] != q: q = par[q]
        return q
    def join(a, b, force=False):
        a, b = root(a), root(b)
        if a != b and (force or not yrs[a] & yrs[b]): par[b] = a; yrs[a] |= yrs[b]
    for r in rows:
        q = sorted(r['q']); [join(q[0], z, True) for z in q[1:]]
    byc = collections.defaultdict(list)
    for q in par: byc[q[0]].append(q)
    S = []
    for c, L in byc.items():
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                x, z = a[1], b[1]
                if min(len(x), len(z)) < 12: continue
                f = .95 if x.startswith(z) or z.startswith(x) or x.endswith(z) or z.endswith(x) else difflib.SequenceMatcher(None, x, z).ratio()
                if f >= .9: S.append((f, a, b))
    for f, a, b in sorted(S, reverse=True): join(a, b)
    num = {}
    for r in rows: r['id'] = num.setdefault(root(next(iter(r.pop('q')))), len(num) + 1); r.pop('names')
    return rows
def count():
    import pandas as pd
    d = pd.DataFrame(match()); d.to_parquet(D + 'pairs.parquet'); m = d.dropna(subset=['bud', 'act'])
    print('pairs', len(m), 'unmatched budget $m by year', (d[d.act.isna()].groupby('y').bud.sum() / 1e6).round().to_dict(), 'unmatched actual', (d[d.bud.isna()].groupby('y').act.sum() / 1e6).round().to_dict())
    d['dif'] = d.act - d.bud; big = d[(d.bud > 0) & d.act.notna()].copy(); big['over'] = (big.dif > .02 * big.bud) & (big.dif > 250000); big['under'] = (-big.dif > .02 * big.bud) & (-big.dif > 250000)
    return d, big
if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
