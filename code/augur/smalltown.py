"""F480: Connecticut's small town grants (STEAP), announced against paid. Rules: research/smalltown/PLAN.md.
python -m augur.smalltown get | count"""
import json, re, sys, urllib.parse, urllib.request
import pandas as pd
D = "AUGUR_DATA/steap/"
AG = {"DOT": "Dept. of Transportation", "DECD": "Econ. & Community Development", "DEEP": "Dept of Energy & Environ Prot.", "DESPP": "Dept of Emrg Svc & Public Prot", "DPH": "Dept. of Public Health", "OEC": "Office of Early Childhood", "OPM": "Office of Policy & Management"}
LINES = ["Smll Twn Econ Assstnc Prg Grnt", "STEAP FUND", "STEAP Monroe"]
# Two payments that the amount and year can't place; settled by public bid notices (Berlin park bids were due only in August 2026; Salem by contract year)
HAND = {"25ECD0016ST": 2025, "26ECD0009ST": 2025}

def get():
    for f, i, q in (("awards", "chzq-5cez", {}), ("pay", "ajdm-rvz7", {"$where": "department in(" + ",".join(f"'{x}'" for x in LINES) + ")"})):
        q["$limit"] = 50000; open(D + f + ".csv", "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://data.ct.gov/resource/{i}.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": "ResearchClient/1.0"}), timeout=170).read())

def town(v):
    return re.sub(r"\b(TOWN|CITY) OF\b|\b(TOWN|CITY)? ?TREASURER( OFFICE)?|TOWN CONTROLLER", "", v.upper()).strip()

def load():
    a = pd.read_csv(D + "awards.csv"); a["t"] = a.town_name.str.upper().str.strip(); a = a[a.year >= 2020].sort_values(["t", "year"]).reset_index(drop=True); a["paid"] = 0.0; a["n_same"] = a.groupby(["t", "administering_agency"]).t.transform("size")
    p = pd.read_csv(D + "pay.csv", low_memory=False); p = p[~p.payment_status.str.startswith("Void")]; p["t"] = p.vendor.map(town); p["ag"] = p.program.map({v: k for k, v in AG.items()}); p["cy"] = 2000 + pd.to_numeric(p.contract_number.astype(str).str[:2], errors="coerce"); return a, p

def match():
    """Each contract goes to one award: same town and agency, made in or before the contract's year, fits the amount best."""
    a, p = load(); left = []
    g = p.groupby(["t", "ag", p.contract_number.astype(str)]).agg(s=("amount", "sum"), cy=("cy", "first"), first=("payment_date", "min")).reset_index().sort_values(["t", "ag", "cy", "first"])
    exact = lambda r: ((a.t == r.t) & (a.administering_agency == r.ag) & ((a.grant_amount - r.s).abs() < 1)).any()
    g["ex"] = [exact(r) for r in g.itertuples()]; g = g.sort_values(["ex", "t", "ag", "cy", "first"], ascending=[False, True, True, True, True])  # exact amounts first
    for r in g.itertuples():
        y = r.cy if r.cy == r.cy else int(r.first[:4]); q = a[(a.t == r.t) & (a.administering_agency == r.ag) & (a.year <= y) & (a.paid + r.s <= a.grant_amount * 1.005 + 1)]
        if r.contract_number in HAND: q = q[q.year == HAND[r.contract_number]]
        if not len(q) or y < 2020: left.append((r.t, r.ag, r.contract_number, round(r.s), y)); continue
        ex = q[(q.paid + r.s - q.grant_amount).abs() < 1]; k = (ex if len(ex) else q[q.paid == 0] if (q.paid == 0).any() else q).index
        a.loc[k[0], "paid"] += r.s
    return a, p, left

def count():
    a, p, left = match(); out = {}
    for y, z in a.groupby("year"): out[int(y)] = {"awards": len(z), "dollars": round(z.grant_amount.sum()), "paid": round(z.paid.sum()), "none": int((z.paid == 0).sum()), "none_dollars": round(z[z.paid == 0].grant_amount.sum()), "full": int((z.paid >= .99 * z.grant_amount).sum())}; print(y, out[int(y)])
    z = a[a.year < 2025].groupby(["year", "administering_agency"]).agg(n=("t", "size"), d=("grant_amount", "sum"), paid=("paid", "sum"), none=("paid", lambda x: (x == 0).sum())); z["share"] = (z.paid / z.d).round(2); print(z.to_string())
    print("not matched", len(left), sum(x[3] for x in left), left); a.to_csv(D + "matched.csv", index=False); json.dump(out, open("research/smalltown/audit.json", "w"), indent=1)

if __name__ == "__main__": {"get": get, "count": count}[sys.argv[1]]()
