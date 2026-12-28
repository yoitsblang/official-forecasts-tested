"""State aid to Connecticut companies: which job promises were never checked? (F435)  get | count"""
import json, os, subprocess, sys
import pandas as pd
D = "AUGUR_DATA/decd"; FILE_DAY = pd.Timestamp("2026-01-28")
SRC = {"port.csv": "https://data.ct.gov/resource/xnw3-nytd.csv?$limit=500000",
       "w23.csv": "http://web.archive.org/web/20230610145113id_/https://data.ct.gov/resource/xnw3-nytd.csv"}


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(r"[$,\s]", "", regex=True), errors="coerce")


def load(name="port.csv"):
    d = pd.read_csv(f"{D}/{name}", low_memory=False)
    d["day"] = pd.to_datetime(d.contract_execution_date)
    d["money"] = num(d.total_assistance)
    d["jobs"] = num(d.per_contract_full_time_ct_jobs_to_be_retained).fillna(0) + num(d.per_contract_full_time_ct_jobs_to_be_created).fillna(0)
    d["s"] = d.job_obligation_status.fillna("").str.strip().str.lower().replace({"met goal": "met"})
    d["age"] = (FILE_DAY - d.day).dt.days / 365.25
    d["exp"] = d.funding_source.str.contains("Express")
    d["k"] = d.company_name.str.lower().str.replace(r"[^a-z0-9]", "", regex=True) + "|" + d.day.dt.strftime("%Y%m%d") + "|" + d.money.round().fillna(0).astype("int64").astype(str)
    return d


def get():
    os.makedirs(D, exist_ok=True)
    for f, u in SRC.items():
        subprocess.run(["curl", "-s", "-L", "-m", "100", "-A", "ResearchClient/1.0", "-o", f"{D}/{f}", u], check=True, creationflags=0x08000000)


def count():
    d, o = load(), load("w23.csv")
    t = lambda x: dict(contracts=int(len(x)), money=float(x.money.sum()), jobs=int(x.jobs.sum()))
    p = d[d.s == "pending"]; e = p[p.exp]; done = d[d.exp & d.s.isin(["met", "not met"])]
    yr = d[d.exp].groupby("fiscal_year").s.agg(contracts="size", waiting=lambda s: int((s == "pending").sum()), met=lambda s: int((s == "met").sum()), not_met=lambda s: int((s == "not met").sum()))
    m = o.merge(d[["k", "s"]], on="k", suffixes=("_2023", "")); w = m[m.s_2023 == "pending"]
    r = dict(all=t(d), waiting=t(p), express_all=t(d[d.exp]), express_waiting=t(e), express_waiting_past_36_months=t(e[e.age > 3]), express_waiting_over_5_years=t(e[e.age > 5]),
             express_waiting_over_8_years=t(e[e.age > 8]), express_waiting_over_10_years=t(e[e.age > 10]), other_waiting=t(p[~p.exp]),
             express_youngest_waiting=str(e.day.max().date()), express_oldest_waiting=str(e.day.min().date()),
             express_checked=dict(met=int((done.s == "met").sum()), not_met=int((done.s == "not met").sum())),
             since_june_2023=dict(lines_saved=int(len(o)), found_again=int(len(m)), waiting_then=int(len(w)), still_waiting=int((w.s == "pending").sum()), now_met=int((w.s == "met").sum()), now_not_met=int((w.s == "not met").sum())),
             express_by_year={int(k): {a: int(b) for a, b in v.items()} for k, v in yr.to_dict("index").items()})
    json.dump(r, open("research/decdjobs/summary.json", "w"), indent=1); print(json.dumps(r, indent=1)); return r


if __name__ == "__main__":
    {"get": get, "count": count}[sys.argv[1]]()
