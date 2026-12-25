"""Federal grants: every opportunity since 2016 with the whole history of its forecast dates, from the public Grants.gov service (Claude, 2026-12-25; plan: research/grants/PLAN.md).
python -m augur.grantget index     the list of all opportunities (a minute or two)
python -m augur.grantget details   one request each, four at a time, kept in parts; start it again and it goes on where it stopped"""
from __future__ import annotations
import gzip, json, sys, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA

D = DATA / "grants"; A = "https://api.grants.gov/v1/api/"; H = {"User-Agent": "ResearchClient/1.0", "Content-Type": "application/json"}
DATES = ("postingDateStr", "estSynopsisPostingDateStr", "estApplicationResponseDateStr", "estAwardDateStr", "estProjectStartDateStr", "responseDateStr", "archiveDateStr", "createTimeStampStr", "createdDate", "lastUpdatedDate", "fiscalYear", "estimatedFunding", "awardCeiling", "awardFloor", "numberOfAwards", "version")


def post(what, body, tries=5):
    for k in range(tries):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(A + what, data=json.dumps(body).encode(), headers=H), timeout=60).read())
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(3 * 2 ** k)


def index(size=2000):
    D.mkdir(parents=True, exist_ok=True); L = {}
    for st in ("forecasted", "posted", "closed", "archived"):
        n = 0
        while True:
            d = post("search2", dict(rows=size, startRecordNum=n, oppStatuses=st, keyword=""))["data"]; hits = d["oppHits"]
            for h in hits: L[h["id"]] = {**h, "status": st}
            n += len(hits)
            if not hits or n >= d["hitCount"]: break
        print(st, n, "of", d["hitCount"], flush=True)
    (D / "index.json").write_text(json.dumps(list(L.values())), encoding="utf8"); print("kept", len(L))


def small(d):
    """only the dates, sizes and kinds; the long texts are not needed"""
    f = lambda x: {k: x[k] for k in DATES if x and x.get(k) not in (None, "")} if x else None
    g = lambda x: dict(f(x), instr=[i["id"] for i in x.get("fundingInstruments") or []], act=[i["id"] for i in x.get("fundingActivityCategories") or []], elig=len(x.get("applicantTypes") or []), chars=len(x.get("forecastDesc") or x.get("synopsisDesc") or "")) if x else None
    return dict(id=d.get("id"), num=d.get("opportunityNumber"), title=d.get("opportunityTitle"), ag=d.get("owningAgencyCode"), top=(d.get("topAgencyDetails") or {}).get("agencyCode"), cat=(d.get("opportunityCategory") or {}).get("category"), cfda=[c.get("cfdaNumber") for c in d.get("cfdas") or []], doc=d.get("docType"), rev=d.get("revision"), forecast=g(d.get("forecast")), synopsis=g(d.get("synopsis")), nf=d.get("forecastHistCount"), ns=d.get("synopsisHistCount"),
                hist=[dict(rev=h.get("revision"), title=h.get("opportunityTitle"), forecast=g(h.get("forecast")), synopsis=g(h.get("synopsis"))) for h in d.get("opportunityHistoryDetails") or []])


def details(first=2016, threads=4):
    L = [h for h in json.loads((D / "index.json").read_text(encoding="utf8"))]; yr = lambda h: int((h.get("openDate") or "01/01/1900")[-4:]); L = [h for h in L if yr(h) >= int(first)]; (D / "parts").mkdir(exist_ok=True); have = set()
    for p in (D / "parts").glob("*.gz"):
        try: have |= {json.loads(l)["key"] for l in gzip.open(p, "rt", encoding="utf8")}
        except EOFError: print("cut-off part", p.name)
    L = [h for h in L if h["id"] not in have]; L.sort(key=lambda h: (h["docType"] != "forecast", -int(h["id"]))); print("to fetch", len(L), "have", len(have), flush=True); t0, lock, n, bad = time.time(), threading.Lock(), 0, 0
    def one(h):
        try: return dict(key=h["id"], status=h["status"], **small(post("fetchOpportunity", dict(opportunityId=int(h["id"])))["data"]))
        except Exception as e: return dict(key=None, id=h["id"], err=type(e).__name__)
    for c in range(0, len(L), 1000):
        with ThreadPoolExecutor(int(threads)) as ex: R = list(ex.map(one, L[c:c + 1000]))
        ok = [r for r in R if r["key"]]; bad += len(R) - len(ok); n += len(ok); q = D / f"parts/{int(time.time())}.tmp"
        with gzip.open(q, "wt", encoding="utf8") as f: f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in ok)
        q.replace(q.with_suffix(".gz")); print(n, "of", len(L), "failed", bad, f"{time.time() - t0:.0f} s", flush=True)
        if len(ok) < 500 and len(R) == 1000: print("the site refuses, stopping"); return


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
