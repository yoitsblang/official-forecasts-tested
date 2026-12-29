"""Road projects Congress named (Highway Infrastructure Programs), 2022 to 2024: how much is committed? python -m augur.roadmoney [ST]"""
import csv, json, sys, zipfile
import pandas as pd
D = "AUGUR_DATA/namedmoney/"
CODE = {2022: "Y928", 2023: "Y926", 2024: "Y603"}   # the highway administration's own code for each year's named projects (its memos of March 21, 2023 and May 10, 2024)

def projects():
    out = []
    for f, y in (("2022-2023", None), ("2024", "2024")):
        rows = list(csv.reader(open(D + f"gao/{f} Tracking the Funds data.csv", encoding="utf-8-sig", errors="replace")))
        d = pd.DataFrame(rows[7:], columns=[c.strip() or f"c{i}" for i, c in enumerate(rows[6])])
        if y: d["Fiscal Year of Appropriation"] = y
        out.append(d[d.Agency.str.contains("Transportation") & d.Account.str.contains("Highway Infrastructure")])
    d = pd.concat(out, ignore_index=True)
    return pd.DataFrame(dict(fy=d["Fiscal Year of Appropriation"].str.extract(r"(20\d\d)")[0].astype(int), st=d.Location.str.strip(), proj=d["Project/Recipient"], amt=pd.to_numeric(d.Amount.str.replace(r"[^\d.]", "", regex=True))))

def committed():
    a = pd.DataFrame(json.load(open(D + "road_awards.json"))).drop_duplicates("Award ID"); a["amt"] = a["Award Amount"].astype(float); a["fy"] = 0
    for y, c in CODE.items(): a.loc[a["Award ID"].str[13:17] == c, "fy"] = y
    return a[a.fy > 0]

def account(sym, col):
    z = zipfile.ZipFile(D + "accounts/dot_account_balances.zip"); d = pd.read_csv(z.open(z.namelist()[0]), dtype=str)
    return float(d.loc[d.treasury_account_symbol == sym, col].iloc[0])

def main():
    p, a = projects(), committed(); t = {}
    for y in CODE:
        x, c = p[p.fy == y], a[a.fy == y]; t[y] = pd.DataFrame(dict(named=x.groupby("st").amt.sum(), committed=c.groupby("st").amt.sum())).fillna(0); t[y]["open"] = t[y].named - t[y].committed; t[y]["share"] = t[y].committed / t[y].named
        print(y, len(x), f"projects ${x.amt.sum():,.0f} | committed in {len(c)} grants ${c.amt.sum():,.0f} = {c.amt.sum()/x.amt.sum():.1%} | last commitment {c['Base Obligation Date'].max()}")
    o = account("069-2026/2027-0548-000", "unobligated_balance"); n = p[p.fy == 2023].amt.sum(); print(f"2023 money given back for one more year (account): ${o:,.2f} = {o/n:.1%}")
    s = t[2023]; print(s[s.named >= 5e6].sort_values("share").head(12).round(3).to_string()); print("2024 lowest:"); print(t[2024][t[2024].named >= 5e6].sort_values("share").head(14).round(3).to_string())
    if len(sys.argv) > 1:
        st = sys.argv[1].upper(); print(p[p.st == st].to_string(max_colwidth=90)); c = a[a.st == st]
        for _, r in c.sort_values(["fy", "amt"]).iterrows(): print(r.fy, r["Award ID"], r.amt, r["Base Obligation Date"], r.Description[15:110])
        for y in CODE: print(y, t[y].loc[st].to_dict())

if __name__ == "__main__":
    main()
