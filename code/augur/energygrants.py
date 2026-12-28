"""Energy Efficiency and Conservation Block Grants (81.128): what was paid by September 30, 2026? (F436)  get | count | img"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
D = "AUGUR_DATA/energygrants"; API = "https://api.usaspending.gov/api/v2/"
FIELDS = ["Award ID", "Recipient Name", "Start Date", "End Date", "Award Amount", "Total Outlays", "Infrastructure Obligations", "Infrastructure Outlays", "Place of Performance State Code", "Recipient Location", "Base Obligation Date", "Last Modified Date", "Award Type", "generated_internal_id", "recipient_id"]


def ask(path, body=None):
    for k in range(5):
        try:
            q = urllib.request.Request(API + path, json.dumps(body).encode() if body else None, {"Content-Type": "application/json", "User-Agent": "ResearchClient/1.0"})
            return json.load(urllib.request.urlopen(q, timeout=90))
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    raise err


def get():
    os.makedirs(D, exist_ok=True); out = []; p = 1
    while True:
        j = ask("search/spending_by_award/", dict(filters=dict(award_type_codes=["02", "03", "04", "05", "F001", "F002"], program_numbers=["81.128"], time_period=[dict(start_date="2021-11-15", end_date="2026-12-28")]), fields=FIELDS, limit=100, page=p, sort="Award Amount", order="desc", subawards=False))
        out += j["results"]
        if not j["page_metadata"]["hasNext"]: break
        p += 1
    json.dump(out, open(D + "/awards.json", "w")); print(len(out))


def load():
    d = pd.DataFrame(json.load(open(D + "/awards.json"))).drop_duplicates("generated_internal_id")
    d["money"] = pd.to_numeric(d["Award Amount"]).fillna(0); d["paid"] = pd.to_numeric(d["Infrastructure Outlays"]).fillna(0); d["end"] = pd.to_datetime(d["End Date"]); d["first"] = pd.to_datetime(d["Base Obligation Date"], errors="coerce")
    d["left"] = d.money - d.paid; d["name"] = d["Recipient Name"]; d["st"] = d["Recipient Location"].map(lambda x: (x or {}).get("state_code"))
    return d


def count():
    d = load(); d = d[(d.money > 0) & (d["first"] >= "2021-11-15")].copy(); d["never"] = d.paid == 0; d["month"] = d["first"].dt.strftime("%Y-%m")
    t = lambda x: dict(grants=int(len(x)), promised=round(float(x.money.sum()), 2), paid=round(float(x.paid.sum()), 2), never_paid=int(x.never.sum()), never_paid_promised=round(float(x[x.never].money.sum()), 2))
    jan = d[(d["first"] >= "2025-01-01")]; same = d[d["Start Date"] == "2025-01-01"]; wk = d[(d.end >= "2026-12-28") & (d.end <= "2026-12-31")]
    r = dict(all=t(d), signed_january_9_to_17_2025=t(jan), signed_before=t(d[d["first"] < "2025-01-01"]), signed_september_to_december_2024=t(d[(d["first"] >= "2024-09-01") & (d["first"] < "2025-01-01")]),
             first_signed=str(jan["first"].min().date()), last_signed=str(jan["first"].max().date()), january_ends_dec_31_2026=t(jan[jan.end == "2026-12-31"]), january_other_ends=sorted(str(x.date()) for x in jan[jan.end != "2026-12-31"].end),
             start_january_1_2025=dict(signed_december_2024=t(same[same["first"] < "2025-01-01"]), signed_january_2025=t(same[same["first"] >= "2025-01-01"])),
             ends_december_28_to_31_2026=t(wk), ended_before=t(d[d.end < "2026-12-28"]), by_month={k: t(x) for k, x in d.groupby("month")})
    json.dump(r, open("research/energygrants/summary.json", "w"), indent=1); print(json.dumps({k: v for k, v in r.items() if k != "by_month"}, indent=1))
    jan.sort_values("money", ascending=False)[["Award ID", "name", "st", "money", "paid", "first", "end"]].rename(columns={"Award ID": "award", "name": "recipient", "st": "state", "money": "promised", "first": "signed", "end": "ends"}).to_csv("research/energygrants/january.csv", index=False)


def img(out="public_repo/findings/img/energy-grants-january.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    d = load(); d = d[(d.money > 0) & (d["first"] >= "2021-11-15")].copy(); d["month"] = d["first"].dt.strftime("%Y-%m")
    paid, never, ink, soft = "#2F7F86", "#D9622B", "#1F2933", "#5F6B76"
    ms = [m.strftime("%Y-%m") for m in pd.period_range("2024-01", "2025-01", freq="M")]; W = 5
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=160); fig.patch.set_facecolor("#FBFAF7"); ax.set_facecolor("#FBFAF7")
    for i, m in enumerate(ms):
        x = d[d.month == m].sort_values("paid", ascending=False); v = (x.paid > 0).tolist(); n = len(v); x0 = i * (W + 2)
        for k, p in enumerate(v): ax.add_patch(Rectangle((x0 + k % W, k // W), 1, 1, facecolor=paid if p else never, edgecolor="#FBFAF7", linewidth=1.1))
        top = (n - 1) // W + 1 if n else 0
        if n: ax.text(x0 + W / 2, top + .3, f"{n - sum(v)} of {n}", ha="center", va="bottom", fontsize=10.5, color=never if n - sum(v) > n / 2 else ink, fontweight="bold" if m == "2025-01" else "normal")
        else: ax.text(x0 + W / 2, .2, "none", ha="center", va="bottom", fontsize=10.5, color=soft)
        ax.text(x0 + W / 2, -.5, pd.Timestamp(m + "-01").strftime("%b") + ("\n" + m[:4] if m in ("2024-01", "2025-01") else ""), ha="center", va="top", fontsize=10.5, color=ink)
    ax.set_xlim(-1, len(ms) * (W + 2) - 1); ax.set_ylim(-3, 17); ax.set_aspect("equal"); ax.axis("off")
    fig.text(.05, .96, "Signed in January 2025, and still waiting for the first dollar", fontsize=17, fontweight="bold", color=ink, va="top")
    fig.text(.05, .885, "Federal energy block grants by the month they were signed. One square is one grant to a city, county, state or tribe.", fontsize=11, color=soft, va="top")
    fig.text(.05, .835, "\u25A0", fontsize=14, color=never, va="top"); fig.text(.07, .832, "never paid anything (counted above each column)", fontsize=11, color=ink, va="top")
    fig.text(.50, .835, "\u25A0", fontsize=14, color=paid, va="top"); fig.text(.52, .832, "paid at least something", fontsize=11, color=ink, va="top")
    fig.text(.05, .035, f"Payments up to September 30, 2026. {int((d['first'] < '2024-01-01').sum())} grants signed before 2024 are not shown. Source: USAspending.gov, program 81.128", fontsize=9, color=soft)
    fig.subplots_adjust(left=.04, right=.98, top=.80, bottom=.07); fig.savefig(out); print(out)


if __name__ == "__main__":
    dict(get=get, count=count, img=img)[sys.argv[1]]()
