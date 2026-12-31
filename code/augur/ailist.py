"""F637: Connecticut's yearly list of its AI tools, searched for face matching; payments to one maker. Rules: plans/ailist.md.  python -m augur.ailist"""
import io, json, urllib.parse as P, urllib.request as U
import pandas as pd
WORDS = "face|facial|fingerprint|biometric|body cam|body-worn|idemia|axon|driver|motor vehicle|dmv"


def get(table, **q): return pd.read_csv(io.BytesIO(U.urlopen(f"https://data.ct.gov/resource/{table}.csv?" + P.urlencode({"$" + k: v for k, v in q.items()}), timeout=90).read()), dtype=str)


if __name__ == "__main__":
    a = get("8kut-uzcx", limit=5000); t = a.fillna("").agg(" | ".join, axis=1); hit = t[t.str.contains(WORDS, case=False)]; o = dict(rows={k[:10]: int(v) for k, v in a.inventory_date.value_counts().sort_index().items()}, rows_with_a_word=len(hit)); print(hit.tolist())
    b = get("ajdm-rvz7", select="fiscal_year,vendor,sum(amount) as paid", where="upper(vendor) like 'IDEMIA%'", group="fiscal_year,vendor", limit=100); b["paid"] = b.paid.astype(float).round(2); o["paid"] = b.groupby("fiscal_year").paid.sum().round(2).to_dict(); print(o); json.dump(o, open("research/ailist/count.json", "w"), indent=1)
