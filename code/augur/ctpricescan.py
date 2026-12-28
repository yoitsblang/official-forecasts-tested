"""F401 part B: which rows of a hospital's price file contradict themselves. python -m augur.ctpricescan <names>"""
import csv, json, re, sys
from collections import Counter
from .ctprice import D, FILES, stream, num
KEYS = "rows P1 P2 M1 M2 Q1 Q2 C1 N1 A0 A1 pct neg med cash".split()

class Tally:
    def __init__(s): s.c = Counter(); s.ex = {}; s.pc = Counter()
    def hit(s, k, e):
        s.c[k] += 1
        if k not in s.ex: s.ex[k] = e
    def row(s, desc, code, payer, plan, gross, cash, neg, pct, algo, lo, hi, med, p10, p90, cnt, first=True, method=None):
        s.c["rows"] += 1; e = dict(desc=desc[:80], code=code, payer=payer, plan=plan, gross=gross, cash=cash, neg=neg, pct=pct, lo=lo, hi=hi, med=med, p10=p10, p90=p90, cnt=cnt)
        for k, v in (("pct", pct), ("neg", neg), ("med", med), ("cash", cash)): s.c[k] += v is not None
        if pct is not None:
            if pct > 100: s.hit("P1", e); s.pc[round(pct, 2)] += 1
            if pct > 1000: s.hit("P2", e)
        if lo is not None and hi is not None:
            if lo > hi + .01: s.hit("M1", e)
            elif neg is not None and not lo - .01 <= neg <= hi + .01: s.hit("M2", e)
        if p10 is not None and p90 is not None:
            if p10 > p90 + .01: s.hit("Q1", e)
            elif med is not None and not p10 - .01 <= med <= p90 + .01: s.hit("Q2", e)
        if first and gross and cash is not None and cash > gross + .01: s.hit("C1", e)
        if any(v is not None and v < 0 for v in (gross, cash, neg, med)): s.hit("N1", e)
        if (pct is not None or algo) and neg is None:
            s.c["A0"] += 1
            if med is None and cnt in ("", None): s.hit("A1", e)

def items(f):
    """the objects of "standard_charge_information", one at a time"""
    dec = json.JSONDecoder(); buf = ""; on = False
    while True:
        b = f.read(1 << 20); buf += b
        if not on:
            i = buf.find('"standard_charge_information"')
            if i < 0:
                if not b: return
                continue
            head = buf[:i]; buf = buf[buf.index("[", i) + 1:]; on = True; yield head
        while True:
            buf = buf.lstrip(" ,\r\n\t")
            if buf[:1] == "]": return
            try: o, k = dec.raw_decode(buf)
            except ValueError: break
            yield o; buf = buf[k:]
        if not b: return

def scan(name, path=None, T=None):
    p = path or D / FILES[name]; f = stream(p); js = f.read(20).lstrip("\ufeff \r\n")[:1] == "{"; f.close(); f = stream(p); T = T or Tally(); m = {}
    if js:
        g = items(f); h = next(g); m = {k: (re.search(rf'"{k}"\s*:\s*"([^"]*)"', h) or [None, None])[1] for k in ("hospital_name", "last_updated_on", "version")}
        for r in g:
            code = ";".join(c["code"] for c in r.get("code_information", [])[:3])
            cpt = [c["code"] for c in r.get("code_information", []) if c.get("type") in ("CPT", "HCPCS")]
            for s in r.get("standard_charges", []):
                T.cur = (cpt, (s.get("setting") or "").lower(), (s.get("billing_class") or "").lower(), s.get("modifier_code") or s.get("modifiers"))
                for i, q in enumerate(s.get("payers_information") or [{}]):
                    T.row(r.get("description") or "", code, q.get("payer_name"), q.get("plan_name"), s.get("gross_charge"), s.get("discounted_cash"), q.get("standard_charge_dollar"), q.get("standard_charge_percentage"), q.get("standard_charge_algorithm"),
                          s.get("minimum"), s.get("maximum"), q.get("median_amount"), q.get("10th_percentile"), q.get("90th_percentile"), q.get("count"), i == 0, q.get("methodology"))
    else:
        rd = csv.reader(f); a = next(rd); b = next(rd); m = dict(zip([x.strip() for x in a], b)); m = {k: m.get(k) for k in ("hospital_name", "last_updated_on", "version")}; h = [x.strip() for x in next(rd)]; ix = {k: i for i, k in enumerate(h)}
        g = lambda r, k: r[ix[k]].strip() if k in ix and ix[k] < len(r) else ""; n = lambda r, k: num(g(r, k)) if g(r, k) else None
        w = sorted({k.rsplit("|", 1)[0][len("standard_charge"):] for k in h if k.startswith("standard_charge|") and k.count("|") == 3})
        ci = [(ix[k], ix.get(k + "|type")) for k in h if re.fullmatch(r"code\|\d+", k)]
        for r in rd:
            if len(r) < 5: continue
            T.cur = ([r[i].strip() for i, t in ci if i < len(r) and r[i].strip() and t is not None and t < len(r) and r[t].strip().upper() in ("CPT", "HCPCS")], g(r, "setting").lower(), g(r, "billing_class").lower(), g(r, "modifiers"))
            for i, s in enumerate(w or [None]):
                z = (lambda k: f"standard_charge{s}|{k}") if s else (lambda k: f"standard_charge|{k}"); y = (lambda k: k + s) if s else (lambda k: k)
                v = (n(r, z("negotiated_dollar")), n(r, z("negotiated_percentage")), g(r, z("negotiated_algorithm")))
                if s and not any(x not in (None, "") for x in v): continue
                T.row(g(r, "description"), g(r, "code|1"), s or g(r, "payer_name"), g(r, "plan_name"), n(r, "standard_charge|gross"), n(r, "standard_charge|discounted_cash"), *v, n(r, "standard_charge|min"), n(r, "standard_charge|max"),
                      n(r, y("median_amount")), n(r, y("10th_percentile")), n(r, y("90th_percentile")), g(r, y("count")), i == 0, g(r, z("methodology")))
    f.close(); return dict(name=name, **m, **{k: T.c[k] for k in KEYS}, pcts=T.pc.most_common(6), ex=T.ex)

if __name__ == "__main__":
    for n in sys.argv[1:]:
        try: r = scan(n)
        except Exception as e: print(n, "ERROR", type(e).__name__, str(e)[:200], flush=True); continue
        (D / f"scan_{n}.json").write_text(json.dumps(r, indent=1), encoding="utf8"); print({k: v for k, v in r.items() if k != "ex"}, flush=True)
