"""F476: FEMA grants for flood protection projects that Congress named (award numbers EMx-YEAR-PD-n), by the programme name USAspending shows. Plan: research/floodnames/PLAN.md.
python -m augur.floodnames get | count"""
import json, os, sys, time, urllib.request
import pandas as pd

W = "AUGUR_DATA/namedmoney/"; A = "https://api.usaspending.gov/api/v2/"; RIGHT = {"97.047", "97.143"}


def ask(path, body=None):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(A + path, json.dumps(body).encode() if body else None, {"Content-Type": "application/json", "User-Agent": "ResearchClient/1.0"}), timeout=120))
        except Exception as e: print(path[:50], str(e)[:60], flush=True); time.sleep(8 * (k + 1))
    raise SystemExit("no answer")


def get():
    ids = {}
    for tc in (["02", "03", "04", "05"], ["F001", "F002"]):
        for cf in ("97.042", "97.044", "97.047", "97.143", "97.039", "97.029", "97.052"):
            if cf == "97.044" and tc[0] == "02": spans = [("2023-10-01", "2024-12-31"), ("2025-10-01", "2026-12-31")]
            else: spans = [("2021-10-01", "2023-12-31"), ("2024-01-01", "2024-12-31"), ("2025-01-01", "2026-12-31")]
            for a, b in spans:
                p = 1
                while True:
                    d = ask("search/spending_by_award/", dict(filters=dict(award_type_codes=tc, program_numbers=[cf], time_period=[dict(start_date=a, end_date=b, date_type="new_awards_only")]), fields=["Award ID", "Recipient Name", "Award Amount", "Total Outlays", "generated_internal_id"], limit=100, page=p, sort="Award Amount", order="desc"))
                    for x in d["results"]:
                        if "-PD-" in x["Award ID"]: ids[x["generated_internal_id"]] = x
                    if not d["page_metadata"]["hasNext"] or p >= 60: break
                    p += 1; time.sleep(.6)
                print(tc[0], cf, a, p, len(ids), flush=True)
    F = W + "floodnames.json"; done = json.load(open(F)) if os.path.exists(F) else {}
    for i, x in ids.items():
        if i in done: continue
        d = ask("awards/" + i + "/"); done[i] = dict(x, title=d["description"], names={c["cfda_number"]: c["federal_action_obligation_amount"] for c in d["cfda_info"]}, notice=(d.get("funding_opportunity") or {}).get("goals"), signed=d["date_signed"], end=d["period_of_performance"]["end_date"]); json.dump(done, open(F, "w")); time.sleep(.5)
    print(len(done))


def count():
    d = pd.DataFrame(json.load(open(W + "floodnames.json")).values()); d["year"] = d["Award ID"].str[4:8]; d["amt"] = d["Award Amount"]; d["ok"] = d.names.map(lambda n: sum(v for k, v in n.items() if k in RIGHT)); d["all"] = d.names.map(lambda n: sum(n.values())); d["wrong"] = d.ok < d["all"] / 2
    r = {}
    for y, q in d.groupby("year"):
        s = {}
        for n in q.names:
            for k, v in n.items(): s[k] = round(s.get(k, 0) + v)
        r[y] = dict(grants=len(q), dollars=round(q.amt.sum()), misnamed=int(q.wrong.sum()), misnamed_dollars=round(q[q.wrong].amt.sum()), by_name=s, titles=q.title.str.upper().str[:60].value_counts().to_dict(), paid=round(q["Total Outlays"].fillna(0).sum()), notices=q[q.notice.fillna("").str.contains("PRE-DISASTER")].wrong.value_counts().to_dict(), signed=[q.signed.min(), q.signed.max()], connecticut=q[q["Recipient Name"].str.startswith("EMERGENCY SERVICES AND PUBLIC")][["Award ID", "amt", "names", "Total Outlays"]].values.tolist())
        r[y]["notices"] = {str(k): v for k, v in r[y]["notices"].items()}
    print(json.dumps(r, indent=1)); json.dump(r, open("research/floodnames/audit.json", "w"), indent=1)


if __name__ == "__main__": dict(get=get, count=count)[sys.argv[1]]()
