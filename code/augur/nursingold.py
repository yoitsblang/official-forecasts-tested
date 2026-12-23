"""Old copies of the government's nursing home files (star ratings, citations) kept by the Internet Archive. python -m augur.nursingold
One request at a time with a pause; a file already here is not fetched again."""
import gzip, sys, time, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA

ROOT = DATA / "nursing"; OLD = ROOT / "old"; UA = {"User-Agent": "ResearchClient/1.0"}


def get(u, t=300):
    for k in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r: return r.read()
        except Exception as e:
            print("  retry", k, str(e)[:90], flush=True)
            if "404" in str(e) and k: return None
            time.sleep(30 * (k + 1))


if __name__ == "__main__":
    OLD.mkdir(parents=True, exist_ok=True)
    for kind in ("ProviderInfo", "HealthCitations", "SurveySummary"):
        q = "https://web.archive.org/cdx/search/cdx?url=data.cms.gov/provider-data/sites/default/files/resources/&matchType=prefix&filter=original:.*" + kind + ".*&filter=statuscode:200&collapse=urlkey&fl=timestamp,original,length&limit=1000"
        L = []
        for k in range(12):
            b = get(q); L = [l.split(" ") for l in (b or b"").decode("utf8", "replace").splitlines() if l[:2] == "20" and l.count(" ") == 2]
            if L: break
            time.sleep(60)
        (ROOT / f"cdx_{kind}.txt").write_text("\n".join(" ".join(l) for l in L)); print(kind, len(L), flush=True)
        want = ["Nov2024", "May2023", "Jul2025", "Mar2021", "Apr2022", "Sep2026", "Aug2026", "Jan2023"]; L = sorted(L, key=lambda l: next((i for i, w in enumerate(want) if w in l[1]), 99)); L = [l for l in L if kind != "HealthCitations" or any(w in l[1] for w in want)]
        for t, u, n in L:
            f = OLD / u.rsplit("/", 1)[1]
            if f.exists() or not f.name.endswith(".csv"): continue
            b = get(f"https://web.archive.org/web/{t}id_/{u}", 900)
            if b and b[:2] == b"\x1f\x8b": b = gzip.decompress(b)
            if b and b[:200].count(b",") > 5: f.write_bytes(b); print(time.strftime("%H:%M:%S"), f.name, len(b), flush=True)
            else: print("BAD", f.name, (b or b"")[:80], flush=True)
            time.sleep(4)
    print("ALL DONE")
