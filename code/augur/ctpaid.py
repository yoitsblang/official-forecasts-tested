"""F401 part C: what insurers really paid, from a random sample of US hospital price files. python -m augur.ctpaid run <worker> <of> | sum
One file at a time per worker: fetch, read line by line, keep only rows with a paid amount and 11+ claims, delete the file."""
import gzip, json, subprocess, sys, time, zipfile
from pathlib import Path
from .paths import DATA
from .ctpricescan import Tally, scan
O = DATA / "hosp/us"; MAXB, MAXU = 600_000_000, 8_000_000_000

def claims(x):
    x = str(x if x is not None else "").strip().replace(",", "")
    try: return int(float(x))
    except ValueError: return -1 if x else 0        # -1: "1 through 10"

class Keep(Tally):
    def __init__(s): super().__init__(); s.rows = []; s.k = dict(med_any=0, med_small=0, med_11=0, dollar=0, not_dollar=0, plan_rows=0); s.cur = None; s.er = []
    def row(s, desc, code, payer, plan, gross, cash, neg, pct, algo, lo, hi, med, p10, p90, cnt, first=True, method=None):
        super().row(desc, code, payer, plan, gross, cash, neg, pct, algo, lo, hi, med, p10, p90, cnt, first, method)
        if not payer: return
        s.k["plan_rows"] += 1; s.k["dollar"] += neg is not None; s.k["not_dollar"] += neg is None and (pct is not None or bool(algo))
        if med is None: return
        s.k["med_any"] += 1; n = claims(cnt)
        if n < 11: s.k["med_small"] += 1; return
        s.k["med_11"] += 1; cpt, setting, cls, mod = s.cur
        s.rows.append([cpt[0] if cpt else "", code if not cpt else "", setting, cls, str(mod or ""), str(payer)[:60], str(plan or "")[:60], gross, cash, neg, pct, 1 if algo else 0, med, p10, p90, n, str(method or "")[:40], desc[:60]])

def one(i, r):
    out = O / f"{i:03d}.json.gz"
    if out.exists(): return
    f = O / f"tmp_{i:03d}"; t = time.time(); res = dict(i=i, **r)
    try:
        c = subprocess.run(["curl", "-s", "-L", "-m", "1200", "--max-filesize", str(MAXB), "-A", "ResearchClient/1.0", "-o", str(f), "-w", "%{http_code} %{size_download}", r["url"].replace(" ", "%20")], capture_output=True, text=True, creationflags=0x08000000)
        res.update(curl=c.returncode, http=c.stdout)
        if c.returncode == 63 or (f.exists() and f.stat().st_size > MAXB): res["skip"] = "too big"
        elif c.returncode or not c.stdout.startswith("200"): res["skip"] = "not readable"
        else:
            b = f.open("rb").read(300); res["bytes"] = f.stat().st_size
            if b[:2] == b"PK" and max(z.file_size for z in zipfile.ZipFile(f).infolist()) > MAXU: res["skip"] = "too big"
            elif b.lstrip()[:1] == b"<": res["skip"] = "a web page, not a file"
            else: T = Keep(); m = scan(str(i), f, T); m.pop("name"); res.update(scan=m, k=T.k, rows=T.rows)
    except Exception as e: res["skip"] = f"error {type(e).__name__}: {str(e)[:160]}"
    finally:
        try: f.unlink()
        except OSError: pass
    with gzip.open(out, "wt", encoding="utf8") as g: json.dump(res, g)
    print(i, r["group"], r["name"][:40], res.get("skip") or dict(rows=res["scan"]["rows"], kept=len(res["rows"]), P2=res["scan"]["P2"], C1=res["scan"]["C1"]), f"{time.time() - t:.0f}s", flush=True)

GOV = r"medicare|medicaid|advantage|\bchip\b|husky|\bstar\b|tenncare|badger|mychoice|worker|\bauto\b|tricare|veteran|\bva\b|champus|dual|senior|\bmcr\b|\bmcd\b|snp"
FAM = [("Aetna", "aetna"), ("Anthem and Blue Cross", "anthem|bcbs|blue cross|blue shield|empire|bluecross|\bbc\b|\bblue"), ("Cigna", "cigna"), ("United", "united|\buhc|\bumr\b|oxford")]


def table():
    """one line per hospital, and all kept rows"""
    import numpy as np, pandas as pd
    C = "cpt code setting cls mod payer plan gross cash neg pct algo med p10 p90 n method desc".split(); H, R = [], []
    for f in sorted(O.glob("[0-9]*.json.gz")):
        with gzip.open(f, "rt", encoding="utf8") as g: d = json.load(g)
        s = d.get("scan") or {}; H.append(dict(i=d["i"], group=d["group"], name=d["name"], skip=d.get("skip"), date=s.get("last_updated_on"), **(d.get("k") or {}), **{k: s.get(k) for k in "rows P1 P2 M1 M2 Q1 Q2 C1 N1 A1".split()}))
        if d.get("rows"): t = pd.DataFrame(d["rows"], columns=C); t.insert(0, "i", d["i"]); R.append(t)
    H = pd.DataFrame(H); R = pd.concat(R, ignore_index=True)
    for c in "gross cash neg pct med p10 p90".split(): R[c] = pd.to_numeric(R[c].astype(str).str.replace(",", ""), errors="coerce"); R.loc[R[c] >= 9_999_999, c] = np.nan if c != "pct" else R[c]      # 999999999 is a placeholder (G208)
    w = (R.payer + " " + R.plan).str.lower(); R["com"] = ~w.str.contains(GOV, regex=True); R["fam"] = None
    for k, p in FAM[::-1]: R.loc[w.str.contains(p, regex=True), "fam"] = k
    R["use"] = (R.cls != "professional") & R["mod"].isin(["", "0", "None"]) & (R.setting != "inpatient") & R.cpt.str.fullmatch(r"\d{5}|[A-Z]\d{4}") & (R.med > 0); return H, R.merge(H[["i", "group"]], on="i")


def summary():
    import numpy as np, pandas as pd
    H, R = table(); U = R[R.use & R.com].copy(); rng = np.random.default_rng(401)
    def mid(v, g, f=np.median):
        t = pd.DataFrame(dict(v=v, g=g)).dropna()
        if not len(t): return None
        L = [x.v.values for _, x in t.groupby("g")]; b = [f(np.concatenate([L[i] for i in rng.integers(0, len(L), len(L))])) for _ in range(2000)]; return [round(float(x), 3) for x in (f(t.v), *np.quantile(b, [.025, .975]))]
    G = H.set_index("i").group; out = dict(files=len(H), read=int(H.skip.isna().sum()), left_out=H.skip.dropna().str.slice(0, 24).value_counts().to_dict(), groups=int(H[H.skip.isna()].group.nunique()))
    a = U[U.neg > 0].assign(r=lambda d: d.med / d.neg); q = a.groupby("i").r.agg(n="size", near=lambda x: ((x >= .9) & (x <= 1.1)).mean(), twice=lambda x: (x > 2).mean(), half=lambda x: (x < .5).mean()); q = q[q.n >= 20]
    out["C1"] = dict(hospitals=len(q), rows=int(q.n.sum()), **{k: mid(q[k], G.reindex(q.index)) for k in ("near", "twice", "half")})
    b = U[U.cpt.str.fullmatch(r"[78]\d{4}") & (U.cash > 0) & ~U.method.str.lower().str.contains("case|per diem|day")].assign(low=lambda d: d.cash < d.med, low10=lambda d: d.cash < d.p10); q = b.groupby("i").agg(n=("low", "size"), low=("low", "mean"), low10=("low10", "mean")); q = q[q.n >= 20]
    out["C2"] = dict(hospitals=len(q), rows=int(q.n.sum()), low=mid(q.low, G.reindex(q.index)), low10=mid(q.low10, G.reindex(q.index)), over_quarter=mid((q.low > .25).astype(float), G.reindex(q.index), np.mean), over_half=mid((q.low > .5).astype(float), G.reindex(q.index), np.mean))
    e = U[(U.cpt == "99284") & U.fam.notna()].sort_values("n", ascending=False).drop_duplicates(["i", "fam"]); out["C3"] = {k: dict(hospitals=len(x), claims=int(x.n.sum()), low10=round(float(x.med.quantile(.1))), middle=round(float(x.med.median())), high10=round(float(x.med.quantile(.9)))) for k, x in e.groupby("fam")}
    h = H[H.skip.isna()]; out["C4"] = {k: int((h[k] > 0).sum()) for k in "P1 P2 M1 M2 Q1 Q2 C1 N1 A1".split()}; z = h[h.not_dollar > 0]; out["C5"] = dict(price_by_formula=len(z), of_these_no_paid_amount=int((z.med_any == 0).sum()))
    return out, H, R, U


def partd(H, R, seen=(22, 28), codes=r"[78]\d{4}"):
    """part D: under a contract for a share of the bill, can the paid amount be right?"""
    import numpy as np, pandas as pd
    R = R.copy(); top = R[R.pct > 0].groupby("i").pct.max(); R.loc[R.i.isin(top[top <= 1.5].index), "pct"] *= 100      # some hospitals write 0.8058 for 80.58% (found by the second count, G209)
    x = R[R.use & R.cpt.str.fullmatch(codes) & (R.pct > 0) & (R.pct <= 100) & (R.gross > 0) & ~R.method.str.lower().str.contains("case|per diem|day")].copy(); f = x.med / x.gross
    x["d1"], x["d2"], x["d3"] = f > 1.01, (f / (x.pct / 100)).between(.9, 1.1), (f.sub(1).abs() <= .005) & (x.pct <= 95)
    q = x.groupby("i").agg(n=("d1", "size"), d1=("d1", "mean"), d2=("d2", "mean"), d3=("d3", "mean")).join(H.set_index("i")[["group", "name"]]); q = q[q.n >= 20]; m = q[~q.index.isin(seen)]
    rng = np.random.default_rng(402); L = [g for _, g in m.groupby("group")]; o = dict(hospitals=len(m), groups=len(L), rows=int(m.n.sum()))
    if len(L) > 1:
        B = [pd.concat([L[i] for i in rng.integers(0, len(L), len(L))]) for _ in range(2000)]
        for k, fn in (("d1", lambda t: t.d1.median()), ("d2", lambda t: t.d2.median()), ("d3", lambda t: t.d3.median()), ("d1_over_quarter", lambda t: (t.d1 > .25).mean())): v = [fn(b) for b in B]; o[k] = [round(float(z), 3) for z in (fn(m), *np.quantile(v, [.025, .975]))]
    return o, q, x


if __name__ == "__main__" and sys.argv[1] == "sum":
    o, H, R, U = summary(); o["D"], q, x = partd(H, R); print(json.dumps(o, indent=1)); print(q.round(3).to_string()); sys.exit()
if __name__ == "__main__":
    O.mkdir(exist_ok=True); S = json.loads((O / "sample.json").read_text()); w, of = int(sys.argv[2]), int(sys.argv[3])
    ids = [int(x) for x in sys.argv[4:]] or [i for i in range(len(S)) if i % of == w]
    for i in ids: one(i, S[i])
