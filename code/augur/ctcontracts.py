"""Connecticut's public contract board: every contract with its end date.  python -m augur.ctcontracts get | details"""
import json, sys, time
from pathlib import Path
from .paths import DATA
import pandas as pd
import requests
D = DATA / "ctcontracts"; U = "https://webprocure.proactiscloud.com/wp-full-text-search/search/contracts"


def get():
    R, a, hits = {}, 0, 1
    while a < hits:
        for k in range(5):
            try:
                r = requests.get(U, params=dict(customerid=51, q="*", f="", sort="r", **{"from": a}), headers={"User-Agent": "ResearchClient/1.0"}, timeout=60)
                if r.ok: break
            except requests.RequestException: pass
            time.sleep(10 * (k + 1))
        j = r.json(); hits = j["hits"]; n = len(j["records"])
        for x in j["records"]: R[x["id"]] = x
        if a == 0: print("hits", hits, "per page", n, [(f if isinstance(f, str) else str(f)[:200]) for f in (j.get("facets") or [])][:8], flush=True)
        if not n: break
        a += n; time.sleep(1.2)
    (D / f"board_{time.strftime('%Y%m%d')}.json").write_text(json.dumps(R)); print("got", len(R), "of", hits)


KEEP = ["contractId", "number", "title", "description", "status", "maxValue", "hideContractValue", "cumulativeExpendedValue", "issuedDate", "awardDate", "effectiveDate", "expirationDate", "potentialFinalExpirationDate", "createdDate", "updatedDate", "isExtension", "extension", "emergencyContract", "cooperativeContract", "ispiggyback", "multiContractorContract", "version", "parentContractId", "masterContractId"]


def details():
    """each contract's own page, without people's names, phones or e-mails"""
    import concurrent.futures as cf
    ids = json.loads(sorted(D.glob("board_*.json"))[-1].read_text()); f = D / "details.json"; K = json.loads(f.read_text()) if f.exists() else {}; w = [i for i in ids if i not in K]; print(len(w), flush=True)
    def one(i):
        for k in range(5):
            try:
                r = requests.get(f"https://webprocure.proactiscloud.com/wp-contract/public/contract/{i}", params=dict(customerId=51), headers={"User-Agent": "ResearchClient/1.0"}, timeout=60)
                if r.ok: break
                if r.status_code in (404, 403): K[i] = dict(error=r.status_code); return
            except requests.RequestException: pass
            time.sleep(8 * (k + 1))
        else: return
        j = r.json(); x = {k: j.get(k) for k in KEEP}; x["type"] = ((j.get("contractType") or {}).get("description") or "").strip(); x["agency"] = (j.get("borg") or {}).get("borgName"); x["supplier"] = (j.get("supplier") or {}).get("name"); x["other"] = {k: v for k, v in j.items() if k not in KEEP and ("custom" in k.lower() or "amend" in k.lower() or "commod" in k.lower())}; x["keys"] = len(j); K[i] = x; time.sleep(.6)
    with cf.ThreadPoolExecutor(2) as ex:
        for n, _ in enumerate(ex.map(one, w)):
            if n % 100 == 0: print(n, time.strftime("%H:%M:%S"), flush=True); f.write_text(json.dumps(K))
    f.write_text(json.dumps(K)); print("done", len(K))


def table(f=None):
    f = f or sorted(D.glob("board_*.json"))[-1]; O = []
    for x in json.loads(Path(f).read_text()).values():
        O.append(dict(id=x["id"], number=x["number"], title=x["title"], firm=x.get("supplierName"), firms=len(x.get("allSuppliers") or []), agency=x.get("borgName"), start=x.get("effectiveDate"), end=x.get("expirationDate"), issued=x.get("issuedDate"), status=x.get("status"), coop=x.get("isCooperativeContract"), piggy=x.get("ispiggyback")))
    d = pd.DataFrame(O)
    for c in ("start", "end", "issued"): d[c] = pd.to_datetime(d[c], unit="ms", errors="coerce").dt.date
    return d


if __name__ == "__main__": dict(get=get, details=details)[sys.argv[1]]()
