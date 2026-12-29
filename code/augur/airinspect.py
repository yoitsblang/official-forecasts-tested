"""F484: full Clean Air Act evaluations of major sources every two years. Rules: research/airinspect/PLAN.md.
python -m augur.airinspect count   (files from EPA's ICIS-AIR_downloads.zip; read line by line, so it needs little memory)"""
import collections, csv, json
D = "AUGUR_DATA/air/"; NEW = "2022-10-01"
W = {"y2": ("2024-10-01", "2026-09-30"), "y3": ("2023-10-01", "2026-09-30"), "p2324": ("2022-10-01", "2024-09-30"), "p2122": ("2020-10-01", "2022-09-30"), "p1920": ("2018-10-01", "2020-09-30")}

def rows(name):
    with open(D + f"ICIS-AIR_{name}.csv", encoding="latin-1", newline="") as f: yield from csv.DictReader(f)

def day(s):
    s = (s or "")[:10]; return f"{s[6:10]}-{s[:2]}-{s[3:5]}" if len(s) == 10 and s[2] in "-/" else ""

def count():
    site = {r["PGM_SYS_ID"]: r["STATE"] for r in rows("FACILITIES") if r["AIR_POLLUTANT_CLASS_CODE"] == "MAJ" and r["AIR_OPERATING_STATUS_CODE"] == "OPR"}; tv = set(); first = {}
    def seen(i, d):
        if d and d < first.get(i, "9"): first[i] = d
    for r in rows("PROGRAMS"):
        i = r["PGM_SYS_ID"]
        if i in site:
            seen(i, day(r["BEGIN_DATE"]))
            if r["PROGRAM_CODE"] == "CAATVP" and r["AIR_OPERATING_STATUS_CODE"] == "OPR": tv.add(i)
    full = collections.defaultdict(set); month = collections.defaultdict(collections.Counter)
    for r in rows("FCES_PCES"):
        i, d = r["PGM_SYS_ID"], day(r["ACTUAL_END_DATE"]); ok = r["COMP_MONITOR_TYPE_CODE"] in ("FOO", "FFO")
        if ok and d >= "2024-08": month[i[:2]][d[:7]] += 1
        if i in tv: seen(i, d); ok and d and full[i].add(d)
    cert = set(); c = next(rows("TITLEV_CERTS")); col = [k for k in c if "DATE" in k][0]
    for r in rows("TITLEV_CERTS"):
        i, d = r["PGM_SYS_ID"], day(r[col])
        if i in tv: seen(i, d); d >= "2024-10-01" and cert.add(i)
    u = [i for i in tv if first.get(i, "9") < NEW]; got = {i: {k: any(a <= d <= b for d in full[i]) for k, (a, b) in W.items()} for i in u}
    def tab(ids): return dict(n=len(ids), **{k: sum(got[i][k] for i in ids) for k in W})
    st = collections.defaultdict(list); [st[site[i]].append(i) for i in u]; out = {s: dict(tab(v), cert=tab([i for i in v if i in cert])) for s, v in st.items()}; big = {s: v for s, v in out.items() if v["n"] >= 20}; sh = lambda v, k="y2": v[k] / v["n"]
    print("sites", len(u), "nation", tab(u)); print("places", len(big), "at 95% or more", sum(sh(v) >= .95 for v in big.values()), "at 100%", sorted(s for s, v in big.items() if sh(v) == 1))
    for s in sorted(big, key=lambda s: sh(big[s]))[:9]: print(s, big[s]["n"], *(f"{k} {100 * sh(big[s], k):.1f}" for k in W), f"cert {big[s]['cert']['n']} {100 * sh(big[s]['cert']):.1f}" if big[s]["cert"]["n"] else "")
    print("lowest in three years", min(big, key=lambda s: sh(big[s], "y3")), "among yearly reports", min((s for s in big if big[s]["cert"]["n"] >= 20), key=lambda s: sh(big[s]["cert"])))
    ct = [i for i in st["CT"] if not got[i]["y2"]]; print("CT without", len(ct), collections.Counter(max([d for d in full[i] if d <= "2026-09-30"], default="none")[:7] for i in ct))
    for s in ("IL", "OK"): print(s, dict(sorted((k, v) for k, v in month[s].items() if k >= "2026"))); print("  Aug+Sep", [sum(month[s][f"{y}-{m}"] for m in ("08", "09")) for y in (2024, 2025, 2026)])
    json.dump({"sites": len(u), "nation": tab(u), "states": out, "months": {s: dict(sorted(month[s].items())) for s in ("IL", "OK")}}, open("research/airinspect/audit.json", "w"), indent=0)

if __name__ == "__main__": count()
