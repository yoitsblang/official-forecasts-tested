"""F431: pandemic block grants (CDBG-CV) at the end of their six years. python -m augur.cvgrants get | count | save
F001/F002: grants whose newest record has the new type code (Texas, Elkhart). The usual codes 02 to 05 miss them; found by the second count."""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
D = DATA / "cvgrants"; OUT = Path("research/cvgrants")
FL = ["Award ID", "Recipient Name", "Start Date", "End Date", "Award Amount", "Total Outlays", "COVID-19 Obligations", "COVID-19 Outlays", "Place of Performance State Code", "CFDA Number", "Last Modified Date", "generated_internal_id"]

def post(p, b):
    r = urllib.request.Request("https://api.usaspending.gov/api/v2/" + p, json.dumps(b).encode(), {"Content-Type": "application/json", "User-Agent": "ResearchClient/1.0"})
    for k in range(3):
        try: return json.load(urllib.request.urlopen(r, timeout=60))
        except Exception as e:
            if k == 2: raise
            time.sleep(5)

def get():
    out = []
    for c in ("14.218", "14.228", "14.225"):
        f = dict(award_type_codes=["02", "03", "04", "05", "F001", "F002"], program_numbers=[c], def_codes=["L", "M", "N", "O", "P"], time_period=[dict(start_date="2020-03-01", end_date="2026-12-28")])
        n = post("search/spending_by_award_count/", dict(filters=f))["results"]["grants"]
        one = lambda p: post("search/spending_by_award/", dict(filters=f, fields=FL, limit=100, page=p, sort="Award Amount", order="desc"))["results"]
        with ThreadPoolExecutor(3) as x: rows = [r for q in x.map(one, range(1, n // 100 + 2)) for r in q]
        print(c, n, len(rows)); out += [dict(r, listing=c) for r in rows]
    (D / "awards.json").write_text(json.dumps(out), encoding="utf8")

def count(today="2026-12-28"):
    R = {r["Award ID"]: r for r in json.load(open(D / "awards.json", encoding="utf8"))}.values(); from collections import defaultdict
    n = lambda v: float(v or 0); T = []
    for r in R:
        o, p = n(r["Award Amount"]), n(r["COVID-19 Outlays"])          # the award amount: returned money is booked as a cut and never put back in the COVID-19 obligations
        if o <= 0 or not r["Award ID"].startswith("B-20"): continue      # B-19-DV-37-0001 is a disaster grant that carries the pandemic code by mistake
        T.append(dict(id=r["Award ID"], name=r["Recipient Name"], st=r["Place of Performance State Code"], c=r["listing"], end=r["End Date"], ob=o, out=p, left=round(o - p, 2)))
    T.sort(key=lambda t: -t["left"]); (D / "table.json").write_text(json.dumps(T, indent=0), encoding="utf8"); a = defaultdict(lambda: [0, 0.0, 0.0, 0])
    for t in T:
        for k in ("all", t["c"], t["c"] + (" ended" if (t["end"] or "9") < today else " open"), "CT" if t["st"] == "CT" else None):
            if k: b = a[k]; b[0] += 1; b[1] += t["ob"]; b[2] += t["left"]; b[3] += t["left"] >= .1 * t["ob"]
    for k, b in a.items(): print(f"{k:14} grants {b[0]:5} promised {b[1]/1e6:9.1f}M left {b[2]/1e6:8.1f}M {b[2]/b[1]:.1%} with 10%+ left {b[3]}")
    return T


def picture(img, k=10):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    T = [t for t in json.load(open(D / "table.json", encoding="utf8")) if t["id"].startswith("B-20")][:k][::-1]
    N = {"B-20-DW-17-0001": "Illinois", "B-20-DW-28-0001": "Mississippi", "B-20-DW-12-0001": "Florida", "B-20-DW-47-0001": "Tennessee", "B-20-DW-42-0001": "Pennsylvania", "B-20-UW-17-0001": "Cook County, IL", "B-20-MW-06-0523": "Los Angeles", "B-20-DW-35-0001": "New Mexico", "B-20-UW-32-0001": "Clark County, NV", "B-20-UW-36-0101": "Nassau County, NY"}
    mon = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    fig, a = plt.subplots(figsize=(11, 6)); fig.patch.set_facecolor("white"); y = range(len(T))
    a.barh(y, [t["out"] / 1e6 for t in T], color="#b9c4cc", height=.66, label="Paid out"); a.barh(y, [t["left"] / 1e6 for t in T], left=[t["out"] / 1e6 for t in T], color="#c8553d", height=.66, label="Not paid out by September 30, 2026")
    for i, t in enumerate(T): a.text(t["ob"] / 1e6 + 1, i, f"\\${t['left'] / 1e6:.1f}M left, until {mon[int(t['end'][5:7]) - 1]} {t['end'][:4]}", va="center", fontsize=11)
    a.set_yticks(y, [N[t["id"]] for t in T], fontsize=12); a.set_xticks([]); a.set_xlim(0, 132); a.legend(frameon=False, loc="lower right", fontsize=11)
    a.set_title("Pandemic block grants with the most money left", fontsize=14, loc="left")
    for s in ("top", "right", "bottom", "left"): a.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(img, dpi=130)

def save():
    """Public files: totals and one row per grant (public bodies only). Leaves out B-19-DV-37-0001, a disaster grant that carries the pandemic code by mistake."""
    import csv
    T = [t for t in json.load(open(D / "table.json", encoding="utf8")) if t["id"].startswith("B-20")]
    def cut(name, X): return {name: dict(grants=len(X), promised=round(sum(t["ob"] for t in X), 2), paid=round(sum(t["out"] for t in X), 2), left=round(sum(t["left"] for t in X), 2))}
    S = dict(paid_through="2026-09-30", nothing_left=sum(t["left"] < 1 for t in T), ten_percent_or_more_left=sum(t["left"] >= .1 * t["ob"] for t in T))
    S["by_end_date"] = {**cut("until 2026-06-02", [t for t in T if t["end"] <= "2026-06-02"]), **cut("2026-06-03 to 2026-09-30", [t for t in T if "2026-06-02" < t["end"] <= "2026-09-30"]),
        **cut("2026-10-01 to 2026-12-27", [t for t in T if "2026-09-30" < t["end"] <= "2026-12-27"]), **cut("later", [t for t in T if t["end"] > "2026-12-27"])}
    S.update(cut("all", T)); S.update(cut("Connecticut", [t for t in T if t["st"] == "CT"])); S.update(cut("ten largest leftovers", T[:10]))
    (OUT / "summary.json").write_text(json.dumps(S, indent=1), encoding="utf8", newline="\n")
    with open(OUT / "grants.csv", "w", newline="", encoding="utf8") as h:
        w = csv.writer(h); w.writerow("grant,recipient,state,end_date,promised,paid_by_2026_09_30,left".split(","))
        for t in T: w.writerow([t["id"], t["name"], t["st"], t["end"], t["ob"], round(t["out"], 2), t["left"]])
    print(json.dumps(S, indent=1))

def asleep(img=None):
    """Grants with 10% or more left and nothing paid in the government years 2025 and 2026 (history files: awards/funding per grant, last month of each year). Writes asleep.csv, draws the ones still open."""
    import csv
    T = json.load(open(D / "table.json", encoding="utf8")); H = {}
    for f in ("history.json", "history_small.json", "history_ended.json"): H.update(json.load(open(D / f)))
    last = lambda i, y: max((H[i].get(str(y)) or {"0": 0}).items(), key=lambda a: int(a[0]))[1]
    A = [t for t in T if t["left"] >= .1 * t["ob"] and abs(last(t["id"], 2025)) + abs(last(t["id"], 2026)) < 1]; O = [t for t in A if t["end"] >= "2026-12-28"]
    for t in A: t["y"] = max([int(k) for k in H[t["id"]] if last(t["id"], k) > 1], default=None)
    with open(OUT / "asleep.csv", "w", newline="", encoding="utf8") as h:
        w = csv.writer(h); w.writerow("grant,recipient,state,end_date,promised,left,last_government_year_with_a_payment".split(","))
        for t in A: w.writerow([t["id"], t["name"], t["st"], t["end"], t["ob"], t["left"], t["y"] or "never"])
    print(len(A), round(sum(t["left"] for t in A), 2), len(O), round(sum(t["left"] for t in O), 2))
    if not img: return
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    nm = lambda t: t["name"].replace("CITY OF ", "").replace("THE ", "").replace("TOWNSHIP OF ", "").replace(" CITY HALL", "").replace("MC KEESPORT", "MCKEESPORT").title().replace("Mck", "McK") + ", " + t["st"]
    mon = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(); O = O[::-1]; soon = lambda t: t["end"] < "2027-04-01"
    fig, a = plt.subplots(figsize=(10, 9)); fig.patch.set_facecolor("white")
    a.barh(range(len(O)), [t["left"] / 1e6 for t in O], color=["#c8553d" if soon(t) else "#b9c4cc" for t in O], height=.68)
    for i, t in enumerate(O): a.text(t["left"] / 1e6 + .03, i, f"\\${t['left'] / 1e6:.2f}M, until {mon[int(t['end'][5:7]) - 1]} {int(t['end'][8:])}", va="center", fontsize=11, color="#8f2f1b" if soon(t) else "#444")
    a.set_yticks(range(len(O)), [nm(t) for t in O], fontsize=11.5); a.set_xticks([]); a.set_xlim(0, 3.9)
    a.set_title("Grant money that is still open, with nothing paid out in two years", fontsize=14, loc="left"); a.text(3.88, .2, "red: ends before April 2027", ha="right", fontsize=11, color="#8f2f1b")
    for s in ("top", "right", "bottom", "left"): a.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(img, dpi=130)


if __name__ == "__main__": {"get": get, "count": count, "save": save, "asleep": asleep}[sys.argv[1]](*sys.argv[2:])
