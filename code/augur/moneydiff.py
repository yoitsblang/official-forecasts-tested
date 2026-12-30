"""F586: dollar amounts and percentages that changed between two editions of Connecticut's General Statutes and in the public acts of 2026.

find    every changed amount, with the words around it
"""
import glob, gzip, os, re, sys
import pandas as pd
from augur import deadlaw, deadlinediff as T

D = 'AUGUR_DATA/moneydiff/'
BIG = dict(hundred=100, thousand=1000, million=1000000, billion=1000000000)


def clean(w): return w.strip('.,;:()"“”').lower()


def value(w):
    """words such as 'two hundred fifty thousand' -> 250000; None if it isn't a number"""
    tot = cur = 0; seen = False; part = 0.
    t = re.sub(r'(?i)\b([a-z]+(?:-[a-z]+)?)[- ]hundredths\b', lambda m: str((value([m[1]]) or 0) / 100), ' '.join(w)); t = re.sub(r'(?i)\bone[- ](half|quarter)\b', r'\1', t)
    for x in t.replace('-', ' ').split():
        x = clean(x)
        if re.fullmatch(r'\$?[\d,]+(\.\d+)?', x): cur += float(x.strip('$').replace(',', '')); seen = True
        elif x in T.ONE: cur += T.ONE[x]; seen = True
        elif x in T.TEN: cur += T.TEN[x]; seen = True
        elif x in ('hundred',): cur = (cur or 1) * 100; seen = True
        elif x in BIG: tot += (cur or 1) * BIG[x]; cur = 0; seen = True
        elif x == 'half': part = .5; seen = True
        elif x == 'quarter': part = .25; seen = True
        elif x == 'quarters': part = .75; cur = max(0, cur - 3); seen = True
        elif x == 'tenths': part = cur / 10; cur = 0
        elif x in ('and', 'one-half', 'of'): pass
        else: return None
    return tot + cur + part if seen else None


def spans(w):
    """[(first word, last word, amount, '', 'dollar' or 'percent')]; walks back from each 'dollars' or 'per cent'"""
    out = []
    for i, x in enumerate(w):
        c = clean(x); unit = 'dollar' if c in ('dollars', 'dollar') else 'percent' if c == 'percent' or (c == 'cent' and i and clean(w[i - 1]) == 'per') else 'cents' if c == 'cents' else None
        if not unit: continue
        e = i - 1 if c == 'cent' and unit == 'percent' else i; best = None
        for s in range(e - 1, max(-1, e - 12), -1):
            if re.search(r'[,;:]$', w[s]) and s != e - 1 or w[s] in '[]': break
            if clean(w[s]) in ('and', 'of'): continue
            v = value(w[s:e])
            if v is None: break
            best = (s, i, v, '', unit)
        if best: out.append(best)
    return out


def find():
    os.makedirs(D, exist_ok=True); T.spans = spans; R = []; base = {}      # the same comparison as for time limits, with amounts in place of days
    num = T.num; T.num = lambda w: value([w]) if clean(w) not in ('and', 'of') else None
    for kind in ('pub', 'sup'):
        for f in sorted(glob.glob(f'{deadlaw.D}{kind}/chap_*.gz') + glob.glob(f'{deadlaw.D}{kind}/art_*.gz')):
            for r in deadlaw.split(gzip.open(f, 'rt', encoding='utf8').read()):
                if r['k'] != 'live' or r['rng'] or not r['nums']: continue
                if kind == 'pub': base[r['nums'][0]] = r['law']; continue
                old = base.get(r['nums'][0])
                if old is None or old == r['law']: continue
                for s, t, a, b in T.compare(old, r['law']): R.append(dict(src='2025', sec=r['nums'][0], head=r['head'], v0=s[2], u0=s[4], v1=t[2], u1=t[4], a=a, b=b, his=r['his'][-500:]))
    k = len(R); print('changes of 2025', k, flush=True)
    for n, sec, s, t, x in T.acts(): R.append(dict(src=f'26-{n} s.{sec}', sec='', head='', v0=s[2], u0=s[4], v1=t[2], u1=t[4], a=x, b='', his=''))
    T.num = num; d = pd.DataFrame(R); d.to_pickle(D + 'hits.pkl'); print('changes of 2026', len(d) - k)


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
