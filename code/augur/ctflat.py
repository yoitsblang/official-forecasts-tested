"""F401 part F: one flat insurer price sitting on plain X-rays, far above the list price (UConn's mistake), in the same national sample.
python -m augur.ctflat run <worker> <of> | sum"""
import gzip, json, subprocess, sys, time, zipfile
from collections import defaultdict
from .ctpaid import O, MAXB, MAXU
from .ctpricescan import Tally, scan
OUT = O.parent / "flat"; XRAY = set("71045 71046 72040 72100 73030 73100 73110 73130 73560 73562 73564 73610 73630 74018".split())


class Flat(Tally):
    def __init__(s): super().__init__(); s.x = {}; s.p = defaultdict(set); s.n = 0
    def row(s, desc, code, payer, plan, gross, cash, neg, pct, algo, lo, hi, med, p10, p90, cnt, first=True, method=None):
        if not payer or neg is None: return
        cpt, setting, cls, mod = s.cur; c = next((k for k in cpt if len(k) == 5 and k[0] == "7" and k.isdigit()), None)
        if not c or setting == "inpatient" or cls == "professional" or str(mod or "") not in ("", "0", "None", "[]"): return
        try: neg, gross = float(neg), float(gross) if gross not in (None, "") else None
        except (TypeError, ValueError): return
        if not 0 < neg < 9_999_999: return
        k = (str(payer)[:60], str(plan or "")[:60])
        if neg >= 500: s.p[(k, round(neg, 2))].add(c)
        if c in XRAY and gross and gross > 0:
            s.n += 1; q = s.x.setdefault(k, {}).setdefault(c, [neg, gross, cash, str(method or "")[:30]])
            if neg < q[0]: s.x[k][c] = [neg, gross, cash, str(method or "")[:30]]      # the LOWEST price named for this X-ray and plan: kindest reading


def one(i, r):
    out = OUT / f"{i:03d}.json.gz"
    if out.exists(): return
    f = OUT / f"tmp_{i:03d}"; t = time.time(); res = dict(i=i, **r)
    try:
        c = subprocess.run(["curl", "-s", "-L", "-m", "1200", "--max-filesize", str(MAXB), "-A", "ResearchClient/1.0", "-o", str(f), "-w", "%{http_code} %{size_download}", r["url"].replace(" ", "%20")], capture_output=True, text=True, creationflags=0x08000000)
        if c.returncode or not c.stdout.startswith("200"): res["skip"] = "not readable or too big"
        else:
            b = f.open("rb").read(300)
            if b[:2] == b"PK" and max(z.file_size for z in zipfile.ZipFile(f).infolist()) > MAXU: res["skip"] = "too big"
            elif b.lstrip()[:1] == b"<": res["skip"] = "a web page, not a file"
            else: T = Flat(); m = scan(str(i), f, T); res.update(date=m.get("last_updated_on"), xrays=T.n, x=[[*k, v] for k, v in T.x.items()], flat=sorted(([*k, p, len(c), len(c & XRAY)] for (k, p), c in T.p.items() if len(c) >= 30), key=lambda q: -q[3]))
    except Exception as e: res["skip"] = f"error {type(e).__name__}: {str(e)[:160]}"
    finally:
        try: f.unlink()
        except OSError: pass
    with gzip.open(out, "wt", encoding="utf8") as g: json.dump(res, g)
    print(i, r["name"][:40], res.get("skip") or dict(xrays=res["xrays"], flat=len(res["flat"])), f"{time.time() - t:.0f}s", flush=True)


def total():
    import pandas as pd
    A, H = [], []
    for f in sorted(OUT.glob("[0-9]*.json.gz")):
        d = json.load(gzip.open(f, "rt", encoding="utf8")); H.append(dict(i=d["i"], group=d["group"], name=d["name"], skip=d.get("skip"), xrays=d.get("xrays")))
        for pa, pl, v in d.get("x", []):
            r = [q[0] / q[1] for q in v.values()]; fl = [z for z in d["flat"] if z[0] == pa and z[1] == pl and z[4] >= 3]
            A.append(dict(i=d["i"], group=d["group"], name=d["name"][:44], payer=pa[:30], plan=pl[:30], codes=len(v), over5=sum(z > 5 for z in r), over1=sum(z > 1.01 for z in r), flat=fl[0][2] if fl else None, flat_codes=fl[0][3] if fl else 0))
    return pd.DataFrame(H), pd.DataFrame(A)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(exist_ok=True); L = json.load(open(O / "sample.json")); w, n = int(sys.argv[2]), int(sys.argv[3])
        for i, r in enumerate(L):
            if i % n == w and not json.load(gzip.open(O / f"{i:03d}.json.gz", "rt", encoding="utf8")).get("skip"): one(i, r)
    else:
        H, A = total(); q = A[(A.codes >= 3) & (A.over5 / A.codes > .5)]; print(len(H), "files", int(H.skip.isna().sum()), "read", A.i.nunique(), "with X-ray prices and a list price"); print("hospitals with a plan over 5 times list on most X-rays:", q.i.nunique(), q.group.nunique(), "groups"); print(q.sort_values("flat_codes", ascending=False).drop_duplicates(["i", "payer"]).head(60).to_string())
