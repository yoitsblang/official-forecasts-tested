"""F423: E-Rate money that was approved but not collected. Data: USAC open data.
python -m augur.erate get | count"""
import sys, time, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA
import pandas as pd
D = DATA / "erate"; H = "https://opendata.usac.org/resource/"
COLS = "funding_request_number,application_number,funding_year,state,form_version,ben,organization_name,organization_entity_type_name,form_471_frn_status_name,form_471_service_type_name,service_delivery_deadline,last_date_to_invoice,extension_request_for_invoicing,invoicing_ready,invoicing_mode,f486_case_status,spac_filed,total_one_time_costs,total_pre_discount_costs,dis_pct,funding_commitment_request,total_authorized_disbursement,fcdl_letter_date,revised_fcdl_date"

def get(i, name, **q):
    f = D / name
    if f.exists(): return f
    with urllib.request.urlopen(urllib.request.Request(H + i + ".csv?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()}), headers={"User-Agent": "ResearchClient/1.0"}), timeout=600) as r, open(str(f) + ".part", "wb") as o:
        while b := r.read(1 << 20): o.write(b)
    Path(str(f) + ".part").rename(f); return f

if __name__ == "__main__" and sys.argv[1:2] == ["get"]:
    for y in range(2016, 2027):
        t = time.time(); f = get("qdmp-ygft", f"frn_{y}.csv", select=COLS, where=f"funding_year='{y}'", limit=500000); print(y, f.stat().st_size, round(time.time() - t), flush=True); time.sleep(1)
    f = get("6brt-5pbv", "c2.csv", limit=500000); print(f.stat().st_size)

def rows(y):
    """funded requests in their current version, straight from the raw file (no pandas: this is the second count)"""
    import csv
    n = lambda v: float(v or 0)
    with open(D / f"frn_{y}.csv", encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            if r["form_version"] == "Current" and r["form_471_frn_status_name"] == "Funded":
                c, p = n(r["funding_commitment_request"]), n(r["total_authorized_disbursement"])
                yield dict(y=y, frn=r["funding_request_number"], st=r["state"], ben=r["ben"], name=r["organization_name"], kind=r["organization_entity_type_name"], ddl=r["last_date_to_invoice"][:10], ready=r["invoicing_ready"], com=c, paid=p, left=max(c - p, 0))

def count(today="2026-12-28"):
    import csv, json
    from collections import defaultdict
    out = {"snapshot": today}; past = defaultdict(lambda: [0, 0.0, 0.0, 0, 0.0]); opn = defaultdict(lambda: [0, 0.0, 0, 0.0]); ct = []
    for y in range(2017, 2027):
        for r in rows(y):
            zero = r["paid"] <= 0
            for s in ("US", r["st"]) if r["st"] == "CT" else ("US",):
                if r["ddl"] < today and y <= 2023:
                    a = past[s]; a[0] += 1; a[1] += r["com"]; a[2] += r["left"]; a[3] += zero; a[4] += r["com"] * zero
                if r["ddl"] >= today and r["left"] > 0 and r["ddl"] < "2027-10-01":
                    a = opn[s + " " + r["ddl"]]; a[0] += 1; a[1] += r["left"]; a[2] += zero; a[3] += r["com"] * zero
            if r["st"] == "CT" and today <= r["ddl"] < "2027-10-01" and r["left"] >= 1: ct.append(r)
    out["past_2017_2023"] = {k: dict(requests=a[0], committed=round(a[1], 2), not_collected=round(a[2], 2), share=round(a[2] / a[1], 4), never_paid_requests=a[3], never_paid_usd=round(a[4], 2)) for k, a in past.items()}
    out["open"] = {k: dict(requests=a[0], open_usd=round(a[1], 2), untouched_requests=a[2], untouched_usd=round(a[3], 2)) for k, a in sorted(opn.items())}
    b = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0])
    with open(D / "c2.csv", encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            for s in ("US", "CT") if r["state"] == "CT" else ("US",):
                a = b[s + " " + r["c2_budget_cycle"]]; u = float(r["funded_c2_budget_amount"] or 0); a[0] += 1; a[1] += float(r["c2_budget"] or 0); a[2] += u; a[3] += float(r["available_c2_budget_amount"] or 0); a[4] += u <= 0
    out["c2_budget"] = {k: dict(applicants=a[0], budget=round(a[1], 2), used=round(a[2], 2), unused=round(a[3], 2), used_nothing=a[4]) for k, a in b.items()}
    # commitments against a different table (recipient commitments, line items after discount), Connecticut open requests
    f = get("avi8-svp9", "commit_ct.csv", select="funding_request_number,form_471_line_item_number,max(post_discount_extended_eligible_line_item_costs) as c", where="org_state='CT' and funding_year in ('2022','2023','2024','2025','2026')", group="funding_request_number,form_471_line_item_number", limit=500000)
    o = defaultdict(float)
    with open(f, encoding="utf8", newline="") as h:
        for r in csv.DictReader(h): o[r["funding_request_number"]] += float(r["c"] or 0)
    m = [r for r in ct if r["frn"] in o]; bad = [(r["name"], r["y"], r["frn"], r["com"], round(o[r["frn"]], 2)) for r in m if abs(r["com"] - o[r["frn"]]) > max(1, .005 * r["com"])]
    out["commitment_check_ct_open"] = dict(requests=len(ct), found=len(m), differ=bad)
    (Path("research/erate") / "audit.json").write_text(json.dumps(out, indent=1), encoding="utf8"); print(json.dumps(out, indent=1))
    for r in sorted(ct, key=lambda r: (r["ddl"], -r["left"])): print(r["ddl"], r["y"], r["name"], "|", r["kind"], "|", r["frn"], round(r["com"], 2), round(r["paid"], 2), round(r["left"], 2), r["ready"], sep="  ")

if __name__ == "__main__" and sys.argv[1:2] == ["count"]: count()

def january(day="2027-01-28", img=None):
    """what can still be billed by January 28, 2027: totals, states, and how much of such money was paid later in the last three years"""
    import csv, json
    from collections import defaultdict
    n = lambda v: float(v or 0); O = Path("research/erate"); tot = [0, 0.0, 0, 0.0]; st = defaultdict(lambda: [0, 0.0, 0, 0.0]); R = []; ben = set()
    for y in range(2017, 2027):
        for r in rows(y):
            if r["ddl"] != day or r["left"] <= 0: continue
            z = r["paid"] <= 0; R.append(r)
            for a in (tot, st[r["st"]]): a[0] += 1; a[1] += r["left"]; a[2] += z; a[3] += r["left"] * z
            if z: ben.add(r["ben"])
    big = sorted((r["left"] for r in R), reverse=True); hist = {}
    for y in (2022, 2023, 2024):
        inv = defaultdict(lambda: [0.0, 0.0])
        with open(D / f"inv_{y}.csv", encoding="utf8", newline="") as f:
            for x in csv.DictReader(f): i = inv[x["funding_request_number"]]; i[0] += n(x["paid"]); i[1] += n(x["later"])
        a = [0.0] * 4
        for r in rows(y):
            p, l = inv[r["frn"]]; o = max(r["com"] - (p - l), 0)
            if o > 0 and r["ddl"][:7] in (f"{y + 2}-01", f"{y + 2}-05"): a[0] += o; a[1] += min(l, o); z = p - l <= 0; a[2] += o * z; a[3] += min(l, o) * z
        hist[y] = dict(open_a_month_before=round(a[0], 2), paid_later_share=round(a[1] / a[0], 3), untouched=round(a[2], 2), untouched_paid_later_share=round(a[3] / a[2], 3))
    out = dict(snapshot="2026-12-28", deadline=day, requests=tot[0], open_usd=round(tot[1], 2), untouched_requests=tot[2], untouched_usd=round(tot[3], 2), untouched_applicants=len(ben), ten_largest_share=round(sum(big[:10]) / tot[1], 3), up_to_10000=sum(b <= 1e4 for b in big), one_year_earlier=hist)
    (O / "january.json").write_text(json.dumps(out, indent=1), encoding="utf8")
    s = sorted(st.items(), key=lambda k: -k[1][3])
    with open(O / "january_states.csv", "w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["state", "requests", "open_usd", "untouched_requests", "untouched_usd"])
        for k, v in s: w.writerow([k, v[0], round(v[1], 2), v[2], round(v[3], 2)])
    (D / "january_untouched_ids.txt").write_text("\n".join(sorted(r["frn"] for r in R if r["paid"] <= 0)), encoding="utf8")
    print(json.dumps(out, indent=1), s[:3], len(s))
    if img:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        t = s[:15][::-1]; fig, a = plt.subplots(figsize=(10, 6.4)); fig.patch.set_facecolor("white")
        a.barh(range(15), [v[3] / 1e6 for _, v in t], color="#2a6f97", height=.68)
        for i, (k, v) in enumerate(t): a.text(v[3] / 1e6 + .08, i, f"\\${v[3] / 1e6:.1f}M, {v[2]} requests", va="center", fontsize=11)
        a.set_yticks(range(15), [k for k, _ in t], fontsize=12); a.set_xticks([]); a.set_xlim(0, 10)
        a.set_title(f"Approved school and library internet money with nothing paid out yet\nDeadline January 28, 2027. All states: \\${tot[3] / 1e6:.1f} million", fontsize=13, loc="left")
        for k in ("top", "right", "bottom", "left"): a.spines[k].set_visible(False)
        fig.tight_layout(); fig.savefig(img, dpi=130)

if __name__ == "__main__" and sys.argv[1:2] == ["january"]: january(img=sys.argv[2] if len(sys.argv) > 2 else None)
