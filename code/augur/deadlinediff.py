"""F584: time limits that changed between two editions of Connecticut's General Statutes and in the public acts of 2026.

find    every changed number or unit of days, weeks, hours, months or years, with the words around it
"""
import difflib, glob, gzip, os, re, sys
import pandas as pd
from augur import deadlaw, lawdates, rewritten

D = 'AUGUR_DATA/deadlinediff/'
ONE = dict(zip('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(), range(1, 20)))
TEN = dict(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(), range(20, 100, 10)))
UNIT = dict(hour=1 / 24, day=1, week=7, month=30.4, year=365)
KIND = {'calendar', 'business', 'working', 'school', 'consecutive', 'full', 'legislative'}


def num(w):
    """a number word such as forty-five, one-hundred-twenty or 45; None if it isn't one"""
    w = w.strip('.,;:()"').lower()
    if re.fullmatch(r'\d{1,3}', w): return int(w)
    p = [x for x in w.split('-') if x]
    if not p or not all(x in ONE or x in TEN or x == 'hundred' for x in p): return None
    n = 0
    for x in p: n = (n or 1) * 100 if x == 'hundred' else n + ONE.get(x, TEN.get(x, 0))
    return n


def spans(w):
    """[(first word, last word, number, kind, unit)] for every length of time in a list of words"""
    out, i = [], 0
    while i < len(w):
        n, j = num(w[i]), i + 1
        if n is None: i += 1; continue
        while j < len(w) and (w[j].lower() in ('hundred', 'and') or num(w[j]) is not None) and j - i < 5:      # "one hundred twenty"
            x = w[j].lower()
            if x == 'hundred': n = n * 100
            elif x == 'and':
                if j + 1 >= len(w) or num(w[j + 1]) is None or n < 100: break
            else: n += num(w[j])
            j += 1
        k = ''
        if j < len(w) and w[j].strip(',').lower() in KIND: k = w[j].strip(',').lower(); j += 1
        u = re.sub(r"[^a-z]", '', w[j].lower()).rstrip('s') if j < len(w) else ''
        if u in UNIT: out.append((i, j, n, k, u)); i = j + 1
        else: i += 1
    return out


def words(t): return re.sub(r'([\[\]])', r' \1 ', t).split()


def compare(a, b):
    """changed lengths of time between two versions of one section"""
    A, B = words(a), words(b); sa, sb = spans(A), spans(B)
    if [s[2:] for s in sa] == [s[2:] for s in sb]: return
    m = difflib.SequenceMatcher(None, A, B, autojunk=False); same = {}
    for i, j, n in m.get_matching_blocks():
        for k in range(n): same[i + k] = j + k
    for s in sa:
        if all(k in same for k in range(s[0], s[1] + 1)): continue
        lo = next((same[k] for k in range(s[0] - 1, max(-1, s[0] - 12), -1) if k in same), None); hi = next((same[k] for k in range(s[1] + 1, min(len(A), s[1] + 12)) if k in same), None)
        if s[1] in same: hi = same[s[1]] + 1
        if lo is None and hi is None: continue
        lo = lo if lo is not None else hi - 8; hi = hi if hi is not None else lo + 8
        for t in sb:
            if lo - 1 <= t[0] and t[1] <= hi + 1 and t[2:] != s[2:]:
                yield s, t, ' '.join(A[max(0, s[0] - 45):s[1] + 30]), ' '.join(B[max(0, t[0] - 45):t[1] + 30]); break


def acts(rest=None):
    """a length of time in brackets followed by its new wording, in the acts of 2026"""
    for n, t in lawdates.acts().items():
        for sec, x in rewritten.parts(t):
            W = words(x); out = []; inside = False
            for i, w in enumerate(W):      # the new wording leaves the brackets out
                if w == '[': inside = True
                elif w == ']': inside = False
                elif not inside: out.append(i)
            new = [(out[s[0]], out[s[1]]) + s[2:] for s in spans([W[i] for i in out])]
            for i, w in enumerate(W):
                if w != '[': continue
                j = next((k for k in range(i + 1, min(len(W), i + 400)) if W[k] == ']'), None)
                if j is None: continue
                old = W[i + 1:j]; so = [(a + i + 1, b + i + 1, c, d, e) for a, b, c, d, e in spans(old)]; txt = ' '.join(W[max(0, i - 45):j + 45])
                if not so and old and num(old[-1]) is not None and not re.search(r'[()]', old[-1]):       # only the number was replaced, the unit follows
                    s = next((s for s in new if j < s[0] <= j + 3), None)
                    if s: so = [(j - 1, j, num(old[-1]), s[3], s[4])]
                for s in so:
                    t2 = next((q for q in new if j < q[0] <= j + 14), None) or next((q for q in new if i - 14 <= q[0] < i), None)
                    if t2 and t2[2:] != s[2:] and all(q[:2] != t2[:2] or q[2:] != s[2:] for q in new): yield n, sec, s, t2, txt
                    elif rest is not None and not t2: rest.append((n, sec, s[2:], ' '.join(W[max(0, s[0] - 14):s[1] + 10])))


def find():
    os.makedirs(D, exist_ok=True); R = []; base = {}
    for kind in ('pub', 'sup'):
        for f in sorted(glob.glob(f'{deadlaw.D}{kind}/chap_*.gz') + glob.glob(f'{deadlaw.D}{kind}/art_*.gz')):
            for r in deadlaw.split(gzip.open(f, 'rt', encoding='utf8').read()):
                if r['k'] != 'live' or r['rng'] or not r['nums']: continue
                if kind == 'pub': base[r['nums'][0]] = r['law']; continue
                old = base.get(r['nums'][0])
                if old is None or old == r['law']: continue
                for s, t, a, b in compare(old, r['law']): R.append(dict(src='2025', sec=r['nums'][0], head=r['head'], n0=s[2], k0=s[3], u0=s[4], n1=t[2], k1=t[3], u1=t[4], a=a, b=b, his=r['his'][-500:]))
    k = len(R); print('sections in the main edition', len(base), '| changes of 2025', k, flush=True)
    for n, sec, s, t, x in acts(): R.append(dict(src=f'26-{n} s.{sec}', sec='', head='', n0=s[2], k0=s[3], u0=s[4], n1=t[2], k1=t[3], u1=t[4], a=x, b='', his=''))
    d = pd.DataFrame(R); d['d0'] = d.n0 * d.u0.map(UNIT); d['d1'] = d.n1 * d.u1.map(UNIT); d.to_pickle(D + 'hits.pkl'); print('changes of 2026', len(d) - k)


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
