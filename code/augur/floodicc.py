"""F652, finding 190. Of older flood-zone homes damaged by half their value or more, how many got the flood policy's extra money to raise or move the house (ICC)?
python -m augur.floodicc count   (needs all.parquet: every NfipClaims v3 row since 2010 with building damage above 0, from FEMA's public service)"""
import json, sys
import pandas as pd
D = "AUGUR_DATA/nfip/"

def homes():
    d = pd.read_parquet(D + "all.parquet")
    for c in ("buildingDamageAmount", "buildingPropertyValue", "netIccPaymentAmount", "amountPaidOnIncreasedCostOfComplianceClaim", "amountPaidOnBuildingClaim", "iccCoverage"): d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["icc"] = (d.netIccPaymentAmount > 0) | (d.amountPaidOnIncreasedCostOfComplianceClaim > 0)
    d = d[d.occupancyType.isin([1, 11]) & (d.buildingPropertyValue > 10000) & ~d.condominiumCoverageTypeCode.fillna("N").isin(["A", "U", "L", "H"])].copy()
    d["ratio"] = d.buildingDamageAmount / d.buildingPropertyValue; d["zone"] = d.ratedFloodZone.fillna("").str[:1].isin(["A", "V"]); d["old"] = ~d.postFIRMConstructionIndicator.astype(bool)
    return d[d.zone & d.old]

def count():
    d = homes(); h = d[d.ratio.between(.5, 1.2) & (d.iccCoverage > 0) & (d.amountPaidOnBuildingClaim > 0) & (d.amountPaidOnBuildingClaim <= 220000)]; e = h[h.yearOfLoss <= 2020]
    f = lambda x: dict(homes=len(x), paid=int(x.icc.sum()), share=round(float(x.icc.mean()), 4))
    out = dict(to_2020=f(e), damage_75=f(e[e.ratio >= .75]), since_2021=f(h[h.yearOfLoss > 2020]), states={s: f(x) for s, x in e.groupby("state") if len(x) >= 200},
               periods={f"{a}-{b}": f(e[e.yearOfLoss.between(a, b)]) for a, b in ((2010, 2012), (2013, 2016), (2017, 2020))}, percent_bins={int(k): int(((d.ratio * 100).round(6) // 1 == k).sum()) for k in range(25, 76)})
    json.dump(out, open("research/floodline/count.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "percent_bins"}))

if __name__ == "__main__": count()
