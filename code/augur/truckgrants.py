"""Federal truck safety grants that are never used, by state (F448).  python -m augur.truckgrants get | trans | count"""
import json, sys, time
from pathlib import Path
import pandas as pd
from augur import january25 as J
from augur.homeidle import TYPES
D = "AUGUR_DATA/truckgrants/"
F = ["Award ID", "Recipient Name", "Start Date", "End Date", "Award Amount", "Total Outlays", "Description", "Base Obligation Date", "Recipient Location", "CFDA Number"]


def get():
    R = []
    for n in ("20.232", "20.237", "20.218"):
        for y in range(2019, 2027):
            p = 1
            while True:
                j = J.ask(dict(filters=dict(award_type_codes=TYPES, program_numbers=[n], time_period=[dict(start_date=f"{y - 1}-10-01", end_date=f"{y}-09-30", date_type="new_awards_only")]), fields=F, limit=100, page=p, sort="Award Amount", order="desc", subawards=False)); R += [dict(x, listing=n, fy=y) for x in j["results"]]
                if not j["page_metadata"]["hasNext"]: break
                p += 1
            print(n, y, len(R), flush=True)
    json.dump(R, open(D + "aw.json", "w"))


def trans():
    """every change of the promise of each grant signed since October 1, 2018"""
    import concurrent.futures as cf, requests
    f = Path(D + "trans.json"); K = json.loads(f.read_text()) if f.exists() else {}; w = [x for x in json.load(open(D + "aw.json")) if (x["Base Obligation Date"] or "") >= "2018-10-01" and x["generated_internal_id"] not in K]; print(len(w), flush=True)
    def one(x):
        R, p = [], 1
        while True:
            for k in range(6):
                try:
                    r = requests.post("https://api.usaspending.gov/api/v2/transactions/", json=dict(award_id=x["generated_internal_id"], limit=100, page=p, sort="action_date", order="asc"), headers={"User-Agent": "ResearchClient/1.0"}, timeout=90)
                    if r.ok: break
                except requests.RequestException: pass
                time.sleep(4 * (k + 1))
            j = r.json(); R += [(t["action_date"], t["federal_action_obligation"], t["action_type_description"]) for t in j["results"]]
            if not j["page_metadata"]["hasNext"]: break
            p += 1
        K[x["generated_internal_id"]] = R
    with cf.ThreadPoolExecutor(2) as ex:
        for n, _ in enumerate(ex.map(one, w)):
            if n % 100 == 0: print(n, time.strftime("%H:%M:%S"), flush=True); f.write_text(json.dumps(K))
    f.write_text(json.dumps(K)); print("done", len(K))


OTHER = r"UNIV|COLLEGE|CITY|COUNTY|VILLAGE|\bINC\b|ASSOCIATION|ALLIANCE|FOUNDATION|NATIONAL|INSTITUTE|OBXTEK|TRUCKERS|REGENTS"


def table():
    """one row per grant: given (highest running total of promises), promised now, paid, unused"""
    K = json.loads(Path(D + "trans.json").read_text()); O = []
    for x in json.load(open(D + "aw.json")):
        t = sorted(K.get(x["generated_internal_id"], []), key=lambda r: r[0]); s, top, by = 0, 0, {}
        if not t or t[0][0] < "2018-10-01": continue
        for a, m, _ in t: by[a] = by.get(a, 0) + (m or 0)
        for a in sorted(by): s += by[a]; top = max(top, s)
        O.append(dict(id=x["Award ID"], listing=x["listing"], name=x["Recipient Name"], st=(x["Recipient Location"] or {}).get("state_code"), signed=t[0][0], end=x["End Date"], given=round(top, 2), promised=round(s, 2), paid=x["Total Outlays"], norecord=x["Total Outlays"] is None, taken=round(top - s, 2), last=max(by)))
    d = pd.DataFrame(O); d["paid"] = pd.to_numeric(d.paid).fillna(0); d["unused"] = d.given - d.paid; d["state"] = ~d.name.str.contains(OTHER, regex=True); d["fy"] = (pd.to_datetime(d.signed) + pd.offsets.DateOffset(months=3)).dt.year
    return d[(d.given > 0) & ~((d.listing == "20.232") & (d.fy == 2022) & (d.end <= "2025-09-30"))]  # addendum 2


def count():
    d = table(); pd.set_option("display.width", 220, "display.max_rows", 200); done = d[d.end <= "2025-09-30"]; sep = d[d.end == "2026-09-30"]
    a = lambda g: pd.Series(dict(grants=len(g), given=g.given.sum(), paid=g.paid.sum(), unused=g.unused.sum(), percent=100 * g.unused.sum() / max(g.given.sum(), 1), norecord=100 * g.norecord.mean())).round(1)
    print("finished"); print(done.groupby("listing").apply(a).to_string()); print(done.groupby(["listing", "fy"]).apply(a).to_string()); print("ended Sept 30, 2026"); print(sep.groupby("listing").apply(a).to_string())
    c = d[(d.listing != "20.218") & d.state]; s = c[c.end <= "2025-09-30"].groupby("st").apply(a).add_prefix("done_").join(c[c.end == "2026-09-30"].groupby("st").apply(a).add_prefix("sep26_"), how="outer").fillna(0); b = c[(c.end <= "2025-09-30") | (c.end == "2026-09-30")].groupby("st").apply(a); s["both_given"], s["both_unused"], s["both_percent"] = b.given, b.unused, b.percent
    print(s[["done_grants", "done_given", "done_unused", "done_percent", "sep26_grants", "sep26_given", "sep26_unused", "sep26_percent", "both_percent"]].sort_values("both_percent", ascending=False).to_string()); s.to_csv("research/truckgrants/states.csv", lineterminator="\n"); d.to_csv(D + "grants.csv", index=False)
    print(c[(c.end <= "2026-09-30")].sort_values("unused", ascending=False).head(40)[["st", "name", "listing", "id", "signed", "end", "given", "paid", "taken", "unused"]].to_string())


if __name__ == "__main__": dict(get=get, trans=trans, count=count)[sys.argv[1]]()
