"""How often does a company's growth exist only because last year's number was changed?
Data: the SEC's company facts files (https://www.sec.gov/search-filings/edgar-application-programming-interfaces), one JSON a company.
python -m augur.lastyear build <folder> <out.parquet>   one row per annual report and item
python -m augur.lastyear count <out.parquet>             -> research/lastyear/count.json"""
import sys, json, numpy as np, pandas as pd; from pathlib import Path
SALES = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax", "RevenuesNetOfInterestExpense"]
ITEMS = {"sales": SALES, "operating profit": ["OperatingIncomeLoss"], "net profit": ["NetIncomeLoss", "ProfitLoss"]}
SOLD = ["IncomeLossFromDiscontinuedOperationsNetOfTax", "IncomeLossFromDiscontinuedOperationsNetOfTaxAttributableToReportingEntity", "DisposalGroupIncludingDiscontinuedOperationRevenue"]
def company(f):
    g = json.loads(f.read_bytes()).get("facts", {}).get("us-gaap", {}); R = []; sold = {}
    for c in SOLD:
        for x in g.get(c, {}).get("units", {}).get("USD", []):
            if x["form"] == "10-K" and x["val"]: sold[x["accn"]] = 1
    for item, cs in ITEMS.items():
        best = {}
        for rank, c in enumerate(cs):
            L = [x for x in g.get(c, {}).get("units", {}).get("USD", []) if x["form"] == "10-K" and "start" in x and 350 <= (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days <= 380]
            by = {}
            for x in L: by.setdefault(x["accn"], {})[x["end"]] = (x["val"], x["filed"])
            own = {}   # year end -> the annual report made for it: the first filing in which it is the newest year
            for a, y in sorted(by.items(), key=lambda t: next(iter(t[1].values()))[1]):
                e = max(y)
                if e not in own and (pd.Timestamp(y[e][1]) - pd.Timestamp(e)).days < 200: own[e] = a
            ends = sorted(own)
            for e0, e1 in zip(ends, ends[1:]):
                if not 350 <= (pd.Timestamp(e1) - pd.Timestamp(e0)).days <= 380: continue
                a0, a1 = own[e0], own[e1]
                if e0 not in by[a1]: continue
                if e1 not in best or rank < best[e1][0]: best[e1] = (rank, dict(cik=int(f.stem[3:]), item=item, tag=c, end=e1, N=by[a1][e1][0], L2=by[a1][e0][0], L1=by[a0][e0][0], sold=sold.get(a1, 0), filed=by[a1][e1][1]))
        R += [b[1] for b in best.values()]
    return R
def slip(a, b):
    with np.errstate(all="ignore"): z = np.log10((a / b).abs())
    return ((z - z.round()).abs() < .004) & (z.round() != 0) | ((a / b + 1).abs() < .005)
def table(p):
    d = pd.read_parquet(p); d = d[(d.L1 != 0) & (d.L2 != 0) & (d.N != 0)]; d = d[~slip(d.L2, d.L1)].copy(); d["changed"] = (d.L2 / d.L1 - 1).abs() > .005; d["down"] = d.changed & (d.L2 < d.L1); d["up"] = d.changed & (d.L2 > d.L1); d["to_growth"] = d.changed & (d.N > d.L2) & (d.N <= d.L1); d["to_decline"] = d.changed & (d.N < d.L2) & (d.N >= d.L1); d["y"] = d.end.str[:4].astype(int); return d
def count(p):
    d = table(p); O = {}
    for k, x in d.groupby("item"):
        low = x[x.N <= x.L1]; high = x[x.N >= x.L1]; O[k] = dict(reports=len(x), companies=int(x.cik.nunique()), changed=int(x.changed.sum()), down=int(x.down.sum()), up=int(x.up.sum()), to_growth=int(x.to_growth.sum()), to_decline=int(x.to_decline.sum()), lower_than_first=len(low), higher_than_first=len(high), to_growth_sold=int((x.to_growth & (x.sold == 1)).sum()), to_decline_sold=int((x.to_decline & (x.sold == 1)).sum()), changed_sold=int((x.changed & (x.sold == 1)).sum()))
        near = (x.N / x.L1 - 1).abs() < .03; O[k]["near"] = [int(near.sum()), int((near & x.to_growth).sum()), int((near & x.to_decline).sum())]
    x = d[d["item"] == "sales"]; parts = {"even company numbers": x.cik % 2 == 0, "odd company numbers": x.cik % 2 == 1, "years to 2017": x.y < 2018, "years from 2018": x.y >= 2018}
    O["sales, parts"] = {k: dict(lower=int((x.N <= x.L1)[m].sum()), to_growth=int(x.to_growth[m].sum()), higher=int((x.N >= x.L1)[m].sum()), to_decline=int(x.to_decline[m].sum())) for k, m in parts.items()}
    return O, d
if __name__ == "__main__":
    if sys.argv[1] == "build":
        R = []
        for i, f in enumerate(sorted(Path(sys.argv[2]).glob("CIK*.json"))): R += company(f); (i % 100 == 99) and print(i + 1, len(R), flush=True)
        pd.DataFrame(R).to_parquet(sys.argv[3]); print("done", len(R))
    else:
        O, d = count(sys.argv[2]); json.dump(O, open("research/lastyear/count.json", "w"), indent=1); [print(k, v) for k, v in O.items()]
