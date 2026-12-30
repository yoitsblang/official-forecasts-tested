"""F589: passages that stand almost word for word in two sections of Connecticut's law book, where only one copy was changed.

find    every changed passage of 2025 and 2026, its twins in the 2025 edition, and whether the twin still says the old words
"""
import collections, difflib, glob, gzip, os, re, sys
import pandas as pd
from augur import deadlaw, lawdates, rewritten

D = 'AUGUR_DATA/twinlaw/'
REF = re.compile(r'(?i)\b(?:\d+[a-z]*-\d+[a-z]*|(?:sub(?:section|division|paragraph)|section|chapter|part|title)s?)\b')
HEAD = re.compile(r'(?i)^\W*(?:\(.{0,160}?\)\W*)?(?:sub\w+ .{0,160}? of )?section (\d+[a-z]*-\d+[a-z]*) of the .{0,60}?general statutes.{0,260}?(?:is|are) (?:repealed|amended).{0,140}?(?:lieu thereof|as follows)[^:]{0,60}:')


def cut(t):
    """sentences and list items"""
    return [x for x in re.split(r'(?<=[.;])\s+(?=[(A-Z])|(?<=[,;:]) (?=\([A-Z]\) |\(\d+\) )', t) if len(x.split()) >= 12]


def words(x):
    x = REF.sub(' § ', x.lower()); x = re.sub(r'\(\w{1,4}\)', ' ', x)
    w = [y.strip('.,;:()"“”[]\'’') for y in x.split()]
    o = []
    for y in w:
        if y and not (y == '§' and o and o[-1] == '§'): o.append(y)
    return tuple(o)


def books():
    base, now, head = {}, {}, {}
    for kind in ('pub', 'sup'):
        for f in sorted(glob.glob(f'{deadlaw.D}{kind}/chap_*.gz') + glob.glob(f'{deadlaw.D}{kind}/art_*.gz')):
            for r in deadlaw.split(gzip.open(f, 'rt', encoding='utf8').read()):
                if r['rng'] or not r['nums']: continue
                n = r['nums'][0]
                if r['k'] != 'live':
                    if kind == 'sup': now[n] = ''
                    continue
                if kind == 'pub': base[n] = r['law']; head[n] = r['head']
                now[n] = r['law']
    return base, now, head


def acts():
    out = collections.defaultdict(list)
    for n, t in lawdates.acts().items():
        for s, x in rewritten.parts(t):
            m = HEAD.match(x[:900])
            if m: out[m[1].lower()].append((f'26-{n} s.{s}', re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', x[m.end():])), x[m.end():]))
    return out


def grams(w, k=6): return {hash(w[i:i + k]) for i in range(len(w) - k + 1)}


def ratio(a, b): return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def best(w, pool):
    """the passage in a pool that is closest to w: (likeness, words, text)"""
    g = grams(w, 3); r = []
    for v, x in pool:
        c = len(g & grams(v, 3))
        if c: r.append((c / max(1, len(g)), v, x))
    r.sort(key=lambda z: -z[0]); b = (0, (), '')
    for c, v, x in r[:4]:
        q = ratio(w, v)
        if q > b[0]: b = (q, v, x)
    return b


def spots(a, b):
    """places where a became b, each with four words of the old text on both sides"""
    o = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal' and set(a[i:j] + b[k:l]) - {'§', 'and', 'or', 'the', 'of', 'a', 'to'}:
            o.append((a[max(0, i - 4):j + 4], ' '.join(a[i:j]), ' '.join(b[k:l])))
    return o


def holds(w, s): return any(w[i:i + len(s)] == s for i in range(len(w) - len(s) + 1))


def find():
    os.makedirs(D, exist_ok=True); base, now, head = books(); A = acts(); print(len(base), 'sections;', len(A), 'touched by acts of 2026', flush=True)
    P = {n: [(words(x), x) for x in cut(t)] for n, t in base.items()}; P = {n: [z for z in v if len(z[0]) >= 25] for n, v in P.items()}
    print(sum(map(len, P.values())), 'passages', flush=True); C = {}

    def today(n, w):
        """what became of passage w of section n: (changed?, words, text, where from)"""
        src, t = ('2026 book', now[n])
        for a, clean, raw in A.get(n.lower(), []):
            b = best(w, [(words(x), x) for x in cut(clean)])
            if b[0] >= .55: return b[1] != w, b[1], b[2], a
        if t == base[n]: return False, w, '', 'same'
        b = best(w, [(words(x), x) for x in cut(t)])
        return (b[1] != w, b[1], b[2], src) if b[0] >= .55 else (True, (), '', src + ' (gone)')
    for n in base:
        if now[n] == base[n] and n.lower() not in A: continue
        for w, x in P[n]:
            c, v, y, src = today(n, w)
            if c and v and spots(w, v): C[(n, w)] = (x, v, y, src)
    print(len(C), 'changed passages', flush=True)
    G = collections.defaultdict(list)
    for (n, w) in C:
        for g in grams(w): G[g].append((n, w))
    R = []; seen = both = 0
    for m, L in P.items():
        for w, x in L:
            c = collections.Counter(z for g in grams(w) for z in G.get(g, ()))
            for (n, v), k in c.items():
                if n == m or k < .35 * max(1, len(v) - 5) or not .7 < len(v) / len(w) < 1.43: continue
                q = ratio(v, w)
                if q < .9: continue
                seen += 1; X = C[(n, v)]; t = today(m, w) if now[m] else (True, (), '', 'repealed')
                S = [s for s in spots(v, X[1]) if holds(w, s[0])]                        # the twin had the same old words here
                if not S: continue
                left = [s for s in S if holds(t[1], s[0])]                                 # and still has them today
                both += len(left) == 0
                R.append(dict(a=n, b=m, like=round(q, 3), src=X[3], srcb=t[3], split=len(left) > 0, was=' | '.join(s[1] for s in left or S), became=' | '.join(s[2] for s in left or S), n=len(left), ahead=head[n], bhead=head[m], old=X[0], new=X[2], twin=x, twinnow=t[2] or x))
    d = pd.DataFrame(R); d.to_pickle(D + 'pairs.pkl'); print('twins of changed passages', seen, '; with the same old words', len(d), '; split', int(d.split.sum()), '; both changed', both)


if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
