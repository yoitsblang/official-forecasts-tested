"""F487: approved school building projects without a state payment. Rules: research/schoolstart/PLAN.md.
python -m augur.schoolstart get | count   (project list and payments by contract: augur.schoolaudit get)"""
import io, json, sys, urllib.parse, urllib.request
import pandas as pd
D = "AUGUR_DATA/schoolaudit/"
ask = lambda q: urllib.request.urlopen(urllib.request.Request("https://data.ct.gov/resource/ajdm-rvz7.csv?" + urllib.parse.urlencode(q), headers={"User-Agent": "ResearchClient/1.0"}), timeout=170).read()

def get():
    p = pd.read_csv(D + "pay.csv", low_memory=False); print(p.groupby([c for c in ("department", "program", "expense_category") if c in p]).amount.agg(["size", "sum"]).sort_values("sum").tail(8).to_string())
    names = p.department.value_counts().head(4).index.tolist(); out = []
    for n in names: q = pd.read_csv(io.BytesIO(ask({"$limit": 200000, "$where": f"department='{n}'"})), low_memory=False); print(n, len(q)); out.append(q)
    pd.concat(out).to_csv(D + "line.csv", index=False)

def table():
    a = pd.read_csv(D + "projects.csv"); a["contract_id"] = a.contract_id.astype(str).str.strip(); p = pd.read_csv(D + "pay.csv", low_memory=False); p = p[~p.payment_status.astype(str).str.startswith("Void")]
    g = a.groupby("contract_id").agg(district=("district_name", "first"), school=("school_name", "first"), kind=("type_of_grant", "first"), year=("fiscal_year_of_award", "first"), status=("project_status", "first"), cost=("estimated_project_cost", "sum"), grant=("estimated_grant", "sum")).reset_index()
    g["paid"] = g.contract_id.map(p.groupby("contract_number").amount.sum()).fillna(0); return g

def count():
    g = table(); z = g[(g.year >= 2019) & (g.year <= 2023)]; print(z.groupby("year").agg(n=("grant", "size"), grant=("grant", "sum")).join(z[z.paid == 0].groupby("year").agg(none=("grant", "size"), dollars=("grant", "sum")))); n = z[z.paid == 0].sort_values("grant", ascending=False); print(len(n), n.grant.sum(), n.status.value_counts().to_dict()); print(n[["contract_id", "district", "school", "year", "status", "cost", "grant"]].to_string(index=False)); n.to_csv(D + "none.csv", index=False)

if __name__ == "__main__": {"get": get, "count": count}[sys.argv[1]]()
