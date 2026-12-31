"""F628: charities that earn next to nothing on their cash. IRS yearly extracts of form 990. Rules: plans/idlenon.md.  python -m augur.idlenon"""
import pandas as pd, numpy as np
F = "AUGUR_DATA/downloads/"
C = ["EIN", "tax_pd", "subseccd", "nonintcashend", "svngstempinvend", "invstmntinc", "invstmntsend", "invstmntsothrend", "invstmntsprgmend", "totassetsend", "totrevenue", "totliabend", "txexmptbndsend"]


def load():
    A = []
    for y in (23, 24, 25):
        h = pd.read_csv(F + f"eo{y}/{y}eoextract990.csv", nrows=0, encoding="latin1").columns; m = {c.lower(): c for c in h}; use = [m[c.lower()] for c in C if c.lower() in m]
        d = pd.read_csv(F + f"eo{y}/{y}eoextract990.csv", usecols=use, dtype={m["ein"]: str}, encoding="latin1"); d.columns = [c.lower() for c in d.columns]; d["file"] = y; A.append(d)
    d = pd.concat(A); d["ein"] = d.ein.str.zfill(9); d = d.sort_values("file").drop_duplicates(["ein", "tax_pd"], keep="last"); d["end"] = d.tax_pd.astype(int); d["cash"] = d.nonintcashend.fillna(0) + d.svngstempinvend.fillna(0); d["oth"] = d.invstmntsend.fillna(0) + d.invstmntsothrend.fillna(0) + d.invstmntsprgmend.fillna(0)
    b = d[["ein", "end", "cash", "oth"]].assign(end=d.end + 100).rename(columns=dict(cash="cash0", oth="oth0")); d = d.merge(b, on=["ein", "end"], how="inner"); d["avg"] = (d.cash + d.cash0) / 2; d["rate"] = d.invstmntinc.fillna(0) / d.avg; return d


def pick(d, least=1e6): return d[(d.subseccd == 3) & (d.cash >= least) & (d.cash0 >= least) & (d.oth <= .01 * d.cash) & (d.oth0 <= .01 * d.cash0)]


if __name__ == "__main__":
    d = load(); print("rows with a year before", len(d), d.end.floordiv(100).value_counts().to_dict())
    for y in (2022, 2023, 2024, 2025):
        k = pick(d[d.end.between(y * 100 + 7, (y + 1) * 100 + 6)]); 
        if len(k): print(f"years ending July {y} to June {y+1}: {len(k):6d} nonprofits, cash ${k.avg.sum()/1e9:.1f}bn, under 0.1% {(k.rate<.001).mean():.3f}, under 1% {(k.rate<.01).mean():.3f}, middle rate {k.rate.median():.4f}, cash of those under 1% ${k[k.rate<.01].avg.sum()/1e9:.1f}bn")
    n = d.sort_values("end").drop_duplicates("ein", keep="last"); n = n[n.end >= 202406]; k = pick(n); lo = k[k.rate < .01]; print("newest year each:", len(k), "under 1%", len(lo), round(len(lo) / len(k), 3), "their cash bn", round(lo.avg.sum() / 1e9, 1))
    a = pick(d).copy(); b = a[["ein", "end", "rate"]].assign(end=a.end + 100).rename(columns=dict(rate="r0")); z = a.merge(b, on=["ein", "end"]); print("C under 1% again next year", round((z[z.r0 < .01].rate < .01).mean(), 3), len(z[z.r0 < .01]), "after 1%+", round((z[z.r0 >= .01].rate < .01).mean(), 3))
