"""F554: signposts in Connecticut's General Statutes that point nowhere.

get    download every chapter of the 2025 edition and of the 2026 Supplement, one at a time (kept compressed)
"""
import glob, gzip, html, os, re, sys, time
import requests

D = 'AUGUR_DATA/deadlaw/'
B = dict(pub='https://www.cga.ct.gov/current/pub/', sup='https://www.cga.ct.gov/2026/sup/')
UA = {'User-Agent': 'ResearchClient/1.0'}


def page(s, kind, name):
    f = f'{D}{kind}/{name}.gz'
    if os.path.exists(f):
        return gzip.open(f, 'rt', encoding='utf8').read()
    for k in range(4):
        try:
            r = s.get(B[kind] + name, headers=UA, timeout=60)
            if r.status_code == 404:
                return ''
            r.raise_for_status()
            t = r.content.decode('utf8', 'replace')
            with gzip.open(f, 'wt', encoding='utf8') as h:
                h.write(t)
            time.sleep(.25)
            return t
        except requests.RequestException as e:
            print('again', kind, name, str(e)[:80], flush=True)
            time.sleep(10 * (k + 1))
    raise SystemExit('gave up on ' + name)


def get():
    s = requests.Session()
    for kind in B:
        os.makedirs(D + kind, exist_ok=True)
        t = page(s, kind, 'titles.htm')
        titles = sorted(set(re.findall(r'href\s*=\s*"(title_[0-9a-z]+\.htm)', t)))
        n = 0
        for x in titles:
            c = page(s, kind, x)
            ch = sorted(set(re.findall(r'href\s*=\s*"((?:chap|art)_[0-9a-zA-Z_\-]+\.htm)', c)))
            if not ch:
                print('no chapters', kind, x, len(c), sorted(set(re.findall(r'href\s*=\s*"([^"#]+)', c)))[:5], flush=True)
            for y in ch:
                n += bool(page(s, kind, y))
        print(kind, len(titles), 'titles', n, 'chapters', flush=True)


NUM = r'(?:42a-\d+[A-Z]?-\d+[a-z]*|\d+[a-z]{0,2}-\d+[a-z]{0,5})'
PAST = re.compile(r'(?i)revision of 19\d\d|revised to|19\d\d supplement|\bformer(ly)?\b|\brepealed\b|in effect (on|prior|before|immediately|until)|as (it|they) existed|prior to (the )?(repeal|effective)')
TXT = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</p>|<br\s*/?>|</t[dr]>', ' ', s)))).strip()


def key(n):
    """sort key in the order of the book: 5, 5a, 5b … 5z, 5aa, 5bb"""
    m = re.fullmatch(r'(\d+)([a-z]*)-(?:(\d+)([A-Z]?)-)?(\d+)([a-z]*)', n)
    if not m:
        return None
    a, b, c, d, e, f = m.groups()
    return int(a), len(b), b, int(c or 0), d or '', int(e), len(f), f


def split(s):
    """the sections of one chapter page: numbers, state, law text, history, source"""
    for p in re.split(r'(?=<span class="catchln")', s)[1:]:
        i = re.search(r'id="secs?_([^"]+)"', p)
        if not i:
            continue
        i = i.group(1)
        nums = re.findall(NUM, i.replace('_', ' '))
        rng = '_to_' in i
        head = TXT(p[:p.find('</span>')])
        p = p[p.find('</span>') + 7:]
        p = re.split(r'<table class="nav_tbl"', p)[0]
        src = ' '.join(TXT(x) for x in re.findall(r'<p class="source[^"]*">(.*?)</p>', p, re.S))
        his = ' '.join(TXT(x) for x in re.findall(r'<p class="history[^"]*">(.*?)</p>', p, re.S))
        law = TXT(re.sub(r'<p class="(?:source|history|annotation|cross|front)[^"]*">.*?</p>', ' ', p, flags=re.S))
        k = 'live'
        if re.match(r'Sections? .{0,1500}? (is|are) repealed', law) and len(law) < 2500:
            k = 'repealed'
        elif re.search(r'(?i)^\W*transferred', law) or re.search(r'(?i)\btransferred to (chapter|secs?\.)', head + ' ' + law[:200]):
            k = 'transferred'
        elif re.search(r'(?i)\breserved\b', (head + ' ' + law)[:120]) and len(law) < 200:
            k = 'reserved'
        elif len(law) < 15:
            k = 'empty'
        yield dict(nums=nums, rng=rng, head=head, law=law, src=src, his=his, k=k)


def book():
    """the whole book, Supplement laid over the 2025 edition"""
    live, dead, ranges, order = {}, {}, [], []
    for kind in ('pub', 'sup'):
        for f in sorted(glob.glob(f'{D}{kind}/chap_*.gz') + glob.glob(f'{D}{kind}/art_*.gz')):
            for r in split(gzip.open(f, 'rt', encoding='utf8').read()):
                r['ed'], r['ch'] = kind, os.path.basename(f)[:-7]
                if r['k'] == 'live':
                    for n in r['nums'][:1] if not r['rng'] else r['nums']:
                        live[n] = r
                        dead.pop(n, None)
                else:
                    for n in r['nums']:
                        dead[n] = r
                        live.pop(n, None)
                    if r['rng'] and len(r['nums']) >= 2:
                        ranges.append((key(r['nums'][0]), key(r['nums'][-1]), r))
    return live, dead, ranges


def state(n, live, dead, ranges):
    if n in live:
        return 'live', live[n]
    if n in dead:
        return dead[n]['k'], dead[n]
    k = key(n)
    for a, b, r in ranges:
        if a and b and k and a <= k <= b:
            return r['k'], r
    return 'absent', None


def pointers(law):
    """every section number named in a text, with what stands around it"""
    for m in re.finditer(r'(?<![\w\-.])' + NUM + r'(?![\w]|-\d)', law):
        a, b = m.span()
        before, after = law[max(0, a - 160):a], law[b:b + 160]
        # is it a section of this book? the word section(s) must govern the number
        if not re.search(r'(?i)\bsections?\s+(?:(?:' + NUM + r'|to|and|or|inclusive|either|subsections?|subdivisions?|of|section|sections|any|the|provisions|both|through|\([a-zA-Z0-9]+\))[\s,;]*)*$', law[max(0, a - 1500):a]):
            continue
        if re.match(r'[^.;]{0,60}\bof the (regulations|code of federal|federal|internal revenue|united states)', after, re.I) and not re.match(r'[^.;]{0,60}general statutes', after, re.I):
            continue
        if re.search(r'(?i)(USC|CFR|United States Code),? sections? [^.;]{0,80}$', before):
            continue
        end = bool(re.match(r',? (to|through) ' + NUM, after) or re.search(NUM + r',? (to|through) $', before))
        sent = law[max(law.rfind('. ', 0, a), law.rfind('; ', 0, a), a - 400, 0):min([x for x in (law.find('. ', b), law.find('; ', b), b + 300) if x > 0])]
        yield dict(n=m.group(0), at=a, end=end, past=bool(PAST.search(sent)), sent=sent.strip(' .;'), before=before, after=after)


def shape(law):
    """which subsections and which numbered parts a section has"""
    return set(re.findall(r'\(([a-zA-Z]{1,3}|\d{1,3})\)', law))


def rows(live, dead, ranges, only=None):
    out = []
    for n, r in live.items():
        if only and not only(n):
            continue
        own = set(r['nums'])
        for p in pointers(r['law']):
            if p['n'] in own:
                continue
            k, t = state(p['n'], live, dead, ranges)
            if k == 'absent' and state(re.sub(r'(or|and|to)$', '', p['n']), live, dead, ranges)[0] == 'live':
                continue  # a missing blank: "12-81or"
            miss = ''
            if k == 'live':
                have = shape(t['law'])
                g = re.search(r'(?i)\b(subsections?|subdivisions?) ((?:\([a-zA-Z0-9]{1,3}\)(?:,? ?(?:and|or|to|,)? ?(?:inclusive,? )?)?)+)\s*(?:of|in) (?:said )?section $', p['before'])
                if g:
                    miss = ' '.join(x for x in re.findall(r'\(([a-zA-Z0-9]{1,3})\)', g.group(2)) if x not in have)
                    miss = miss and g.group(1).lower() + ' ' + miss
            out.append(dict(frm=n, to=p['n'], state=k, end=p['end'], past=p['past'], miss=miss, sent=p['sent'], at=p['at'],
                            why='' if not t or k == 'live' else (t['head'][:120] + ' | ' + t['law'][:160])))
    return out


def letters(t):
    """'(c) to (e)' -> c d e ; '(1) and (3)' -> 1 3"""
    out = []
    for m in re.finditer(r'\(([a-z]{1,2}|\d{1,2})\)(?:\s*(to)\s*\(([a-z]{1,2}|\d{1,2})\))?', t):
        a, to, b = m.groups()
        if not to:
            out.append(a)
        elif a.isdigit() and b.isdigit():
            out += [str(i) for i in range(int(a), int(b) + 1)]
        elif len(a) == len(b) == 1:
            out += [chr(i) for i in range(ord(a), ord(b) + 1)]
    return out


def acts(t):
    """the years of the acts named in a source or history note"""
    y = []
    for m in re.finditer(r'P\.A\. (\d\d)-\d+', t):
        v = int(m.group(1))
        y.append(1900 + v if v > 50 else 2000 + v)
    return y + [int(x) for x in re.findall(r'\((\d{4}), P\.A\.', t)]


def shifts(his):
    """(year, act, old letter, new letter, kind) for each relettering told in a history note"""
    out = []
    act = yr = None
    for c in re.split(r'(?=P\.A\. \d\d-\d+)', his):
        m = re.match(r'P\.A\. (\d\d)-\d+', c)
        if m:
            act, yr = m.group(0), acts(m.group(0))[0]
        for g in re.finditer(r'(?i)(?:redesignat|relett|renumb|designat)\w* (?:existing |former |remaining )?(Subsecs?|Subdivs?)\. ((?:\([a-z0-9]{1,2}\)|to|and|,|\s)+?) (?:as|to be) (?:new )?(?:Subsecs?|Subdivs?)\. ((?:\([a-z0-9]{1,2}\)|to|and|,|\s)+)', c):
            a, b = letters(g.group(2)), letters(g.group(3))
            if len(a) == len(b) and yr:
                out += [(yr, act, x, y, g.group(1).lower()[:6]) for x, y in zip(a, b) if x != y]
    return out


def stale(live, only=None):
    """pointers that use a letter which was given away before the pointing section was last touched … or since"""
    sh = {}
    for n, r in live.items():
        z = shifts(r['his'])
        if z:
            sh[n] = z
    out = []
    for n, r in live.items():
        if only and not only(n):
            continue
        last = max(acts(r['src']) or [0])
        for p in pointers(r['law']):
            z = sh.get(p['n'])
            if not z or p['n'] in r['nums']:
                continue
            g = re.search(r'(?i)\b(subsec|subdiv)(?:tions?|isions?) ((?:\([a-zA-Z0-9]{1,3}\)(?:,? ?(?:and|or|to|,)? ?(?:inclusive,? )?)?)+)\s*(?:of|in) (?:said )?section $', p['before'])
            if not g:
                continue
            for x in letters(g.group(2)):
                for yr, act, a, b, kind in z:
                    if a == x and kind == g.group(1).lower() and yr > last:
                        out.append(dict(frm=n, to=p['n'], letter=x, now=b, act=act, yr=yr, last=last, sent=p['sent']))
    print('sections with a told shift', len(sh))
    return out


def shifted(part='practice'):
    import pandas as pd
    b = book()
    d = pd.DataFrame(stale(b[0], only=practice if part == 'practice' else (lambda n: not practice(n))))
    d.to_pickle(D + part + '_shift.pkl')
    for r in d.itertuples():
        t = b[0][r.to]['law']
        i, j = t.find(f'({r.letter}) '), t.find(f'({r.now}) ')
        k = r.sent.find(r.to)
        print(f'[{r.frm} (last {r.last}) → {r.to}({r.letter})] {r.act}: ({r.letter}) became ({r.now}) :: …{r.sent[max(0, k - 230):k + 60]}…\n      now ({r.letter}): {t[i:i + 130]}\n      now ({r.now}): {t[j:j + 130]}')


def paras(law, kind='subsec'):
    """the text of each lettered subsection, in order; numbered parts if a section has only those"""
    out, at, want = {}, [], None
    pat = r'(?:^|(?<=[.;:] )|(?<=[a-z,] ))\(([a-z]{1,2})\)(?=[ (])' if kind == 'subsec' else r'\((\d{1,2})\)(?=[ (])'
    seq = ([chr(97 + i) for i in range(26)] + [chr(97 + i) * 2 for i in range(26)]) if kind == 'subsec' else [str(i) for i in range(1, 99)]
    j = 0
    for m in re.finditer(pat, law):
        if j < len(seq) and m.group(1) == seq[j] and (kind != 'subsec' or j == 0 or law[m.start() - 2:m.start()] in ('. ', ') ', ': ')):
            at.append((m.group(1), m.start()))
            j += 1
    for i, (a, b) in enumerate(at):
        out[a] = law[b:at[i + 1][1] if i + 1 < len(at) else None]
    return out


WORD = lambda t: set(w for w in re.findall(r'[a-z]{4,}', t.lower()))
DULL = set('section subsection subdivision subsections subdivisions sections pursuant provisions provided this that such shall with from under said defined inclusive have been which their other than upon into accordance general statutes connecticut state person'.split())


def moved(live, only=None):
    """pointers to a letter that an act gave to another paragraph, where the old text's new place fits the sentence better"""
    import math, collections
    df = collections.Counter(w for r in live.values() for w in WORD(r['law']))
    N = len(live)
    idf = lambda w: math.log(N / (1 + df[w]))
    sh = {n: z for n, z in ((n, shifts(r['his'])) for n, r in live.items()) if z}
    out, seen = [], set()
    for n, r in live.items():
        if only and not only(n):
            continue
        for p in pointers(r['law']):
            z = sh.get(p['n'])
            if not z or p['n'] in r['nums']:
                continue
            g = re.search(r'(?i)\b(subsec|subdiv)(?:tions?|isions?) ((?:\([a-zA-Z0-9]{1,3}\)(?:,? ?(?:and|or|to|,)? ?(?:inclusive,? )?)?)+)\s*(?:of|in) (?:said )?section $', p['before'])
            if not g:
                continue
            kind = g.group(1).lower()
            par = paras(live[p['n']]['law'], kind)
            ctx = [w for w in WORD(p['sent']) if w not in DULL]
            for x in letters(g.group(2)):
                for yr, act, a, b, k in z:
                    if a != x or k != kind or act in r['src'] or b not in par or (n, p['n'], x, b) in seen:
                        continue
                    f = {c: sum(idf(w) for w in ctx if w in WORD(par[c])) for c in par}
                    top = sum(idf(w) for w in ctx) or 1
                    seen.add((n, p['n'], x, b))
                    out.append(dict(frm=n, to=p['n'], letter=x, now=b, act=act, yr=yr, last=max(acts(r['src']) or [0]), fold=f.get(x, 0) / top, fnew=f[b] / top,
                                    best=max(f, key=f.get), sent=p['sent'], told=par.get(x, '')[:150], tnew=par[b][:150]))
    return out


def drift(part='practice', gap=.08):
    import pandas as pd
    b = book()
    d = pd.DataFrame(moved(b[0], only=practice if part == 'practice' else (lambda n: not practice(n))))
    d.to_pickle(D + part + '_moved.pkl')
    print('pointers to a letter that was given away', len(d), 'fits the new place better', (d.fnew > d.fold + float(gap)).sum())
    for r in d[d.fnew > d.fold + float(gap)].sort_values('fnew', ascending=False).itertuples():
        k = r.sent.find(r.to)
        print(f'[{r.frm} (last {r.last}) → {r.to}({r.letter})] {r.act}: now ({r.now}) fit {r.fold:.2f}/{r.fnew:.2f} best {r.best} :: …{r.sent[max(0, k - 260):k + 60]}…\n      ({r.letter}): {r.told}\n      ({r.now}): {r.tnew}')


def plant(n=200, seed=554):
    """put known wrong pointers into good text of the practice half and count how many the tests find"""
    import random
    rnd = random.Random(seed)
    live, dead, ranges = book()
    good = []
    for r in rows(live, dead, ranges, only=practice):
        if r['state'] == 'live' and not r['end'] and not r['past'] and not r['miss']:
            good.append(r)
    got = {}
    kinds = ['letter dropped', 'digit swapped', 'repealed', 'paragraph past the end']
    for i in range(n):
        kd = kinds[i % 4]
        for _ in range(500):
            r = rnd.choice(good)
            law, a, to = live[r['frm']]['law'], r['at'], r['to']
            if kd == 'letter dropped':
                new = re.sub(r'^(\d+)[a-z]+-', r'\1-', to)
            elif kd == 'digit swapped':
                q = re.search(r'-(\d*)(\d)(\d)([a-z]*)$', to)
                new = to[:q.start()] + '-' + q.group(1) + q.group(3) + q.group(2) + q.group(4) if q else to
            elif kd == 'repealed':
                new = rnd.choice([k for k, v in dead.items() if v['k'] == 'repealed'])
            else:
                g = re.search(r'subsection \(([a-z])\) of section $', law[max(0, a - 40):a])
                new = to if g else None
            if new is None or (kd != 'paragraph past the end' and new == to):
                continue
            break
        t = law[:a] + new + law[a + len(to):]
        if kd == 'paragraph past the end':
            t = re.sub(r'subsection \([a-z]\) of section $', 'subsection (y) of section ', law[:a]) + law[a:]
        one = dict(live)
        one[r['frm']] = dict(live[r['frm']], law=t)
        near = [x for x in rows(one, dead, ranges, only=lambda z: z == r['frm']) if abs(x['at'] - a) < 12]
        hit = any(x['state'] != 'live' or x['miss'] for x in near)
        got.setdefault(kd, []).append((hit, state(new, live, dead, ranges)[0] == 'live' and kd != 'paragraph past the end'))
    for k, v in got.items():
        print(f'{k:24s} found {sum(h for h, _ in v)} of {len(v)}; landed on another living section {sum(l for _, l in v)}')


STEM = lambda w: re.sub(r'(ies|ied|ing|ed|es|s|y|e)$', '', w)
SMALL = set('a an the any all each such of or and to in for by with on at as is are was were be been has have that which who whose any other one more said this its their his her not from under than when where construed term terms phrase defined shall means mean includes include being either both no pursuant provided'.split())


def defined(live, ranges_dead, only=None):
    """'X, as defined in section N': does N use the word X at all?"""
    dead, ranges = ranges_dead
    out = []
    pat = re.compile(r'(?i),? (?:as|is|are|that term is|those terms are|such term is|each as)?\s?(?:such terms? (?:is|are) )?defined (?:in|under|by|pursuant to) ((?:sub(?:section|division|paragraph)s? (?:\([a-zA-Z0-9]{1,3}\)[\s,andorto]*)+ of )*)section (' + NUM + r')(?![\w]|-\d)(?!,? (?:and|or|to|,) (?:section )?\d)')
    for n, r in live.items():
        if only and not only(n):
            continue
        for m in pat.finditer(r['law']):
            t = m.group(2)
            if t in r['nums'] or t not in live or PAST.search(r['law'][m.start():m.end() + 80]):
                continue
            pre = r['law'][max(0, m.start() - 90):m.start()]
            pre = re.split(r'[;:“”"().]|, (?!or |and )', pre)[-1] if not pre.endswith('”') else re.findall(r'“([^”]*)”$', pre)[-1:] and re.findall(r'“([^”]*)”$', pre)[-1] or pre
            w = [x for x in re.findall(r"[A-Za-z][A-Za-z\-']+", pre) if x.lower() not in SMALL][-3:]
            if not w:
                continue
            law = live[t]['law'].lower()
            have = [STEM(x.lower()) in law for x in w]
            if not have[-1]:
                term = ' '.join(w).lower()
                who = [k for k, v in live.items() if re.search('“[^”]{0,40}' + re.escape(w[-1].lower()[:-1]) + '[^”]{0,12}” (means|includes|has the)', v['law'].lower())] if len(w[-1]) > 3 else []
                near = [k for k in who if k in lookalikes(t)]
                out.append(dict(frm=n, to=t, words=' '.join(w), have=sum(have), near=' '.join(near[:4]), who=len(who), sent=r['law'][max(0, m.start() - 170):m.end() + 40], head=live[t]['head'][:110], all_in=r['law'][m.end():m.end() + 60]))
    return out


def defs(part='practice'):
    import pandas as pd
    live, dead, ranges = book()
    only = practice if part == 'practice' else (lambda n: not practice(n))
    d = pd.DataFrame(defined(live, (dead, ranges), only))
    d.to_pickle(D + part + '_defs.pkl')
    tot = sum(len(re.findall(r'defined in (?:sub[^;]{0,60} of )?section ' + NUM, r['law'])) for n, r in live.items() if only(n))
    print('definitions borrowed from another section', tot, 'where the word is not there', len(d))
    for r in d.itertuples():
        print(f'[{r.frm} → {r.to}] "{r.words}" ({r.have} of its words there; near: {r.near}; {r.who} define it) :: …{r.sent}…\n     named: {r.head}')


def lookalikes(n):
    """numbers one slip of the finger away"""
    m = re.fullmatch(r'(\d+)([a-z]*)-(\d+)([a-z]*)', n)
    if not m:
        return set()
    a, b, c, d = m.groups()
    out = {f'{a}{x}-{c}{d}' for x in ('', 'a', 'b', 'c')}
    out |= {f'{a}{b}-{c}{x}' for x in [''] + [chr(97 + i) for i in range(26)] + ([d * 2, d[:-1]] if d else [])}
    out |= {f'{a}{b}-{c[:i]}{c[i + 1]}{c[i]}{c[i + 2:]}{d}' for i in range(len(c) - 1)}
    out |= {f'{a}{b}-{c[:i]}{x}{c[i + 1:]}{d}' for i in range(len(c)) for x in '0123456789'}
    out |= {f'{a[:i]}{a[i + 1]}{a[i]}{a[i + 2:]}{b}-{c}{d}' for i in range(len(a) - 1)}
    out |= {f'{a}{b}-{c}{x}{d}' for x in '0123456789'} | {f'{a}{b}-{c[:i]}{c[i + 1:]}{d}' for i in range(len(c)) if len(c) > 1}
    return out - {n}


def misfit(part='practice', low=.12, high=.45, show=True, live=None, only=None):
    """a living section is named, but a number one slip away fits the sentence far better"""
    import math, collections, functools
    import pandas as pd
    if live is None:
        live = book()[0]
    df = collections.Counter(w for r in live.values() for w in WORD(r['law']))
    N = len(live)
    idf = lambda w: math.log(N / (1 + df[w]))
    words = functools.lru_cache(None)(lambda n: WORD(live[n]['head'] + ' ' + live[n]['law']))
    only = only or (practice if part == 'practice' else (lambda n: not practice(n)))
    out = []
    for n, r in live.items():
        if not only(n):
            continue
        for p in pointers(r['law']):
            if p['end'] or p['past'] or p['n'] not in live or p['n'] in r['nums']:
                continue
            # only the words next to the pointer, so that long lists of sections do not count
            near = (p['before'][-140:] + ' ' + p['after'][:60])
            if len(re.findall(NUM, near)) > 1:
                continue
            ctx = [w for w in WORD(near) if w not in DULL and idf(w) > 1.5]
            top = sum(idf(w) for w in ctx)
            if top < 12:
                continue
            f = lambda k: sum(idf(w) for w in ctx if w in words(k)) / top
            f0 = f(p['n'])
            if f0 > float(low):
                continue
            z = [(f(k), k) for k in lookalikes(p['n']) if k in live and k != n]
            if z and max(z)[0] >= float(high):
                out.append(dict(frm=n, to=p['n'], fit=f0, better=max(z)[1], bfit=max(z)[0], near=near, h0=live[p['n']]['head'], h1=live[max(z)[1]]['head']))
    d = pd.DataFrame(out)
    if show:
        d.to_pickle(D + part + '_misfit.pkl')
        for r in d.sort_values('bfit', ascending=False).itertuples():
            print(f'[{r.frm} → {r.to}] {r.fit:.2f}; {r.better} {r.bfit:.2f} :: …{r.near[-215:]}…\n     named: {r.h0[:110]}\n     better: {r.h1[:110]}')
    return d


def title(n):
    return key(n)[:3]


def practice(n):
    return key(n)[0] <= 12


def run(part='practice'):
    import pandas as pd
    b = book()
    print('live', len(b[0]), 'dead', len(b[1]), 'ranges', len(b[2]))
    d = pd.DataFrame(rows(*b, only=practice if part == 'practice' else (lambda n: not practice(n))))
    d.to_pickle(D + part + '.pkl')
    print(part, 'pointers', len(d), 'from', d.frm.nunique(), 'sections')
    print(d.groupby(['state', 'end', 'past']).size().to_string())
    print('missing paragraph', (d.miss != '').sum())


if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
