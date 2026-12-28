"""F419: recovery money (assistance number 21.027) and missing federal audits.

python -m augur.noaudit count   ->  research/noaudit/audit.json

Treasury's quarterly recipient files (built by augur.recovery) against the
Federal Audit Clearinghouse's full general file. Plan: research/noaudit/PLAN.md
"""
import collections, json, re, sys, unicodedata
from pathlib import Path
from .paths import DATA
import pandas as pd

R = Path(__file__).resolve().parent.parent
D = DATA / "fac"
OUT = R / "research/noaudit/audit.json"
LIST = R / "research/noaudit/list_2026-12-28.json"      # frozen when the forecast was sealed
ABB = dict(zip("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR GU AS VI MP".split(),
    "Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming,Puerto Rico,Guam,American Samoa,Virgin Islands,Northern Mariana Islands".split(",")))
TO = {v: a for a, v in ABB.items()} | {"U.S. Virgin Islands": "VI", "Commonwealth of the Northern Mariana Islands": "MP"}
DROP = set("THE OF AND INC GOVERNMENT CONSOLIDATED UNIFIED METROPOLITAN METRO BOARD COMMISSIONERS COMMISSIONER COMMISSION SUPERVISORS COURT FISCAL MUNICIPALITY MUNICIPIO MUNCIPALITY MUNICIPAL GOBIERNO DE DEL CORPORATION GOVERNMENTAL ADMINISTRATION AUDITOR TREASURER CHARTER AUTONOMOUS JURY POLICE CITY TOWN COUNTY TOWNSHIP VILLAGE BOROUGH PARISH CHARTERED COUNCIL C O OFFICE COMPTROLLER PUBLIC ACCOUNTS STATE COMMONWEALTH ACCOUNTING FINANCIAL MANAGEMENT NOTED EIN PRESIDENT QUORUM LEVY US U S FEDERAL AWARDS AWARD PROGRAM PROGRAMS SPECIAL".split())
BAD = re.compile(r"\b(SCHOOLS?|HOUSING|UNIVERSITY|COLLEGE(?! PARK| STATION)|AUTHORITY|HOSPITAL|DISTRICT(?! OF COLUMBIA$)|AGENCY|LIBRARY|SHERIFF|AIRPORT|ACADEMY|FOUNDATION|DEPARTMENT|CENTER|ASSOCIATION|WATER|TRANSIT|DEVELOPMENT|EDUCATION|HEALTH|CPW|CORP|COURTS)\b", re.I)
# one body, two very different names: Treasury's recipient -> the Clearinghouse's name in that state
ALIAS = {("HI", "State of Hawaii"): r"^(STATE OF HAWAII$|STATE OF HAWAII,? DEPARTMENT OF (ACCOUNTING|BUDGET))", ("NM", "State Of New Mexico"): r"^STATE OF NEW MEXICO$",
         ("IN", "City Of Indianapolis and Marion County, Indiana"): r"^CITY OF INDIANAPOLIS$", ("FL", "City Of Jacksonville Duval County Portion, Florida"): r"^CITY OF JACKSONVILLE(, FLORIDA)?$",
         ("LA", "Baton Rouge City/Parish, Louisiana"): r"^CITY OF BATON ROUGE", ("LA", "Lafayette City, Louisiana"): r"^LAFAYETTE CITY.PARISH CONS",
         ("MT", "Silver Bow County, Montana"): r"^CITY.*BUTTE.SILVER ?BOW", ("PA", "Borough Of State College, Pennsylvania"): r"STATE COLLEGE BOROUGH|BOROUGH OF STATE COLLEGE",
         ("PA", "York, Pennsylvania"): r"^(THE )?CITY OF YORK\b"}
# Easley, South Carolina: reports of its housing authority and its utility under the same numbers
NOT_THEIRS = {"2026-03-GSAFAC-0000440271", "2024-03-GSAFAC-0000045602", "2025-03-GSAFAC-0000378279", "2026-03-GSAFAC-0000426454", "2023-03-GSAFAC-0000009180", "2024-03-GSAFAC-0000065053"}
YEARS = {"06": [(2023, "2022-06-30", "2023-06-30"), (2024, "2023-06-30", "2024-06-30"), (2025, "2024-06-30", "2025-06-30")],
         "09": [(2025, "2024-09-30", "2025-09-30")], "12": [(2025, "2024-12-31", "2025-12-31")]}


def flat(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()


def core(s, st):
    s = re.sub(r"[^A-Z0-9 ]", " ", flat(s).replace("&", " AND "))
    for a, b in ((r"\bSAINT\b", "ST"), (r"\bFT\b", "FORT"), (r"\bMT\b", "MOUNT"), (r"\bHTS\b", "HEIGHTS"), (r"\bGLEN FALLS", "GLENS FALLS"), (r"\bLA VERGNE\b", "LAVERGNE")):
        s = re.sub(a, b, s)
    n = ABB.get(st, "#").upper()
    w = [x for x in re.sub(r"\b" + n + r"\b", " ", s).split() if x not in DROP and x != st]
    return " ".join(sorted(set(w))) or "~" + n


def kind(s):
    return "county" if re.search(r"\b(COUNTY|PARISH)\b", flat(s)) else "other"


def load(f=None):
    k = pd.read_pickle(D / "recovery_panel.pkl")
    a = k[(k.q == "2026-03-31") & k.tier.astype(str).str.startswith(("Tier 1", "Tier 2"))].set_index("Recipient-ID").copy()
    a["st"] = a.state.map(TO)
    assert a.st.notna().all(), a[a.st.isna()].state.unique()
    e = k.pivot_table(index="Recipient-ID", columns="q", values="exp")
    g = pd.read_csv(f or D / "general.csv", dtype=str, usecols=["report_id", "auditee_name", "auditee_ein", "auditee_uei", "auditee_state", "fy_end_date", "fac_accepted_date", "entity_type", "total_amount_expended"])
    w = pd.read_pickle(D / "slfrf_awards.pkl")
    w["usd"] = pd.to_numeric(w.amount_expended, errors="coerce").fillna(0)
    g["sl"] = g.report_id.map(w.groupby("report_id").usd.sum())
    return a, e, g[g.fy_end_date >= "2021-06-01"].copy()


def match(a, g):
    g = g[g.entity_type.isin(["local", "state", "tribal", "unknown"]) | (g.sl.notna() & ~g.auditee_name.str.contains(r"\bINC\b|FOUNDATION", case=False))].copy()
    g["up"] = g.auditee_name.map(flat)
    g["core"] = [core(x, s) for x, s in zip(g.auditee_name, g.auditee_state)]
    g["kd"], g["bad"] = g.auditee_name.map(kind), g.up.str.contains(BAD)
    a["core"], a["kd"] = [core(x, s) for x, s in zip(a["name"], a.st)], a["name"].map(kind)
    twin = a.groupby(["st", "core"]).kd.nunique()
    by, ein, uei = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for r in g.itertuples():
        if not r.bad:
            by[r.auditee_state, r.core].append(r)
            ein[r.auditee_state, r.auditee_ein].append(r)
        if isinstance(r.auditee_uei, str) and len(r.auditee_uei) == 12:
            uei[r.auditee_uei].append(r)
    out = {}
    for i, r in a.iterrows():
        if (r.st, r["name"]) in ALIAS:
            m = [x for x in g[(g.auditee_state == r.st) & g.up.str.contains(ALIAS[r.st, r["name"]])].itertuples()]
        else:
            c = by.get((r.st, r.core), [])
            m = [x for x in c if x.kd == r.kd]
            if r.kd == "other" and any(re.search(r"\bCITY\b", x.up) for x in m) and not re.search(r"\b(TOWN|VILLAGE|TOWNSHIP|BOROUGH)\b", flat(r["name"])):
                m = [x for x in m if not re.search(r"\b(TOWN|VILLAGE|TOWNSHIP) OF\b", x.up)]      # Ithaca: the city, not the town around it
            if not m and twin.get((r.st, r.core), 1) == 1:      # Augusta-Richmond County; but never the city of Benton for Benton County
                m = [x for x in c if not (r.kd == "county" and re.search(r"\b(CITY|TOWN|VILLAGE)\b", x.up))]
        al = {x.report_id: x for x in m}
        for x in m:
            if isinstance(x.auditee_uei, str):
                al.update({y.report_id: y for y in uei.get(x.auditee_uei, [])})
            if isinstance(x.auditee_ein, str) and x.auditee_ein:
                al.update({y.report_id: y for y in ein.get((r.st, x.auditee_ein), [])})
        out[i] = [x for x in al.values() if x.report_id not in NOT_THEIRS]
    return out, g


def count():
    a, e, g = load()
    m, g = match(a, g)
    T, rows = pd.Timestamp, []
    usual = {}
    for i, r in a.iterrows():
        ys = sorted({x.fy_end_date for x in m[i]})
        ends = collections.Counter(y[5:7] for y in ys)
        guess = not ends
        if guess:
            q = (r.st, r.kd)
            if q not in usual:
                usual[q] = g[(g.auditee_state == r.st) & (g.kd == r.kd) & (g.entity_type == "local") & ~g.bad].fy_end_date.str[5:7].mode()[0]
        fye = usual[r.st, r.kd] if guess else ends.most_common(1)[0][0]
        for y, p, q in YEARS.get(fye, []):
            s = e.at[i, T(q)] - e.at[i, T(p)] if T(q) in e.columns and T(p) in e.columns else float("nan")
            lo, hi = f"{y}-{int(fye) - 2:02d}", f"{y}-{fye}"
            rows.append(dict(id=i, name=r["name"], st=r.st, type=str(r.type), award=float(r.alloc), fye=fye, guess=guess, year=y, spent=float(s),
                             has=any(lo <= z[:7] <= hi for z in ys) or any(z[:7] > hi and z[:4] == str(y) for z in ys), last=ys[-1][:7] if ys else None))
    d = pd.DataFrame(rows)
    d.to_pickle(D / "noaudit_rows.pkl")
    j = d[d.spent >= 1e6]
    miss = j[~j.has]
    # far behind: an audit due by September 30, 2025 is missing, and nothing newer is on file (states left out); PLAN.md, change 5
    M = {i: sorted({x.fy_end_date for x in m[i]}) for i in a.index}
    far, gap, unsure = [], [], []
    for i, r in a.iterrows():
        if re.search(r"^(STATE|COMMONWEALTH|GOVERNMENT) OF|DISTRICT OF COLUMBIA|^VIRGIN ISLANDS|^AMERICAN SAMOA|SAIPAN", flat(r["name"])):
            continue
        last = (M[i] or [None])[-1]
        f = d[d.id == i].fye
        fye = f.iloc[0] if len(f) else (last[5:7] if last else None)
        if fye is None:
            continue
        end = lambda y: pd.Period(f"{y}-{fye}", "M").end_time.normalize()
        # audits typed with an odd month still count for the fiscal year they end in
        fy = [int(z[:4]) + (z[5:7] > fye) for z in M[i]]
        L = max([x for x in fy] + [2021])
        gaps = [int(x) for x in miss[(miss.id == i) & (miss.year <= 2024)].year]
        if L >= 2024:
            if gaps:
                gap.append(dict(name=r["name"], st=r.st, years=gaps, last=last[:7]))
            continue
        start, stop = max(end(L), T("2022-06-30")), end(2024)
        q = [x for x in e.columns if start <= x <= stop and pd.notna(e.at[i, x])]
        touched = [y for y in range(L + 1, 2025) if end(y) > start]
        if len(q) < 2:
            unsure.append(r["name"]); continue
        s = float(e.at[i, q[-1]] - e.at[i, q[0]])
        if s >= 1e6 * len(touched):
            now = [x for x in e.columns if pd.notna(e.at[i, x])][-1]
            far.append(dict(id=i, name=r["name"], st=r.st, award=float(r.alloc), spent=float(r.exp), fye=fye, last=last[:7] if last else None, years=touched,
                            spent_to_2024=s, spent_since=float(e.at[i, now] - e.at[i, q[0]])))
    res = dict(recipients=len(a), judged=int(j.id.nunique()), years=len(j), missing_recipients=int(miss.id.nunique()), missing_years=len(miss), missing_usd=round(miss.spent.sum()),
               by_year=[dict(fye=k[0], year=int(k[1]), needed=int(v["size"]), missing=int(v["size"] - v["sum"])) for k, v in j.groupby(["fye", "year"]).has.agg(["size", "sum"]).iterrows()],
               no_report_since_2021=[dict(name=x["name"], st=x["st"], award=x["award"]) for i, x in a.iterrows() if not m[i] for x in [dict(name=x["name"], st=x.st, award=float(x.alloc))]],
               far_behind=sorted(far, key=lambda x: -x["award"]), gap_year=gap, unsure=unsure,
               states=[dict(st=s, recipients=int(q.id.nunique()), missing=int(q[~q.has].id.nunique()), usd=round(q[~q.has].spent.sum())) for s, q in j.groupby("st")])
    OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf8")
    return res, miss


def newer(by, f=None):
    """Which of the listed bodies have an audit accepted by that day that is newer than the one on file on December 28, 2026?"""
    from .fedaudit import fresh
    r = json.loads(LIST.read_text(encoding="utf8"))
    a, e, g = load(f or fresh())
    if g.fac_accepted_date.max() < by:
        return None
    m, _ = match(a, g[g.fac_accepted_date <= by])
    return {x["id"]: any(z.fy_end_date[:7] > (x["last"] or "2021-06") and z.fy_end_date[5:7] == x["fye"] for z in m[x["id"]]) for x in r}


def resolve(pr):
    r = pr["resolve"]
    n = newer(r["by"])
    if n is None:
        return None
    if r["who"] == "all":
        v = sum(n.values())
        return dict(actual=v, hit=bool(pr["lo"] <= v <= pr["hi"]), note="Federal Audit Clearinghouse")
    return dict(actual="newer audit in" if n[r["who"]] else "nothing newer", hit=bool(n[r["who"]] == r["want_yes"]), note="Federal Audit Clearinghouse")


def calls():
    n = {x["name"]: x for x in json.loads(OUT.read_text(encoding="utf8"))["far_behind"]}
    N, O = len(n), []
    B = "Nine starting days from June 2024 to June 2026: of 22 to 63 governments this far behind, 17 to 38% handed in something newer within three months and 40 to 61% within six"

    def add(k, st, c, who, by, due, lo=None, p=None, hi=None, yes=True, basis=B):
        O.append(dict(id=f"noaudit-{k}", category="government", horizon="year", due=due, statement=st, confidence=c, point=p, lo=lo, hi=hi, unit="governments" if lo is not None else "", basis=basis,
                      watch="the Clearinghouse changes its files", resolve=dict(method="noaudit", who=who, by=by) | ({} if lo is not None else dict(want_yes=yes))))
    q, h = ("2027-03-31", "2027-04-03"), ("2027-06-30", "2027-07-03")
    add("all-mar", f"Of the {N} governments on our list, 8 to 17 hand in a newer federal audit by March 31, 2027.", .8, "all", *q, 8, 12, 17)
    add("all-jun", f"Of the {N}, 15 to 27 do so by June 30, 2027.", .8, "all", *h, 15, 21, 27)
    J = B + ". For one place, its own pace so far"
    for k, name, yes, c, t in (("plymouth", "County Of Plymouth, Massachusetts", False, .57, "Plymouth County, Massachusetts has no federal audit newer than fiscal 2022 on file on June 30, 2027."),
                               ("brockton", "Brockton, Massachusetts", False, .66, "Brockton, Massachusetts has none newer than fiscal 2021 on file on June 30, 2027."),
                               ("york", "York, Pennsylvania", False, .64, "York, Pennsylvania has no federal audit newer than 2020 on file on June 30, 2027."),
                               ("cleveland", "Cleveland County, Oklahoma", True, .58, "Cleveland County, Oklahoma hands in its fiscal 2023 federal audit or a newer one by June 30, 2027."),
                               ("eastcleveland", "East Cleveland, Ohio", False, .7, "East Cleveland, Ohio has no federal audit newer than 2020 on file on June 30, 2027.")):
        if name in n:
            add(k, t, c, n[name]["id"], *h, yes=yes, basis=J)
    return O


def seal():
    from datetime import datetime
    from . import predictions as P
    O, bid = calls(), "NOAUD20261228"
    assert not LIST.exists()
    LIST.write_text(json.dumps(json.loads(OUT.read_text(encoding="utf8"))["far_behind"], indent=1), encoding="utf8")
    for p in O:
        print(p["id"], "|", p["statement"], "|", p["confidence"])
    assert not any(r["kind"] == "batch" and r["payload"].get("batch") == bid for r in P._recs())
    P._append("batch", dict(made=datetime.now().isoformat(timespec="seconds"), batch=bid, predictions=O))
    print(P.verify())


def chart(out="public_repo/findings/img/recovery-no-audit.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = json.loads(OUT.read_text(encoding="utf8"))["far_behind"]
    t = sorted([x for x in r if len(x["years"]) > 1], key=lambda x: x["spent_since"])[-14:]
    nice = lambda x: re.sub(r"^(County|City) Of (.*?), ", lambda m: f"{m[2]}{' County' if m[1] == 'County' else ''}, ", x["name"]).replace("East St Louis", "East St. Louis").replace(" Town,", ",").replace("La Vergne City", "La Vergne")
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12})
    fig, a = plt.subplots(figsize=(11, 7))
    a.barh(range(len(t)), [x["spent_since"] / 1e6 for x in t], color="#3E6A93", height=.66)
    for i, x in enumerate(t):
        l = f"newest audit: {'fiscal ' if x['fye'] in ('06', '09') else ''}{x['last'][:4]}" if x["last"] else "newest audit: 2020" if x["st"] in ("PA", "OH", "AR") else "none on file, 2016 to now"
        a.text(x["spent_since"] / 1e6 + 1, i, f"${x['spent_since'] / 1e6:.0f} million   ", va="center", color="#222", fontweight="bold")
        a.text(x["spent_since"] / 1e6 + 18, i, l, va="center", color="#D9541E")
    a.set_yticks(range(len(t)), [nice(x) for x in t]); a.set_xticks([]); a.set_xlim(0, 146); a.tick_params(length=0)
    for s in a.spines.values():
        s.set_visible(False)
    a.set_title("Recovery money spent since the newest federal audit on file", loc="left", fontweight="bold", fontsize=15, x=-.3)
    fig.text(.012, .012, "Governments with two or more missing years. Spending through March 31, 2026. Sources: U.S. Treasury, Federal Audit Clearinghouse, December 28, 2026.", color="#777", fontsize=9.5)
    fig.subplots_adjust(left=.24, right=.99, top=.93, bottom=.06); fig.savefig(out, dpi=138)


def show():
    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 300)
    res, miss = count()
    print({k: v for k, v in res.items() if not isinstance(v, list)}); print(res["by_year"])
    print(pd.DataFrame(res["no_report_since_2021"])); print(pd.DataFrame(res["far_behind"]).drop(columns="id").to_string()); print("gap", [(x["name"], x["years"], x["last"]) for x in res["gap_year"]])
    s = pd.DataFrame(res["states"]); s["share"] = (s.missing / s.recipients).round(2); print(len(res["far_behind"]), sum(x["award"] for x in res["far_behind"]) / 1e6, sum(x["spent_since"] for x in res["far_behind"]) / 1e6, "unsure", res["unsure"])


if __name__ == "__main__":
    dict(count=show, chart=chart, calls=lambda: [print(p["id"], "|", p["statement"], p["confidence"]) for p in calls()], seal=seal)[sys.argv[1]]()
