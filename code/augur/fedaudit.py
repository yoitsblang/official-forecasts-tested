"""F417: federal single audits of towns: how late, who is missing, with Stamford in detail. Plan: research/fedaudit/PLAN.md. python -m augur.fedaudit get | count | calls | seal
W holds the Federal Audit Clearinghouse's full files (general, findings, findings_text, federal_awards)."""
import json, re, sys
import pandas as pd

W = "AUGUR_DATA/fac/"; URL = "https://app.fac.gov/dissemination/public-data/gsa/full/"; T = pd.Timestamp; COLS = ["report_id", "auditee_name", "auditee_ein", "auditee_uei", "auditee_city", "auditee_state", "fy_end_date", "fac_accepted_date", "entity_type", "total_amount_expended", "resubmission_version"]


def norm(s):
    s = re.sub(r"[^A-Z0-9 ]", " ", str(s).upper()); s = re.sub(r"\b(CONNECTICUT|CT|INC|THE|OF|AND|DBA)\b", " ", s); return " ".join(sorted(s.split()))


def table(f=None):
    g = pd.read_csv(f or W + "general.csv", dtype=str, usecols=COLS); g["amt"] = pd.to_numeric(g.total_amount_expended, errors="coerce"); g["fy"] = pd.to_datetime(g.fy_end_date, errors="coerce"); g["acc"] = pd.to_datetime(g.fac_accepted_date, errors="coerce"); g["key"] = g.auditee_state + "|" + g.auditee_name.map(norm)
    # one body = one group: rows that share a state and tax number, a UEI or a cleaned name
    par = {}
    def find(x):
        while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
        return x
    for e, u, k, st in zip(g.auditee_ein, g.auditee_uei, g.key, g.auditee_state):
        a = find("k" + str(k))
        for z in (("e" + str(st) + str(e)) if re.fullmatch(r"\d{9}", str(e)) and str(e) != "000000000" else None, ("u" + str(u)) if re.fullmatch(r"[A-Z0-9]{12}", str(u)) else None):
            if z: par[find(z)] = a; a = find(a)
    g["body"] = [find("k" + str(k)) for k in g.key]; g["due"] = g.fy + pd.offsets.MonthEnd(9); g = g.sort_values("acc").drop_duplicates(["body", "fy"]); g["late"] = (g.acc - g.due).dt.days; return g


def june(g): x = g[g.fy.dt.month == 6].copy(); x["y"] = x.fy.dt.year; return x


def rates(L, least=0):
    W_ = L.pivot_table(index="body", columns="y", values="acc", aggfunc="min"); A = L.pivot_table(index="body", columns="y", values="amt", aggfunc="max"); r = {}
    for y in (2022, 2023, 2024):
        c = T(y + 1, 12, 27); h = W_[(A[y - 1] >= least) & W_[y - 1].notna()]; o = h[h[y].isna() | (h[y] > c)]; n = o[y]; m = o[y + 1]; r[y] = dict(open=len(o), jan31=int((n <= T(y + 2, 1, 31)).sum()), mar31=int((n <= T(y + 2, 3, 31)).sum()), jun30=int((n <= T(y + 2, 6, 30)).sum()), ever=int(n.notna().sum()), next_on_time=int((m <= T(y + 2, 4, 15)).sum()))
    return r


def count():
    g = table(); L = june(g[g.entity_type == "local"]); r = dict(newest=str(g.acc.max().date()), late={})
    for y in range(2016, 2025):
        x = L[L.y == y]; c = x[x.auditee_state == "CT"]; o = x[x.auditee_state != "CT"]; r["late"][y] = dict(ct_n=len(c), ct_late=round((c.late > 30).mean() * 100, 1), ct_half_year=round((c.late > 180).mean() * 100, 1), rest_n=len(o), rest_late=round((o.late > 30).mean() * 100, 1), rest_half_year=round((o.late > 180).mean() * 100, 1))
    b = L[(L.y == 2024) & (L.amt >= 4e7)]; s = L[L.auditee_name.str.contains("CITY OF STAMFORD", case=False) & ~L.auditee_name.str.contains("HOUSING", case=False) & (L.auditee_state == "CT")].sort_values("y"); mine = s[s.y == 2024].late.iloc[0]; r["big_2024"] = dict(n=len(b), later_than_stamford=int((b.late > mine).sum()))
    r["stamford"] = [dict(year=int(x.y), accepted=str(x.acc.date()), days_late=int(x.late), federal=int(x.amt)) for x in s.itertuples()]
    c = L[L.auditee_state == "CT"]; p = c.pivot_table(index="body", columns="y", values="amt", aggfunc="max"); last = p[[2021, 2022, 2023, 2024]].ffill(axis=1)[2024]; m = p.index[(p[[2021, 2022, 2023, 2024]].notna().sum(axis=1) >= 3) & (last >= 2e6) & p[2025].isna()]; m = m[~m.isin(g.body[(g.fy >= "2025-01-01") & (g.fy <= "2025-12-31")])]; nm = c.sort_values("y").groupby("body").agg(name=("auditee_name", "last"), last_year=("y", "max")); r["missing_2025"] = [dict(name=nm.name[k], last_year=int(nm.last_year[k]), federal=int(last[k])) for k in last[m].sort_values(ascending=False).index]
    r["ct_on_time"] = {y: int((c[c.y == y].acc <= T(y + 1, 3, 31)).sum()) for y in range(2021, 2026)}
    r["rates_us"] = rates(L); r["rates_us_10m"] = rates(L, 1e7); r["rates_ct"] = rates(L[L.auditee_state == "CT"]); json.dump(r, open("research/fedaudit/audit.json", "w"), indent=1); print(json.dumps(r, indent=0))


def chart(out="public_repo/findings/img/stamford-federal-audits.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = json.load(open("research/fedaudit/audit.json")); S = {x["year"]: x["days_late"] for x in r["stamford"]}; O, B, G = "#D9541E", "#3E6A93", "#9DB4CC"; Y = list(range(2016, 2026)); open_ = (T(2026, 12, 28) - T(2026, 3, 31)).days
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, a = plt.subplots(figsize=(12, 5.6)); a.axhline(0, color="#777", lw=1.2)
    for i, y in enumerate(Y):
        v = S.get(y, open_); c = B if v <= 0 else G if y == 2021 else O; a.bar(i, v, width=.66, color=c if y < 2025 else "white", edgecolor=c, lw=2, hatch=None if y < 2025 else "//")
        a.text(i, v + (12 if v > 0 else -12), f"{abs(v)} days\n" + ("early" if v <= 0 else "after, but the\ndeadline was\nextended" if y == 2021 else "late" if y < 2025 else "late so far,\nnot in yet"), ha="center", va="bottom" if v > 0 else "top", color="#333", fontsize=11, linespacing=1.1)
    a.set_xticks(range(len(Y)), Y); a.set_yticks([]); a.set_ylim(-160, 650); a.tick_params(length=0); a.set_xlabel("City year that ended on June 30 of"); a.set_title("Stamford's audit of its federal money, against the March 31 deadline", loc="left", fontweight="bold", fontsize=15)
    for s in ("top", "right", "left", "bottom"): a.spines[s].set_visible(False)
    fig.text(.012, .012, "Source: Federal Audit Clearinghouse, day of acceptance, read December 28, 2026.", color="#777", fontsize=9.5); fig.subplots_adjust(left=.03, right=.985, top=.91, bottom=.16); fig.savefig(out, dpi=140)


def fresh():
    """Today's full file from the clearinghouse (about 275 MB), read once a day."""
    import os, time, requests
    f = W + "general_now.csv"
    if not os.path.exists(f) or time.time() - os.path.getmtime(f) > 72000:
        with requests.get(URL + "general.csv", headers={"User-Agent": "ResearchClient/1.0"}, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(f + ".part", "wb") as o:
                for b in r.iter_content(1 << 20): o.write(b)
        os.replace(f + ".part", f)
    return f


def resolve(pr, f=None):
    """Accepted on or before the day in the call? The file keeps the acceptance date, so a late look gives the same answer."""
    r = pr["resolve"]; g = pd.read_csv(f or fresh(), dtype=str, usecols=COLS) if r["what"] == "in" else table(f or fresh()); by = T(r["by"])
    if r["what"] == "in":
        x = g[(g.auditee_ein == r["ein"]) & g.fy_end_date.str.startswith(r["fy"])]; a = pd.to_datetime(x.fac_accepted_date).min()
        if pd.to_datetime(g.fac_accepted_date, errors="coerce").max() < by: return None
        yes = pd.notna(a) and a <= by; return dict(actual=str(a.date()) if pd.notna(a) else "not in", hit=bool(yes == r["want_yes"]), note="Federal Audit Clearinghouse")
    if g.acc.max() < by: return None
    L = june(g[g.entity_type == "local"]); v = int(((L.auditee_state == "CT") & (L.y == r["y"]) & (L.acc <= by)).sum()); return dict(actual=v, hit=bool(pr["lo"] <= v <= pr["hi"]), note="Federal Audit Clearinghouse")


def calls():
    B = "Time between the city's financial audit and its federal audit in the last years (Stamford 27, 171 and 115 days; Danbury 163), and how fast overdue audits of towns came in across the country. A judgement on these numbers, not a tested method"; O = []
    def add(k, st, c, ein, fy, by, yes, due): O.append(dict(id=f"fedaudit-{k}", category="connecticut", horizon="month", due=due, statement=st, confidence=c, point=None, lo=None, hi=None, unit="", basis=B, watch="the auditor's own schedule", resolve=dict(method="fedaudit", what="in", ein=ein, fy=fy, by=by, want_yes=yes)))
    S, D, H = "066001897", "066001868", "066002014"
    add("stamford25-jan", "Stamford's federal audit for the year to June 2025, due March 31, 2026, is still not in on January 31, 2027.", .9, S, "2025-06", "2027-01-31", False, "2027-02-03")
    add("stamford25-mar", "Stamford's federal audit for the year to June 2025 is in by March 31, 2027, a year late.", .57, S, "2025-06", "2027-03-31", True, "2027-04-03")
    add("stamford25-jun", "Stamford's federal audit for the year to June 2025 is in by June 30, 2027.", .87, S, "2025-06", "2027-06-30", True, "2027-07-03")
    add("stamford26-mar", "Stamford misses the March 31, 2027 deadline for its federal audit of the year to June 2026.", .95, S, "2026-06", "2027-03-31", False, "2027-04-03")
    add("danbury25-mar", "Danbury's federal audit for the year to June 2025 is in by March 31, 2027.", .6, D, "2025-06", "2027-03-31", True, "2027-04-03")
    add("danbury25-jun", "Danbury's federal audit for the year to June 2025 is in by June 30, 2027.", .87, D, "2025-06", "2027-06-30", True, "2027-07-03")
    add("hamden24-mar", "Hamden's federal audit for the year to June 2024, due March 31, 2025, is still not in on March 31, 2027.", .7, H, "2024-06", "2027-03-31", False, "2027-04-03")
    O.append(dict(id="fedaudit-ct-ontime-2026", category="connecticut", horizon="month", due="2027-04-03", statement="Between 94 and 118 of Connecticut's towns and other local bodies hand in their federal audit for the year to June 2026 by the March 31, 2027 deadline (a year earlier 119).", confidence=.8, point=106., lo=94., hi=118., unit="audits", basis="119, 119, 123 and 119 in the last four years, 107 to 113 of them above $1 million; the limit rises from $750,000 to $1 million and pandemic money ends. A judgement", watch="an extension from Washington", resolve=dict(method="fedaudit", what="count", y=2026, by="2027-03-31")))
    return O


def seal():
    from datetime import datetime
    from . import predictions as P
    O = calls(); [print(p["id"], "|", p["statement"], "|", p["confidence"]) for p in O]; bid = "CTA20261228"
    assert not any(r["kind"] == "batch" and r["payload"].get("batch") == bid for r in P._recs()); P._append("batch", dict(made=datetime.now().isoformat(timespec="seconds"), batch=bid, predictions=O)); print(P.verify())


def test():
    """The scorer on answers that are known already."""
    f = W + "general.csv"; k = lambda ein, fy, by, yes: resolve(dict(resolve=dict(what="in", ein=ein, fy=fy, by=by, want_yes=yes)), f); S = "066001897"
    a = k(S, "2024-06", "2026-06-08", True); b = k(S, "2024-06", "2026-06-07", True); c = k(S, "2025-06", "2026-12-20", False); d = k(S, "2025-06", "2027-01-31", False); e = resolve(dict(lo=119, hi=119, resolve=dict(what="count", y=2025, by="2026-03-31")), f); print(a, b, c, d, e, sep="\n"); assert a["hit"] and not b["hit"] and c["hit"] and d is None and e["hit"]


if __name__ == "__main__": dict(count=count, chart=chart, seal=seal, test=test, calls=lambda: [print(p["id"], p["statement"], p["confidence"]) for p in calls()])[sys.argv[1]]()
