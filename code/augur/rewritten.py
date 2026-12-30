"""F581: sections of Connecticut's acts of 2026 that another act of 2026 changed, replaced or repealed.
hits: every operative sentence ("... is repealed", "... is amended to read", "... shall take effect") whose own words name a section of another 2026 act."""
import re, sys, collections
from augur.lawdates import acts
sq = lambda x: re.sub(r"(public act 2\d-) (?=\d)", r"\1", re.sub(r"\s+", " ", x), flags=re.I)
num = lambda k: int(str(k).split("-")[-1])
ACT = r"(?:public act 26-(\d+)|(?:substitute )?((?:house|senate) bill(?: no\.?)? \d+) of the (?:current|2026)(?: regular)? session)"
SEC = r"[Ss]ections? ([\dA-Za-z\-, ]+?(?:to \d+, inclusive|\d+)?) of " + ACT
OP = re.compile(r"(?:is|are) repealed(?: and the following is substituted in lieu thereof)?|(?:is|are) amended (?:to read|by)|shall take effect|(?:is|are) (?:deleted|stricken)", re.I)
def parts(t):
    """an act's numbered sections: (number, text)"""
    t = sq(t); M = [m for m in re.finditer(r"(?:^| )(?:Sec\.|Section) (\d+)\. (?=\(|[A-Z\[])", t)]
    out, want = [], 1
    for i, m in enumerate(M):
        n = int(m[1])
        if n < want or n > want + 3: continue
        out.append((n, m.start(), m.end())); want = n + 1
    return [(n, t[e:(out[i+1][1] if i + 1 < len(out) else len(t))]) for i, (n, s, e) in enumerate(out)]
def hits():
    R = []
    for k, t in acts().items():
        for n, x in parts(t):
            m = OP.search(x[:1500])
            if not m: continue
            head = x[:m.end()]
            for q in re.finditer(SEC, head):
                a = q[2] or q[3]
                if a and a.isdigit() and int(a) == num(k): continue
                eff = re.search(r"\(Effective ([^)]*(?:\([^)]*\)[^)]*)*)\)", x[:2500])
                R.append(dict(by=num(k), bysec=n, act=a, sec=q[1].strip(), op=m[0][:60], built="as amended by" in q[1].lower(), eff=eff[1][:90] if eff else "", head=head[:260]))
    return R
MON = "January February March April May June July August September October November December".split()
def day(e):
    """first date a section starts; "from passage" counts as 0"""
    if re.search("from passage", e, re.I): return 0
    m = re.search(r"(%s) (\d+), (\d{4})" % "|".join(MON), e)
    return int(m[3])*10000 + (MON.index(m[1])+1)*100 + int(m[2]) if m else None
def rows():
    """one row for each section of a 2026 act that another one touches"""
    P = {num(k): dict(parts(t)) for k, t in acts().items()}; D = {}
    for r in hits():
        if not str(r["act"]).isdigit(): continue
        a = int(r["act"]); w = r["sec"].split("as amended by section")[-1] if r["built"] else r["sec"]; w = w.lstrip("s ")
        L = [int(x) for x in re.findall(r"\d+", w)]
        if re.search(r"\d+ to \d+, inclusive", w): L = list(range(L[0], L[1]+1))
        for n in L:
            x = P[a].get(n, ""); e = re.search(r"\((?:NEW\) \()?(Effective [^)]*)\)", x[:1200]) or re.search(r"\((Effective [^)]*)\)", x[:1200])
            D.setdefault((a, n), []).append(dict(r, start=e[1] if e else "", sday=day(e[1]) if e else None, cday=day("from passage" if "from passage" in r["eff"] else r["eff"]), text=x[:400]))
    return D
if __name__ == "__main__":
    A = acts(); print("acts", len(A), "sections", sum(len(parts(t)) for t in A.values()))
    D = rows(); H = hits()
    print("operative sentences", len(H), "sections touched", len(D), "their own number named", sum(not all(r["built"] for r in v) for v in D.values()))
    b = lambda v: any(r["sday"] and r["cday"] is not None and r["cday"] <= r["sday"] for r in v)
    print("rewritten before they began", sum(map(b, D.values())), "began on passage", sum(all(r["sday"] == 0 for r in v) for v in D.values()), "start unknown", sum(all(r["sday"] is None for r in v) for v in D.values()))
    for (a, n), v in sorted(D.items()):
        r = v[0]; print(f"{a}/{n} {r['start'][10:32]} | {'+'.join(str(x['by'])+'/'+str(x['bysec']) for x in v)} {r['eff'][:22]} | {'repealed' if re.search('repealed$', r['op']) else 'start moved' if 'shall' in r['op'] else 'rewritten'} | {'earlier' if b(v) else ''} | {re.sub(r'^.*?Effective[^)]*[)] *', '', r['text'])[:int(sys.argv[1]) if len(sys.argv)>1 else 90]}")
