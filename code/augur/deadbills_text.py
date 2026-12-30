"""F603, step 2: read bills and acts into runs of words. Runs with py -3.12 (pymupdf): py -3.12 -W ignore augur/deadbills_text.py <year> ...
Per text: the hashes of all runs of N words, and for bills the hashes of runs that consist of new words only."""
import sys, re, json, html, pickle, zlib
from pathlib import Path
from .paths import DATA
sys.path.insert(0, str(Path(__file__).parent))
from deadbills import last
import numpy as np, pymupdf
D = DATA / "deadbills"; NS = (6, 8, 12); B = np.uint64(1099511628211)
START = re.compile(r"^(section|sec\.?)$", re.I)


def from_htm(p):
    s = p.read_bytes().decode("cp1252", "replace"); s = re.sub(r"(?is)<(style|script|title).*?</\1>", " ", s)
    out, ins = [], 0                                                                                               # depth of <u ...>
    for t in re.split(r"(<[^>]*>)", s):
        if t.startswith("<"):
            k = t.lower()
            if re.match(r"<u[\s>]", k): ins += 1
            elif k.startswith("</u"): ins = max(0, ins - 1)
            continue
        out += [(w, ins > 0) for w in html.unescape(t).replace("\xa0", " ").split()]
    return clean(out)


def from_pdf(p):
    out = []
    for pg in pymupdf.open(p):
        U = [r for g in pg.get_drawings() for r in [g["rect"]] if r.height < 2.2 and r.width > 1.5]; ws = [w for w in pg.get_text("words", sort=False) if 72 < w[1] < 708]
        for x0, y0, x1, y1, t, *_ in ws:
            if x1 < 122 and t.isdigit(): continue                                                                 # line numbers in the margin
            m = (x0 + x1) / 2; out.append((t, any(r.x0 - 1 <= m <= r.x1 + 1 and y1 - 5 < r.y0 < y1 + 2 for r in U)))
    return clean(out)


def clean(T):
    """take out [removed words] (an opening bracket without a closing one within 3,000 words is ignored) and join words split by a line break after a hyphen"""
    J = []
    for t, u in T:
        if J and re.search(r"[a-z0-9]-$", J[-1][0], re.I) and re.match(r"[a-z0-9]", t, re.I): J[-1] = (J[-1][0] + t, J[-1][1])
        else: J.append((t, u))
    res, i = [], 0
    while i < len(J):
        t, u = J[i]
        if "[" in t:
            h = t.split("[")[0]; e = next((k for k in range(i, min(len(J), i + 3000)) if "]" in (J[k][0] if k > i else t[len(h):])), None)
            if h: res.append((h, u))
            if e is None: res.append((t[len(h) + 1:], u)); i += 1; continue
            q = J[e][0].split("]")[-1]
            if q: J[e] = (q, J[e][1]); i = e; continue
            i = e + 1; continue
        res.append((t, u)); i += 1
    return [(t, u) for t, u in res if t]


def body(T, act):
    low = [t.lower() for t, _ in T]; a = next((i for i in range(len(low) - 4) if low[i] == "be" and low[i + 1] == "it" and low[i + 2] == "enacted"), 0); e = len(T)
    title = " ".join(t for t, _ in T[max(0, a - 80):a])
    for i in range(a, len(low) - 6):
        if low[i:i + 5] == ["this", "act", "shall", "take", "effect"] and "follows" in " ".join(low[i:i + 8]): e = i; break
    return T[a:e], title


def grams(ids, n):
    if len(ids) < n: return np.zeros(0, np.uint64)
    h = np.zeros(len(ids) - n + 1, np.uint64)
    for k in range(n): h = h * B + ids[k:len(ids) - n + 1 + k]
    return h


def read(p, act):
    T, title = body(from_htm(p) if p.suffix.lower() == ".htm" else from_pdf(p), act); cut = [i for i in range(len(T) - 2) if START.match(T[i][0]) and re.match(r"^\d+\.$", T[i + 1][0]) and re.match(r"^[(A-Z]", T[i + 2][0])] or [0]
    new = np.zeros(len(T), bool); secs = amend = 0
    for a, b in zip(cut, cut[1:] + [len(T)]):
        s = " ".join(t.lower() for t, _ in T[a:min(b, a + 90)]); secs += 1; am = "following is substituted" in s or "is amended by adding" in s; amend += am
        new[a:b] = [u for _, u in T[a:b]] if am else True
    W, F = [], []
    for (t, _), f in zip(T, new):
        w = re.sub(r"[^a-z0-9$%]", "", t.lower().replace("\u2019", ""))
        if w: W.append(zlib.crc32(w.encode())); F.append(f)
    W, F = np.array(W, np.uint64), np.array(F, bool); o = {"words": len(W), "new": int(F.sum()), "secs": secs, "amend": amend, "title": title}
    for n in NS:
        g = grams(W, n); o[f"all{n}"] = np.unique(g)
        if not act and len(g): c = np.convolve(F, np.ones(n, int), "valid") == n; o[f"new{n}"] = np.unique(g[c])
        elif not act: o[f"new{n}"] = g
    return o


if __name__ == "__main__":
    for y in sys.argv[1:]:
        idx = json.loads((D / y / "index.json").read_text()); R = {"bill": {}, "act": {}}; bad = 0
        for d, k in (("fc", "bill"), ("act/pa", "act"), ("act/sa", "act")):
            for n, _ in last(d, idx[d][1]):
                try: R[k][n] = read(D / y / d.replace("/", "_") / n, k == "act")
                except Exception as ex: bad += 1; print("BAD", y, n, repr(ex)[:90])
        pickle.dump(R, open(D / f"text_{y}.pkl", "wb"), 4); b = R["bill"].values(); print(y, "bills", len(b), "acts", len(R["act"]), "bad", bad, "empty", sum(v["words"] < 50 for v in b), "new runs>=30", sum(len(v["new8"]) >= 30 for v in b), "median new words", int(np.median([v["new"] for v in b])), flush=True)
