"""F418: pandemic recovery money (SLFRF) that has to be spent by December 31, 2026: what was left, who needs to speed up, and a forecast sealed before the deadline.
Plan: research/recovery/PLAN.md. python -m augur.recovery build | count | test | calls | seal"""
import glob, json, os, re, sys
import pandas as pd

W = "AUGUR_DATA/fac/treasury/"; PANEL = "AUGUR_DATA/fac/recovery_panel.pkl"; OUT = "research/recovery/"; T = pd.Timestamp
PAGE = "https://home.treasury.gov/policy-issues/coronavirus/assistance-for-state-local-and-tribal-governments/state-and-local-fiscal-recovery-funds/public-data"
MARCH = T(2026, 3, 31); CT, ST = "RCP-036428", "RCP-036896"; STATES = "State/DC"


def read(p):
    """One quarter: a row per recipient with its award and the cumulative spending and commitments of all its projects."""
    import openpyxl
    w = openpyxl.load_workbook(p, read_only=True); Z = {}
    for s in w.worksheets:
        t = s.title.lower(); k = "p" if t.startswith("projects") else "r" if t.startswith("recipients") else None
        if not k: continue
        hd, rows = None, []
        for r in s.iter_rows(values_only=True):
            if hd is None:
                if r and any(str(v).strip().lower() == "recipient name" for v in r if v): hd = [str(v).strip() for v in r]
                continue
            if r[0] is None and r[1] is None:
                if len(rows) > 1000: break
                continue
            rows.append(r)
        Z[k] = pd.DataFrame(rows, columns=hd).loc[:, lambda x: ~x.columns.duplicated()]
    n = lambda s: pd.to_numeric(s, errors="coerce").fillna(0); a = Z["r"].drop_duplicates("Recipient-ID").set_index("Recipient-ID"); q = Z["p"]; q["exp"] = n(q["Total Cumulative Expenditures"]); q["obl"] = n(q["Total Cumulative Obligations"])
    d = a[["Recipient Name", "State/Territory", "Recipient Type", "Reporting Tier"]].copy(); d.columns = ["name", "state", "type", "tier"]; d["alloc"] = n(a.Allocation); return d.join(q.groupby("Recipient-ID")[["exp", "obl"]].sum()).fillna({"exp": 0, "obl": 0})


def when(p): return pd.to_datetime(re.search(r"through-([A-Za-z]+-\d+-\d{4})", p).group(1))


def build():
    D = []
    for p in sorted(glob.glob(W + "*.xlsx"), key=when): d = read(p); d["q"] = when(p); D.append(d.reset_index()); print(when(p).date(), len(d), round(d.exp.sum() / 1e9, 2), flush=True)
    pd.concat(D).to_pickle(PANEL)


def left():
    """Rows: recipients. Columns: quarters. Award (as of March 31, 2026) minus spending, never below 0."""
    k = pd.read_pickle(PANEL); A = k[k.q == MARCH].set_index("Recipient-ID"); E = k[k.q >= T(2024, 12, 31)].pivot_table(index="Recipient-ID", columns="q", values="exp").reindex(A.index); A["quarterly"] = A.tier.astype(str).str.startswith(("Tier 1", "Tier 2")); return A, E.rsub(A.alloc, axis=0).clip(lower=0)


def pace(L, j, h, n=4):
    """What is left h quarters after quarter j if everybody goes on as in the last n quarters."""
    q = list(L.columns); return (L[q[j]] - h * (L[q[j - n]] - L[q[j]]).clip(lower=0) / n).clip(lower=0)


def count():
    A, L = left(); q = list(L.columns); i = A.index[A.quarterly]; X = L.loc[i]; m = len(q) - 1; f = pace(X, m, 3); st = A.type[i].eq(STATES); r = dict(awards=A.alloc.sum(), spent=A.exp.sum(), left=L[MARCH].sum(), left_states=L.loc[A.type.eq(STATES), MARCH].sum(), left_local=L.loc[A.type.eq("Local Government"), MARCH].sum(), left_by_quarter={str(c.date()): float(v) for c, v in L.sum().items()})
    r["pace"] = {n: float(pace(X, m, 3, n).sum()) for n in (1, 2, 3, 4)}; r["pace_states"] = float(f[st].sum()); r["states_behind"] = int((f[st] > 1e6).sum()); r["states_done"] = int((L.loc[A.type.eq(STATES), MARCH] < 1e6).sum())
    r["test"] = [dict(start=str(q[j].date()), ahead=h, n=n, said=float(pace(X, j, h, n).sum()), was=float(X[q[j + h]].sum())) for n in (1, 2) for j in range(n, m) for h in (1, 2, 3) if j + h <= m]
    t = pd.DataFrame(dict(name=A["name"][i], type=A.type[i], state=A.state[i], alloc=A.alloc[i], left=X[MARCH], a_quarter=(X[q[m - 4]] - X[MARCH]).clip(lower=0) / 4, at_pace=f)); t["faster"] = t.left / 3 / t.a_quarter; t = t.sort_values("at_pace", ascending=False)
    r["top"] = t.head(15).round(2).to_dict("records"); r["ct"] = t[t.state == "Connecticut"].sort_values("left", ascending=False).head(12).round(2).to_dict("records"); json.dump(r, open(OUT + "audit.json", "w"), indent=1, default=float); L[[MARCH]].join(A[["name", "state", "type", "alloc"]]).rename(columns={MARCH: "left_2026_03_31"}).to_csv(OUT + "march2026.csv"); print(json.dumps(r, indent=0, default=float)[:9000])


def latest(day):
    """The Treasury's file for a quarter: from disk, or from the public page once it is there."""
    import requests
    s = pd.Timestamp(day).strftime("%B-%d-%Y"); f = [p for p in glob.glob(W + "*.xlsx") if s in p]
    if f: return f[0]
    H = {"User-Agent": "ResearchClient/1.0"}; h = requests.get(PAGE, headers=H, timeout=90).text; u = [x for x in re.findall(r"/system/files/136/[^\s\"'>]*\.xlsx", h) if s in x]
    if not u: return None
    b = requests.get("https://home.treasury.gov" + u[0], headers=H, timeout=600); b.raise_for_status(); p = W + u[0].split("/")[-1]; open(p, "wb").write(b.content); return p


def resolve(pr):
    r = pr["resolve"]; p = latest(r["quarter"])
    if not p: return None
    a = pd.read_csv(OUT + "march2026.csv", index_col=0); l = (a.alloc - read(p).exp.reindex(a.index).fillna(0)).clip(lower=0)
    v = float(l.sum() if r["who"] == "all" else (l[a.type == STATES] >= 1e8).sum() if r["who"] == "states100" else l[r["who"]])
    return dict(actual=round(v), hit=bool(pr["lo"] <= v <= pr["hi"] if pr.get("lo") is not None else (v < r["below"]) == r["want_yes"]), note="U.S. Treasury, recovery fund reports")


def calls():
    O = []; P = "Each recipient's own pace. Tried on 2025 it said $31.2 and $25.3 billion where $32.3 and $25.4 billion were left a quarter later. Lowered a little, because New Jersey spent about 1.5 times its old pace from April to September 2026 (NJ Spotlight News, December 16, 2026)"; J = "Pace alone would leave $7 to 8 billion, but the rules let a government swap late projects for costs it committed to by 2024, and before the 2024 deadline nearly all of them did. A judgement, not a tested method"
    def add(k, st, c, who, quarter, due, basis, lo=None, p=None, hi=None, below=None, yes=True):
        r = dict(method="recovery", who=who, quarter=quarter); r.update(dict(below=below, want_yes=yes) if below else {}); O.append(dict(id=f"recovery-{k}", category="government", horizon="year", due=due, statement=st, confidence=c, point=p, lo=lo, hi=hi, unit="dollars" if lo is not None else "", basis=basis, watch="the Treasury moves the deadline or changes how it reports", resolve=r))
    a, b, c = ("2026-06-30", "2027-03-31"), ("2026-09-30", "2027-06-30"), ("2026-12-31", "2027-10-31")
    add("all-june", "Between $18.3 and $21.0 billion of the pandemic recovery money of states and towns was still unspent on June 30, 2026 (March 31: $26.4 billion).", .8, "all", *a, P, 18.3e9, 19.8e9, 21e9)
    add("all-sept", "Between $10.8 and $15.6 billion of it was still unspent on September 30, 2026.", .8, "all", *b, P, 10.8e9, 13.3e9, 15.6e9)
    add("all-end", "Between $0.3 and $4 billion of it is still unspent in the final reports, after the deadline of December 31, 2026.", .8, "all", *c, J, .3e9, 1.1e9, 4e9)
    add("states100-end", "At least one state still shows $100 million or more unspent in the final reports.", .62, "states100", *c, J, below=1, yes=False)
    add("ct-end", "The State of Connecticut shows less than $28 million (1%) unspent in the final reports (March 31: $181 million).", .78, CT, *c, J, below=28e6)
    add("nj-end", "New Jersey shows less than $62 million (1%) unspent in the final reports (March 31: $2.2 billion).", .75, "RCP-036087", *c, J + ". The state said in December 2026 that it expects to return nothing", below=62e6)
    add("stamford-june", "Stamford had between $6.3 and $9.9 million of its $49 million unspent on June 30, 2026 (March 31: $10.3 million).", .8, ST, *a, P, 6.3e6, 8.5e6, 9.9e6)
    add("stamford-end", "Stamford shows less than $1 million unspent in the final reports.", .75, ST, *c, J, below=1e6)
    add("newhaven-end", "New Haven shows less than $1 million unspent in the final reports (March 31: $22.9 million).", .72, "RCP-039435", *c, J, below=1e6)
    add("milford-end", "Milford shows less than $1 million unspent in the final reports (March 31: $6.9 million).", .65, "RCP-039125", *c, J, below=1e6)
    return O


def test():
    k = lambda who, q, **x: resolve(dict(lo=None, resolve=dict(who=who, quarter=q, **x))); a = k(ST, "2025-12-31", below=12e6, want_yes=True); b = k("states100", "2025-12-31", below=1, want_yes=False); c = resolve(dict(lo=33e9, hi=36e9, resolve=dict(who="all", quarter="2025-12-31"))); d = k("all", "2026-06-30", below=1, want_yes=True); print(a, b, c, d, sep="\n"); assert a["hit"] and a["actual"] == round(49056682.71 - 37713198.90) and b["hit"] and c["hit"] and d is None


def chart(out="public_repo/findings/img/recovery-money.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = json.load(open(OUT + "audit.json")); O_, B, G = "#D9541E", "#3E6A93", "#9DB4CC"; q = r["left_by_quarter"]; v = [x / 1e9 for x in q.values()]; F = {c["id"]: c for c in calls()}
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 12}); fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.8), gridspec_kw=dict(width_ratios=[1.15, 1], wspace=.34)); n = len(v); a.bar(range(n), v, color=B, width=.68)
    for i, x in enumerate(v): a.text(i, x + 1, f"${x:.0f}", ha="center", color="#333")
    for i, k in enumerate(("all-june", "all-sept", "all-end")):
        c = F["recovery-" + k]; a.bar(n + i, c["point"] / 1e9, width=.68, color="white", edgecolor=O_, lw=2, hatch="//"); a.plot([n + i] * 2, [c["lo"] / 1e9, c["hi"] / 1e9], color=O_, lw=2.5); a.text(n + i, c["hi"] / 1e9 + 1, f"${c['point'] / 1e9:.0f}", ha="center", color=O_, fontweight="bold")
    a.set_xticks(range(n + 3), ["Dec\n2024", "Mar\n2025", "Jun", "Sep", "Dec", "Mar\n2026", "Jun", "Sep", "Dec 31\ndeadline"]); a.set_yticks([]); a.set_ylim(0, 84); a.text(n + 1, 31, "our forecast,\nsealed Dec 28", ha="center", color=O_, fontweight="bold"); a.set_title("Recovery money not spent yet, billions", loc="left", fontweight="bold", fontsize=14)
    t = [x for x in r["top"] if x["type"] == STATES][:8][::-1] + [x for x in r["ct"] if x["name"].startswith("Stamford")]; N = [re.sub(r"(State|Commonwealth) [Oo]f ", "", x["name"]).replace(", Connecticut", " (city)") for x in t]; w = [x["faster"] for x in t]; b.barh(range(len(t)), w, color=[O_ if "city" in m else G for m in N], height=.66); b.axvline(1, color="#777", lw=1.2); b.text(1, -.75, "same pace", ha="center", va="top", color="#777", fontsize=10)
    for i, x in enumerate(t): m = x["left"] / 1e6; b.text(w[i] + .04, i, f"{w[i]:.1f}x   " + (f"${m / 1e3:.1f} billion left" if m >= 1000 else f"${m:.0f} million left"), va="center", color="#333")
    b.set_yticks(range(len(t)), N); b.set_xticks([]); b.set_xlim(0, 3.7); b.set_title("How much faster they had to spend after\nMarch 31, 2026 to finish in time", loc="left", fontweight="bold", fontsize=14)
    for x in (a, b):
        x.tick_params(length=0)
        for s in ("top", "right", "left", "bottom"): x.spines[s].set_visible(False)
    fig.text(.012, .012, "Source: U.S. Treasury, reports through March 31, 2026, the newest ones public on December 28, 2026. Faster than the average of the last four quarters.", color="#777", fontsize=9.5); fig.subplots_adjust(left=.03, right=.985, top=.86, bottom=.15); fig.savefig(out, dpi=138)


def seal():
    from datetime import datetime
    from . import predictions as P
    O = calls(); [print(p["id"], "|", p["statement"], "|", p["confidence"]) for p in O]; bid = "REC20261228"
    assert not any(r["kind"] == "batch" and r["payload"].get("batch") == bid for r in P._recs()); P._append("batch", dict(made=datetime.now().isoformat(timespec="seconds"), batch=bid, predictions=O)); print(P.verify())


if __name__ == "__main__": dict(build=build, chart=chart, count=count, test=test, seal=seal, calls=lambda: [print(p["id"], p["statement"], p["confidence"]) for p in calls()])[sys.argv[1]]()
