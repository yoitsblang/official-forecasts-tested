"""What companies pay the broker of their benefit insurance (F452, research/brokerpay/PLAN.md).  python -m augur.brokerpay build | practice | exam"""
import json, re, sys, zipfile
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "form5500"; K = ["health", "dental", "vision", "life", "disability", "stop loss", "other", "mixed"]; S = ["10-50k", "50-250k", "250k-1m", "over 1m"]
END = r"\b(INC|LLC|LLP|LP|CORP|CORPORATION|CO|COMPANY|LTD|THE|OF|AND|GROUP|AGENCY|INSURANCE|SERVICES|SERVICE|ASSOCIATES|PARTNERS|HOLDINGS|USA|US)\b"


def read(t, y, cols):
    z = zipfile.ZipFile(D / f"{t}_{y}.zip"); n = [i for i in z.namelist() if i.lower().endswith(".csv")][0]
    return pd.read_csv(z.open(n), usecols=cols, dtype=str, encoding="latin-1", on_bad_lines="skip")


def clean(s): return s.fillna("").str.upper().str.replace(r"[^A-Z0-9 ]", " ", regex=True).str.replace(END, " ", regex=True).str.split().str.join(" ")


def build():
    for y in range(2021, 2026):
        W = ["HEALTH", "DENTAL", "VISION", "LIFE_INSUR", "TEMP_DISAB", "LONG_TERM_DISAB", "UNEMP", "DRUG", "STOP_LOSS", "HMO", "PPO", "INDEMNITY", "OTHER"]
        a = read("F_SCH_A", y, ["ACK_ID", "FORM_ID", "INS_CARRIER_NAME", "INS_CONTRACT_NUM", "INS_PRSN_COVERED_EOY_CNT", "INS_BROKER_COMM_TOT_AMT", "INS_BROKER_FEES_TOT_AMT", "WLFR_TYPE_BNFT_OTH_TEXT", "WLFR_TOT_EARNED_PREM_AMT", "WLFR_TOT_CHARGES_PAID_AMT", "PENSION_EOY_BAL_AMT"] + [f"WLFR_BNFT_{w}_IND" for w in W])
        f = read("F_5500", y, ["ACK_ID", "PLAN_NAME", "SPONS_DFE_PN", "SPONSOR_DFE_NAME", "SPONS_DFE_MAIL_US_CITY", "SPONS_DFE_MAIL_US_STATE", "SPONS_DFE_EIN", "BUSINESS_CODE", "TOT_ACTIVE_PARTCP_CNT", "FORM_PLAN_YEAR_BEGIN_DATE", "FORM_TAX_PRD", "TYPE_PLAN_ENTITY_CD", "TYPE_WELFARE_BNFT_CODE", "DATE_RECEIVED"])
        p = read("F_SCH_A_PART1", y, ["ACK_ID", "FORM_ID", "INS_BROKER_NAME", "INS_BROKER_COMM_PD_AMT", "INS_BROKER_FEES_PD_AMT"]); p["b"] = clean(p.INS_BROKER_NAME); p["paid"] = pd.to_numeric(p.INS_BROKER_COMM_PD_AMT, errors="coerce").fillna(0) + pd.to_numeric(p.INS_BROKER_FEES_PD_AMT, errors="coerce").fillna(0)
        q = p[p.b.ne("")].sort_values("paid", ascending=False).groupby(["ACK_ID", "FORM_ID"]).agg(brokers=("b", lambda s: "|".join(dict.fromkeys(s))), top=("INS_BROKER_NAME", "first"), detail=("paid", "sum")).reset_index()
        x = {w: a[f"WLFR_BNFT_{w}_IND"].isin(["1", "X", "Y"]) for w in W}; g = pd.DataFrame({"health": x["HEALTH"] | x["DRUG"] | x["HMO"] | x["PPO"] | x["INDEMNITY"], "dental": x["DENTAL"], "vision": x["VISION"], "life": x["LIFE_INSUR"], "disability": x["TEMP_DISAB"] | x["LONG_TERM_DISAB"], "stop loss": x["STOP_LOSS"], "other": x["OTHER"] | x["UNEMP"]})
        onlyplan = g.dental & ~x["HEALTH"] & ~x["DRUG"]; g.loc[onlyplan, "health"] = False   # a dental PPO or HMO isn't health insurance
        g.loc[g.vision & ~x["HEALTH"] & ~x["DRUG"], "health"] = False
        n = g.sum(axis=1); a["kind"] = np.where(n == 0, "", np.where(n == 1, g.idxmax(axis=1), "mixed")); a["boxes"] = g.apply(lambda r: "+".join(c for c in g if r[c]), axis=1)
        num = lambda c: pd.to_numeric(a[c], errors="coerce")
        a["premium"] = num("WLFR_TOT_CHARGES_PAID_AMT").where(num("WLFR_TOT_CHARGES_PAID_AMT") > 0, num("WLFR_TOT_EARNED_PREM_AMT")); a["pay"] = num("INS_BROKER_COMM_TOT_AMT").fillna(0) + num("INS_BROKER_FEES_TOT_AMT").fillna(0); a["people"] = num("INS_PRSN_COVERED_EOY_CNT")
        d = a[a.kind.ne("")][["ACK_ID", "FORM_ID", "INS_CARRIER_NAME", "INS_CONTRACT_NUM", "kind", "boxes", "premium", "pay", "people", "WLFR_TYPE_BNFT_OTH_TEXT"]].merge(f, on="ACK_ID").merge(q, on=["ACK_ID", "FORM_ID"], how="left"); d["year"] = y
        d.to_parquet(D / f"t{y}.parquet"); print(y, "schedule A", len(a), "welfare", len(d), "plans", d.ACK_ID.nunique(), "kinds", d.kind.value_counts().to_dict(), "CT", (d.SPONS_DFE_MAIL_US_STATE == "CT").sum(), flush=True)


def year(y):
    d = pd.read_parquet(D / f"t{y}.parquet"); n = len(d); d = d[(d.premium >= 10000) & (d.pay >= 0) & (d.pay <= .5 * d.premium) & (d.people > 0)].copy()
    d["rate"] = 100 * d.pay / d.premium; d["size"] = pd.cut(d.premium, [0, 5e4, 2.5e5, 1e6, 1e13], labels=S, right=False).astype(str); g = d.groupby(["kind", "size"]).rate; d["mid"], d["p75"], d["p90"] = g.transform("median"), g.transform(lambda s: s.quantile(.75)), g.transform(lambda s: s.quantile(.9))
    d["plan"] = d.SPONS_DFE_EIN + "-" + d.SPONS_DFE_PN; print(y, "rows", n, "kept", len(d), "no pay", round((d.pay == 0).mean(), 3)); return d


def pair(y):
    """Same plan and same boxes in two years; only where each year has exactly one such contract."""
    a, b = year(y), year(y + 1); k = ["plan", "boxes"]; one = lambda d: d[~d.duplicated(k, keep=False)]; m = one(a).merge(one(b), on=k, suffixes=("", "2"))
    s = lambda v: [set(str(i).split("|")) if isinstance(i, str) else set() for i in v]; A, B = s(m.brokers), s(m.brokers2); m["change"] = [bool(i) and bool(j) and not (i & j) for i, j in zip(A, B)]; m["named"] = [bool(i) and bool(j) for i, j in zip(A, B)]; m["carrier"] = clean(m.INS_CARRIER_NAME) != clean(m.INS_CARRIER_NAME2); return a, b, m


def test(ys):
    out = {}
    for y in ys:
        a, b, m = pair(y); print(f"\n== {y} to {y+1}: pairs {len(m)}, both name a broker {m.named.sum()}, broker changed {m.change.sum()}")
        h = m[m.rate > m.p90]; print("1. high payers", len(h), "above p75 a year later", round((h.rate2 > h.p752).mean(), 3), "above p90", round((h.rate2 > h.p902).mean(), 3), "| all others above p75", round((m[m.rate <= m.p90].rate2 > m[m.rate <= m.p90].p752).mean(), 3))
        q = h[h.named]; r = q.rate2 / q.rate; print("2. rate next year / this year, high payers: kept broker n", (~q.change).sum(), "median", round(r[~q.change].median(), 3), "mean", round(r[~q.change].mean(), 3), "| changed n", q.change.sum(), "median", round(r[q.change].median(), 3), "mean", round(r[q.change].mean(), 3))
        for c in (False, True): w = q[q.carrier == c]; r2 = w.rate2 / w.rate; print("   insurer", "changed" if c else "same", ": kept", (~w.change).sum(), round(r2[~w.change].median(), 3), round(r2[~w.change].mean(), 3), "| changed", w.change.sum(), round(r2[w.change].median(), 3), round(r2[w.change].mean(), 3))
        z = m[(m.rate <= m.p75) & m.named & (m.rate > 0)]; r = z.rate2 / z.rate; print("   ordinary payers: kept", round(r[~z.change].median(), 3), "changed", round(r[z.change].median(), 3))
        print("3. middle rate\n", a.pivot_table(index="kind", columns="size", values="rate", aggfunc="median")[S].round(2).to_string(), "\n", a.pivot_table(index="kind", columns="size", values="rate", aggfunc=lambda s: s.quantile(.9))[S].round(2).to_string())
        c = a[a.SPONS_DFE_MAIL_US_STATE == "CT"]; e = (c.pay - c.mid / 100 * c.premium).clip(lower=0); print("4. CT contracts", len(c), "plans", c.plan.nunique(), "premium", f"{c.premium.sum():,.0f}", "pay", f"{c.pay.sum():,.0f}", "above the middle", f"{e.sum():,.0f}", "above p90", (c.rate > c.p90).sum(), f"{e[c.rate > c.p90].sum():,.0f}")
    return out


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "build": build()
    elif c == "practice": test([2021, 2022])
    elif c == "exam": test([2023])
