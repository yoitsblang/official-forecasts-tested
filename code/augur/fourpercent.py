"""F429. School districts' estimated and real unrestricted savings against New York's 4% limit.
python -m augur.fourpercent load | join | count"""
import sys, re, json, zipfile, io, pathlib, collections
import pandas as pd
D = pathlib.DATA / "ptrc"
NY = pathlib.DATA / "govcash/ny"
OUT = pathlib.Path(__file__).resolve().parents[1] / "research/fourpercent"
CARDS = {2022: ("PTRC_2022-2023_FINAL.xlsx", "2022-23_Revote_PTRC_FINAL.xlsx"),
         2023: ("PTRC_23-24_FINAL.xlsx", "RE-VOTE_PTRC_2023-24_FINAL.xlsx"),
         2024: ("2024-25-ptrc-20240510-.xlsx", "2024-25-revote-ptrc.xlsx"),
         2025: ("2025-26-ptrc-20250509.xlsx", "2025-26-revote-ptrc.xlsx")}
BIG5 = {"New York", "Buffalo", "Rochester", "Syracuse", "Yonkers"}


def cards():
    """One row per district and year: the budget voted on, and the estimate for June 30 before it."""
    out = []
    for y, (main, _) in CARDS.items():
        d = pd.read_excel(D / main, dtype=str, header=0)
        c = list(d.columns)
        assert "Adjusted Unrestricted" in c[31] and "Adjusted Unrestricted" in c[32], c[29:]
        assert "Total Proposed Spending" in c[3]
        n = lambda s: pd.to_numeric(s.astype(str).str.replace(r"[,$\s]", "", regex=True), errors="coerce")
        out.append(pd.DataFrame(dict(year=y, beds=d[c[0]].astype(str).str.strip().str.zfill(6), name=d[c[1]].astype(str).str.strip(),
                   budget=n(d[c[3]]), est=n(d[c[32]]), last=n(d[c[31]]), pct=n(d[c[34]]))))
    e = pd.concat(out)
    return e[e.beds.str.match(r"^\d{6}$")]


def books():
    out = []
    for y in range(2021, 2026):
        z = zipfile.ZipFile(NY / f"{y}.zip")
        for n in z.namelist():
            if "school" not in n.lower() or not n.lower().endswith(".csv"):
                continue
            d = pd.read_csv(z.open(n), dtype=str, encoding="latin-1")
            d = d[d.ACCOUNT_CODE.isin(["A913", "A914", "A915", "A917"])]
            d["year"] = y
            out.append(d[["year", "MUNICIPAL_CODE", "ENTITY_NAME", "COUNTY", "PERIOD_END", "ACCOUNT_CODE", "AMOUNT"]])
    b = pd.concat(out); b["AMOUNT"] = b.AMOUNT.astype(float)
    b.to_parquet(D / "books.parquet"); print(b.groupby(["year", "ACCOUNT_CODE"]).size().unstack())


def key(s):
    s = s.upper().replace("-", " ").replace(".", " ").replace("'", "")
    s = re.sub(r"\bSAINT\b", "ST", s); s = re.sub(r"\bMOUNT\b", "MT", s); s = re.sub(r"\bFORT\b", "FT", s)
    return re.sub(r"[^A-Z0-9]", "", s)


def join():
    c, b = cards(), pd.read_parquet(D / "books.parquet")
    ent = b.drop_duplicates("MUNICIPAL_CODE", keep="last")[["MUNICIPAL_CODE", "ENTITY_NAME", "COUNTY"]]
    a = b[b.ACCOUNT_CODE == "A917"].groupby(["MUNICIPAL_CODE", "year"]).AMOUNT.sum().unstack()
    c1 = c.sort_values("year").groupby("beds").agg(name=("name", "last"))
    last = c.set_index(["beds", "year"])["last"].unstack(); est = c.set_index(["beds", "year"])["est"].unstack()
    # county number -> county, learned from unique name matches
    kk = {m: key(re.sub(r"\b(Enlarged|Central|Union Free|Common|City|Consolidated)?\s*(City )?School District.*", "", n)) for m, n in zip(ent.MUNICIPAL_CODE, ent.ENTITY_NAME)}
    full = {m: key(n) for m, n in zip(ent.MUNICIPAL_CODE, ent.ENTITY_NAME)}
    cty = dict(zip(ent.MUNICIPAL_CODE, ent.COUNTY)); nm = dict(zip(ent.MUNICIPAL_CODE, ent.ENTITY_NAME))
    strip = lambda s: re.sub(r"\s+(CSD?|UFSD?|UF|SD|CITY SD|CITY S|CITY|CENTR.*|UNION.*|SCHOO?.*|COMN?.*|C|U|S|CS|UN)$", "", s.strip())
    cand = {}
    for beds, n in c1.name.items():
        k = key(strip(strip(n))); raw = key(n)
        cand[beds] = [m for m in full if kk[m] == k or full[m].startswith(raw) or (len(k) >= 5 and full[m].startswith(k))]
    vote = collections.defaultdict(collections.Counter)
    for beds, ms in cand.items():
        if len(ms) == 1: vote[beds[:2]][cty[ms[0]]] += 1
    cm = {k: v.most_common(1)[0][0] for k, v in vote.items()}
    # money check: a report card repeats last June's real figure, so equal amounts confirm a match
    amounts = collections.defaultdict(set)
    for (m, y), v in a.stack().dropna().items(): amounts[(y, round(v))].add(m)
    rows, bad = [], []
    for beds, ms in cand.items():
        same = [m for m in ms if cty[m] == cm.get(beds[:2])]
        pick = same if len(same) >= 1 else ms if len(ms) == 1 else []
        hit = collections.Counter()
        for y in CARDS:
            v = last.loc[beds, y] if y in last else None
            if v == v and v and v > 1000:
                for m in amounts.get((y - 1, round(v)), ()): hit[m] += 1
        how = "name"
        if len(pick) > 1:
            ex = [m for m in pick if kk[m] == key(strip(strip(c1.name[beds])))]
            pick = ex if len(ex) == 1 else [m for m in pick if hit[m]]
            how = "name+"
        if len(pick) != 1:
            pick = [m for m, n in hit.items() if n >= 2 and cty[m] == cm.get(beds[:2])]; how = "amount"
        if len(pick) != 1: bad.append((beds, c1.name[beds], [nm[m] for m in ms])); continue
        rows.append((beds, c1.name[beds], pick[0], nm[pick[0]], cty[pick[0]], how, hit[pick[0]]))
    j = pd.DataFrame(rows, columns=["beds", "card", "code", "entity", "county", "how", "money"])
    dup = j[j.duplicated("code", keep=False)]
    j.to_csv(D / "join.csv", index=False)
    print(len(c1), "districts;", len(j), "matched;", j.how.value_counts().to_dict(), "| money confirms", (j.money > 0).sum())
    print("double:", dup.to_string()); print("not matched:"); [print("  ", x) for x in bad]


def table():
    c = cards(); j = pd.read_csv(D / "join.csv", dtype={"beds": str, "code": str})
    b = pd.read_parquet(D / "books.parquet")
    a = b.pivot_table(index=["MUNICIPAL_CODE", "year"], columns="ACCOUNT_CODE", values="AMOUNT", aggfunc="sum").reset_index()
    a.columns.name = None
    t = c.merge(j[["beds", "code", "entity", "county"]], on="beds").merge(a, left_on=["code", "year"], right_on=["MUNICIPAL_CODE", "year"], how="left")
    t = t[~t.entity.str.contains("Buffalo City|Rochester City|Syracuse City|Yonkers City")]
    t["no_book"] = t.A917.isna()
    t["said"] = t.est / t.budget * 100; t["had"] = t.A917 / t.budget * 100
    t["over"] = (t.A917 - .04 * t.budget).clip(lower=0)
    t.to_parquet(D / "table.parquet"); return t


def count():
    t = table(); r = {}
    print("rows", len(t), "no book", t.no_book.groupby(t.year).sum().to_dict(), "no estimate", t.said.isna().groupby(t.year).sum().to_dict())
    t = t[t.had.notna() & t.said.notna() & (t.budget > 0)]
    for y, g in t.groupby("year"):
        fine = g[g.said <= 4.04]; d = g.had - g.said
        r[y] = dict(districts=len(g), told_fine=len(fine), fine_but_over=int((fine.had > 4.1).sum()), fine_but_over5=int((fine.had > 5).sum()), fine_but_over8=int((fine.had > 8).sum()),
                    exactly4=int(((g.said >= 3.95) & (g.said <= 4.04)).sum()), told_over=int((g.said > 4.04).sum()), over=int((g.had > 4.1).sum()), over5=int((g.had > 5).sum()),
                    money_over=round(g.over.sum() / 1e6, 1), money_over_told_fine=round(fine.over.sum() / 1e6, 1),
                    above=int((d > .5).sum()), below=int((d < -.5).sum()), mid_said=round(g.said.median(), 2), mid_had=round(g.had.median(), 2))
        print(y, r[y])
    w = t.pivot(index="beds", columns="year", values="had"); s = t.pivot(index="beds", columns="year", values="said")
    full = w.dropna().index
    r["all4"] = dict(districts=len(full), over_all_four=int((w.loc[full] > 4.1).all(axis=1).sum()),
                     fine_but_over_all_four=int(((w.loc[full] > 4.1) & (s.loc[full] <= 4.04)).all(axis=1).sum()))
    n = ((w > 4.1) & (s <= 4.04)).sum(axis=1); r["times_fine_but_over"] = n.value_counts().sort_index().to_dict()
    print(r["all4"], r["times_fine_but_over"])
    g = t[t.year == 2025]; g = g[g.said <= 4.04].sort_values("had", ascending=False)
    print(g[["entity", "county", "budget", "est", "A917", "said", "had", "over", "A915", "A914"]].head(25).round(2).to_string())
    json.dump(r, open(OUT / "summary.json", "w"), indent=1)

NEXT = {2022: CARDS[2023][0], 2023: CARDS[2024][0], 2024: CARDS[2025][0], 2025: "2026-27-ptrc-final.xlsx"}


def final():
    """Adds the later card's own final figure, and taxes. Writes totals only."""
    n = lambda s: pd.to_numeric(s.astype(str).str.replace(r"[,$\s]", "", regex=True), errors="coerce")
    t = table(); t = t[t.had.notna()]
    r = json.load(open(OUT / "summary.json")); r["repeats"] = {}
    for y, f in NEXT.items():
        d = pd.read_excel(D / f, dtype=str)
        g = t[t.year == y].merge(pd.DataFrame(dict(beds=d.iloc[:, 0].astype(str).str.strip().str.zfill(6), rep=n(d.iloc[:, 31]))), on="beds")
        x = g[((g.rep - g.est).abs() <= 2) & ((g.A917 - g.rep).abs() > .005 * g.budget)]
        h = x[(x.had > 4.1) & (x.said <= 4.04)]
        r["repeats"][y] = dict(repeated_but_books_differ=len(x), over_limit_but_card_says_fine=len(h), money_over=round(float(h.over.sum()) / 1e6, 1))
    d = pd.read_excel(D / CARDS[2025][0], dtype=str)
    g = t[(t.year == 2025) & (t.had > 4.1)].merge(pd.DataFrame(dict(beds=d.iloc[:, 0].astype(str).str.strip().str.zfill(6), l0=n(d.iloc[:, 13]), l1=n(d.iloc[:, 14]))), on="beds")
    up = g[g.l1 > g.l0]
    r["taxes_2025_26"] = dict(over_limit=len(g), raised_levy=len(up), raise_sum=round(float((up.l1 - up.l0).sum()) / 1e6, 1), excess_covers_raise=int((up.over >= up.l1 - up.l0).sum()), money_over_of_raisers=round(float(up.over.sum()) / 1e6, 1))
    print(r["repeats"], r["taxes_2025_26"]); json.dump(r, open(OUT / "summary.json", "w"), indent=1)


def picture(img):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = json.load(open(OUT / "summary.json")); ys = [2022, 2023, 2024, 2025]
    fig, a = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw=dict(width_ratios=[1, 1.15])); fig.patch.set_facecolor("white")
    v = [r[str(y)]["over"] for y in ys]; m = [r[str(y)]["money_over"] for y in ys]
    a[0].bar(range(4), m, color="#2a6f97", width=.62)
    for i in range(4): a[0].text(i, m[i] + 12, f"\\${m[i]:.0f}M\n{v[i]} districts", ha="center", fontsize=11)
    a[0].set_xticks(range(4), [f"June {y}" for y in ys], fontsize=11); a[0].set_yticks([]); a[0].set_ylim(0, 1080)
    a[0].set_title("School savings above New York's 4% limit", fontsize=13, loc="left")
    b = a[1]; lab = ["June 2024", "June 2025"]; card = [4.0, 4.0]; aud = [18.6, 25.8]
    for i in range(2):
        b.bar(i - .2, card[i], .36, color="#b9c4cc"); b.bar(i + .2, aud[i], .36, color="#c8553d")
        b.text(i - .2, card[i] + .5, "4%", ha="center", fontsize=12); b.text(i + .2, aud[i] + .5, f"{aud[i]}%", ha="center", fontsize=12, weight="bold")
    b.axhline(4, color="#444", lw=1, ls="--"); b.text(-.53, 4.4, "limit", ha="left", fontsize=10, color="#444")
    b.set_xticks(range(2), lab, fontsize=11); b.set_yticks([]); b.set_ylim(0, 31); b.set_xlim(-.55, 1.55)
    b.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#b9c4cc"), plt.Rectangle((0, 0), 1, 1, color="#c8553d")], labels=["Report card shown to voters a year later", "Independent auditor"], frameon=False, loc="upper left", fontsize=11)
    b.set_title("Norwich City School District: savings as a share of the budget", fontsize=13, loc="left")
    for x in a:
        for k in ("top", "right", "left"): x.spines[k].set_visible(False)
    fig.tight_layout(); fig.savefig(img, dpi=130)


if __name__ == "__main__":
    {"load": books, "join": join, "count": count, "final": final}[sys.argv[1]]()
