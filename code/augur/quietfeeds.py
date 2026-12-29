"""F488: states whose inspection records stop in EPA's national files. Rules: research/quietfeeds/PLAN.md.
python -m augur.quietfeeds list | get | count   (reads single members out of EPA's zip files, so little is downloaded)"""
import collections, csv, io, json, os, re, sys, urllib.request, zipfile
D = "AUGUR_DATA/quiet/"; B = "https://echo.epa.gov/files/echodownloads/"; H = {"User-Agent": "ResearchClient/1.0"}

class Far(io.RawIOBase):
    """A web file that can be read in pieces."""
    def __init__(s, u): s.u, s.p, s.n = u, 0, int(urllib.request.urlopen(urllib.request.Request(u, headers=H, method="HEAD"), timeout=60).headers["Content-Length"])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def readinto(s, b):
        if s.p >= s.n: return 0
        r = urllib.request.urlopen(urllib.request.Request(s.u, headers={**H, "Range": f"bytes={s.p}-{min(s.p + len(b), s.n) - 1}"}), timeout=120)
        if r.status != 206: raise OSError("no ranges")
        d = r.read(); b[:len(d)] = d; s.p += len(d); return len(d)

def members(z, take=()):
    f = zipfile.ZipFile(io.BufferedReader(Far(B + z), 4 << 20)); [print(z, i.filename, i.file_size, i.compress_size, i.date_time[:3]) for i in f.infolist()] if not take else None
    for t in take:
        with f.open(t) as a, open(D + os.path.basename(t), "wb") as b:
            while (x := a.read(1 << 20)): b.write(x)
        print("got", t, os.path.getsize(D + os.path.basename(t)))

if __name__ == "__main__" and sys.argv[1] == "list": os.makedirs(D, exist_ok=True); [members(z) for z in ("npdes_downloads.zip", "rcra_downloads.zip", "ICIS-AIR_downloads.zip")]

FILES = {"air": ("AUGUR_DATA/air/ICIS-AIR_FCES_PCES.csv", "PGM_SYS_ID", "ACTIVITY_ID", "STATE_EPA_FLAG", "ACTUAL_END_DATE"),
         "water": (D + "NPDES_INSPECTIONS.csv", "NPDES_ID", "ACTIVITY_ID", "STATE_EPA_FLAG", "ACTUAL_END_DATE"),
         "waste": (D + "RCRA_EVALUATIONS.csv", "ACTIVITY_LOCATION", None, "EVALUATION_AGENCY", "EVALUATION_START_DATE")}
PLACES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC PR".split())

def table(k):
    """Inspections by state (EPA's own left out), by month. One record number counts once."""
    path, sid, act, flag, date = FILES[k]; t = collections.defaultdict(collections.Counter); seen = set(); flags = collections.Counter(); bad = 0
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            d = r[date] or r.get("ACTUAL_BEGIN_DATE") or ""
            m = re.match(r"(\d\d)[/-](\d\d)[/-](\d{4})", d)
            if not m: bad += 1; continue
            y = int(m[3]); st = r[sid][:2]
            if y < 2021: continue
            fl = r[flag].strip(); flags[fl] += 1
            if fl in ("E", "X", "C", "N", "J", "T") if k == "waste" else fl == "E": continue
            key = hash((st, r[act])) if act else hash((r["ID_NUMBER"], r["EVALUATION_IDENTIFIER"], d, fl))
            if key in seen: continue
            seen.add(key); t[st][f"{y}-{m[1]}"] += 1
    return t, flags, bad

def win(c, y, ms): return sum(c[f"{y}-{m:02d}"] for m in ms)

def count():
    out = {}
    for k in FILES:
        t, fl, bad = table(k); out[k] = {s: dict(sorted(c.items())) for s, c in t.items() if s in PLACES}
        print("\n" + k, "flags", dict(fl), "no date", bad)
        for name, ms in (("Jul-Sep", (7, 8, 9)), ("Apr-Jun", (4, 5, 6))):
            rows = sorted((win(c, 2026, ms) / a, s, a, win(c, 2026, ms)) for s, c in t.items() if s in PLACES and (a := (win(c, 2024, ms) + win(c, 2025, ms)) / 2) >= 15)
            print(name, "states", len(rows), "middle ratio", round(rows[len(rows) // 2][0], 2), "| quiet", [(s, a, n) for q, s, a, n in rows if q < .10], "| slow", [(s, a, n) for q, s, a, n in rows if .10 <= q < .35], "| CT", [(a, n) for q, s, a, n in rows if s == "CT"])
    json.dump(out, open(D + "months.json", "w"))

if __name__ == "__main__" and sys.argv[1] == "count": count()
