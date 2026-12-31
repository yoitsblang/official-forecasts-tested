"""F696. Does the California Controller's public ledger add up?  python -m augur.caaudit <folder>
Reads each ledger in pieces, keeps the lines that are not zero, one parquet each, and prints totals by year."""
import sys, pandas as pd
from pathlib import Path

LEDGERS = {"cityexp": "ju3w-4gxp", "cityrev": "rrtv-rsj9", "couexp": "uctr-c2j8", "courev": "emxv-k8xv", "disexp": "m9u3-wdam", "disrev": "nkv3-m73r", "taxall": "4r6b-cjt3", "taxlevy": "km92-7amc", "strexp": "kpck-fpqv", "strrev": "tqrm-tuus", "roaexp": "4mhm-c4s8", "roarev": "p9rj-zr5m", "retadd": "w4mn-kbdb", "retded": "tghp-v9pz", "traexp": "6j8m-zatt", "trarev": "kswn-qt8j", "tpaexp": "32vn-k3k8", "tparev": "dmrd-57th"}
fix = lambda c: c.replace("_", "").lower()


def prep(D, size=200000):
    for k, i in LEDGERS.items():
        if (D / f"{k}.pq").exists(): continue
        L, n = [], 0
        for d in pd.read_csv(D / f"{i}.csv", low_memory=False, dtype=str, chunksize=size):
            n += len(d); d.columns = [fix(c) for c in d.columns]; d = d.rename(columns={"values": "value"}); d["value"] = pd.to_numeric(d.value, errors="coerce"); d = d[d.value.fillna(0) != 0]; d["fiscalyear"] = pd.to_numeric(d.fiscalyear, errors="coerce").astype("int16")
            c = [x for x in ("category", "subcategory", "subcategory1", "subcategory2") if x in d]; p = d[c[0]].fillna("") if c else pd.Series("", index=d.index)
            for x in c[1:]: p = p + "|" + d[x].fillna("")
            d["path"] = p; L.append(d[["entityname", "fiscalyear", "path", "linedescription", "value"] + [x for x in ("county", "entitytype", "activity", "estimatedpopulation", "benefittype") if x in d]])
        d = pd.concat(L, ignore_index=True); d.to_parquet(D / f"{k}.pq"); y = d.groupby("fiscalyear").agg(places=("entityname", "nunique"), nonzero=("value", "size"), total=("value", "sum")); y["total"] = (y.total / 1e9).round(2)
        print("##", k, "lines", n, "not zero", len(d), "repeated not-zero lines", int(d.duplicated().sum())); print(y.T.to_string(), flush=True)


if __name__ == "__main__": prep(Path(sys.argv[1]))
