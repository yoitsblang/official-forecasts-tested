"""F621: New York parking garages rated unsafe, and what came after. python -m augur.garages"""
import json
import numpy as np, pandas as pd
DAY = pd.Timestamp("2026-12-30"); SRC = "AUGUR_DATA/parkstruct.csv"


def load(accepted=True):
    d = pd.read_csv(SRC, dtype=str); d["made"] = pd.to_datetime(d.complience_report_created, errors="coerce"); d["due"] = pd.to_datetime(d.unsafe_srem_completion_date, errors="coerce").dt.normalize(); d["insp"] = pd.to_datetime(d.current_cycle_last_inspection, errors="coerce"); d["id"] = d.parking_structure_id
    d = d[d.status.eq("Active")]; d = d[d.report_status.eq("Accepted")] if accepted else d[~d.report_status.isin(["Rejected", "Pre-filing"])]; return d[d.filing_status.isin(["Safe", "SREM", "Unsafe"])].sort_values(["id", "made"])


def km(t, e, at):
    o = np.argsort(t); t, e = np.asarray(t)[o], np.asarray(e)[o]; S = 1.0; out = {}
    for u in np.unique(t[e]): S *= 1 - ((t == u) & e).sum() / (t >= u).sum(); out[u] = S
    return {a: round(100 * (1 - min([s for u, s in out.items() if u <= a], default=1)), 1) for a in at}


def count(d):
    R = {}; L = d.drop_duplicates("id", keep="last"); R["garages"] = len(L); R["latest"] = L.filing_status.value_counts().to_dict()
    for s in ("Unsafe", "SREM"):
        x = L[L.filing_status == s]; late = (DAY - x.due).dt.days; R[s] = dict(now=len(x), no_date=int(x.due.isna().sum()), passed=int((late > 0).sum()), over90=int((late > 90).sum()), over180=int((late > 180).sum()), over365=int((late > 365).sum()), median_late=float(late[late > 0].median()), by_boro=x[late > 0].borough.value_counts().to_dict(), by_cycle=x[late > 0].pips_sub_cycle.value_counts().to_dict())
    u = d[d.filing_status == "Unsafe"].drop_duplicates("id", keep="first").set_index("id").made; ok = d[d.filing_status != "Unsafe"].copy(); ok = ok[ok.made > ok.id.map(u)].drop_duplicates("id", keep="first").set_index("id").made; end = ok.reindex(u.index); t = (end.fillna(DAY) - u).dt.days.clip(lower=0).values; e = end.notna().values
    R["ever_unsafe"] = dict(n=len(u), better=int(e.sum()), share_after=km(t, e, [90, 180, 365, 545, 730]))
    R["date_moves"] = int((d.filing_type == "Subsequent to Change Repair Timeframe").sum()); return R


if __name__ == "__main__":
    for a in (True, False): r = count(load(a)); print("accepted" if a else "all not rejected", json.dumps(r, indent=1)); 
    json.dump(dict(accepted=count(load()), wide=count(load(False))), open("research/garages/count.json", "w"), indent=1)


def later(d, day, ahead):
    """Overdue unsafe garages as they stood on a day, and how many had a better accepted report later."""
    p = d[d.made < day]; L = p.drop_duplicates("id", keep="last"); x = L[(L.filing_status == "Unsafe")]; o = x[x.due < day]; out = dict(unsafe=len(x), overdue=len(o))
    for a in ahead: f = d[(d.made >= day) & (d.made < a) & (d.filing_status != "Unsafe")]; g = d[(d.made >= day) & (d.made < a)]; out[str(a.date())] = dict(better=int(o.id.isin(f.id).sum()), any_report=int(o.id.isin(g.id).sum()), better_all_unsafe=int(x.id.isin(f.id).sum()))
    return out


def recheck(d, a, day=DAY, margin=90, years=2, until=None):
    f = d[(d.filing_status == "SREM") & (d.filing_type == "Initial")].drop_duplicates("id"); f = f[f.made < day - pd.DateOffset(years=years, days=margin)][["id", "bin", "made", "due", "borough", "pips_sub_cycle"]].rename(columns={"made": "m0"}); until = until or day
    m = a.merge(f[["id", "m0"]], on="id"); m = m[(m.made > m.m0)]; ok = set(m[(m.report_status == "Accepted") & (m.made < day + pd.Timedelta(days=1))].id); f["done"] = f.id.isin(ok); f["any"] = f.id.isin(set(m[m.made < day + pd.Timedelta(days=1)].id)); f["done_until"] = f.id.isin(set(m[(m.report_status == "Accepted") & (m.made < until + pd.Timedelta(days=1))].id)); return f


def final():
    T = pd.Timestamp; d = load(); a = pd.read_csv(SRC, dtype=str); a["id"] = a.parking_structure_id; a["made"] = pd.to_datetime(a.complience_report_created, errors="coerce"); R = {}
    for k, (mg, yr) in dict(main=(90, 2), margin0=(0, 2), margin180=(180, 2), three_years=(0, 3), three_years_90=(90, 3)).items(): f = recheck(d, a, margin=mg, years=yr); R[k] = dict(due=len(f), rechecked=int(f.done.sum()), none=int((~f.done).sum()), nothing_filed=int((~f["any"]).sum()), share_none=round(100 * (~f.done).mean(), 1))
    f = recheck(d, a); R["by_boro"] = {b: (len(x), int((~x.done).sum())) for b, x in f.groupby("borough")}; o = f[~f.done]; R["repair_date_passed_too"] = int((o.due < DAY).sum())
    R["back"] = {}
    for q, u in (("2025-12-30", "2026-06-30"), ("2026-06-30", "2026-12-30"), ("2025-12-30", "2026-12-30")): g = recheck(d, a, T(q), until=T(u)); w = g[~g.done]; R["back"][q + " to " + u] = dict(due=len(g), none=len(w), got_one=int(w.done_until.sum()))
    f2 = d[(d.filing_status == "SREM") & (d.filing_type == "Initial")].drop_duplicates("id"); R["due_during_2027"] = int(((f2.made >= DAY - pd.DateOffset(years=2)) & (f2.made < T("2026-01-01"))).sum())
    L = d.drop_duplicates("id", keep="last"); x = L[(L.filing_status == "Unsafe")]; late = x[x.due < DAY]; m = a.merge(late[["id", "made"]].rename(columns={"made": "m0"}), on="id"); m = m[(m.made > m.m0)]; R["unsafe"] = dict(now=len(x), overdue=len(late), on_its_way=int(m[~m.report_status.isin(["Accepted", "Rejected"])].id.nunique()), only_rejected=int(len(set(m[m.report_status == "Rejected"].id) - set(m[m.report_status != "Rejected"].id))), nothing=int(len(late) - m.id.nunique()), past={q: later(d, T(q), [])["overdue"] for q in ("2024-12-30", "2025-06-30", "2025-12-30", "2026-06-30")})
    o.assign(kind="no recheck")[["id", "kind", "m0"]].to_csv("research/garages/sealed_F621_ids.csv", index=False); return R


if __name__ == "__main__":
    r = final(); print(json.dumps(r, indent=1)); json.dump(r, open("research/garages/final.json", "w"), indent=1)
