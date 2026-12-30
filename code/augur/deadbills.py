"""F603: does the text of a dead Connecticut bill become law the next year? Plan: research/deadbills/PLAN.md
get <year> ...   file copies, acts, roll calls and committee report names from the General Assembly's open archive (one connection per call)"""
import sys, re, json, ftplib, time
from pathlib import Path
from .paths import DATA
D = DATA / "deadbills"


def listing(f, path):
    L = []
    try: f.retrlines("LIST " + path, L.append)
    except ftplib.error_perm: return []
    return [(m[2], int(m[1])) for m in (re.match(r"\S+\s+\S+\s+(\d+)\s+(.+)$", x) for x in L) if m]


def last(d, use):
    """file copies: the last one of each bill; roll calls: the last one on each House or Senate bill (all that the study reads)"""
    if d.startswith("act"): return use
    K = {}
    for n, size in sorted(use):
        m = re.match(r"\d{4}([HS]B)-0*(\d+)-R(\d+)", n, re.I) if d == "fc" else re.search(r"-R00([HS]B)0*(\d+)()-", n, re.I)
        if m: K.setdefault((m[1].upper(), m[2]), []).append((int(m[3] or 0), n, size))
    return [max(v)[1:] for v in K.values()]


def door():
    for k in range(6):
        try: f = ftplib.FTP("ftp.cga.ct.gov", timeout=60); f.login(); return f
        except (OSError, EOFError, ftplib.error_temp): time.sleep(60 * (k + 1))
    raise SystemExit("the archive does not answer")


def get(*years):
    f = door()
    for y in years:
        for k in range(8):
            try: f = year(f, y); break
            except (OSError, EOFError, ftplib.error_temp) as ex: print("again", y, repr(ex)[:80], flush=True); time.sleep(30); f = door()
    f.quit()


def year(f, y):
    if True:
        idx = {}
        for d in ("fc", "act/pa", "act/sa", "vote/h", "vote/s", "jfr/h", "jfr/s"):
            htm = [x for x in listing(f, f"{y}/{d}") if x[0].lower().endswith(".htm")]; pdf = [x for x in listing(f, f"{y}/{d}/pdf") if x[0].lower().endswith(".pdf")]
            use, sub = (htm, d) if len(htm) >= .9 * len(pdf) else (pdf, d + "/pdf"); idx[d] = [sub, use]; idx[d + " other"] = [len(htm), len(pdf)]
            if d.startswith("jfr"): continue                                                                    # names only: they carry the bill and the committee
            out = D / y / d.replace("/", "_"); out.mkdir(parents=True, exist_ok=True)
            for n, size in last(d, use):
                p = out / n
                if p.exists() and p.stat().st_size == size: continue
                for k in range(3):
                    try:
                        with open(p, "wb") as g: f.retrbinary(f"RETR {y}/{sub}/{n}", g.write)
                        break
                    except (ftplib.error_temp, OSError, EOFError): time.sleep(15); f = door()
                else: print("LOST", y, n, flush=True)
            print(y, d, sub, len(use), len(last(d, use)), flush=True)
        (D / y / "index.json").write_text(json.dumps(idx))
    return f


def web(y="2026"):
    """the archive's folder 2026/fc/pdf still holds the files of 2025 (seen December 30, 2026): take the last file copy of each bill from the website's document folder, by the file numbers in bill_history.csv"""
    import csv, requests
    L, all_ = {}, []
    for x in csv.DictReader(open(D / y / "bill_history.csv", encoding="utf-8-sig")):
        n, b = (x["qual1"] or "").strip(), x["bill_num"].strip()
        if x["act_desc"].strip() == "FILE NO." and n.isdigit() and re.match(r"[HS]B\d+$", b): L[b] = max(L.get(b, 0), int(n)); all_.append((b, int(n)))
    s = requests.Session(); s.headers["User-Agent"] = "ResearchClient/1.0"; got = 0; name = lambda b, n: f"{y}{b[:2]}-{b[2:].zfill(5)}-R{n:06d}-FC.PDF"
    for b, n in sorted(L.items()):
        p = D / y / "fc" / name(b, n)
        if not p.exists():
            r = s.get(f"https://www.cga.ct.gov/{y}/FC/PDF/{p.name}", timeout=60); time.sleep(.25)
            if r.status_code in (403, 429): raise SystemExit(f"refused: {r.status_code}")
            if r.status_code != 200 or r.content[:4] != b"%PDF": print("MISSING", p.name, r.status_code, flush=True); continue
            p.write_bytes(r.content)
        got += 1
    f = D / y / "index.json"; idx = json.loads(f.read_text()); idx["fc"] = ["web", [(name(b, n), 0) for b, n in all_ if (D / y / "fc" / name(b, L[b])).exists()]]; f.write_text(json.dumps(idx)); print(len(L), "bills with a file copy,", got, "fetched")


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
