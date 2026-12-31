"""F649 to F655, findings 187 to 189. Workplaces' injury summaries, their case lists and the severe injury reports phoned in to OSHA, put side by side. Counts only, no workplace named.
python -m augur.injuryfiles lists | reports | hours     (files from osha.gov in AUGUR_DATA/osha/, saved as tables: ita<year> the summaries, est2024 and est2025 cases per workplace, amp2024 the cases with the word amputation, sir the reports)"""
import html, json, re, sys, zipfile
import numpy as np, pandas as pd
O = "AUGUR_DATA/osha/"; T = ["total_deaths", "total_dafw_cases", "total_djtr_cases", "total_other_cases"]
FED = {"ALABAMA": "AL", "ARKANSAS": "AR", "COLORADO": "CO", "CONNECTICUT": "CT", "DELAWARE": "DE", "FLORIDA": "FL", "GEORGIA": "GA", "IDAHO": "ID", "ILLINOIS": "IL", "KANSAS": "KS", "LOUISIANA": "LA", "MAINE": "ME", "MASSACHUSETTS": "MA", "MISSISSIPPI": "MS", "MISSOURI": "MO", "MONTANA": "MT", "NEBRASKA": "NE", "NEW HAMPSHIRE": "NH", "NEW JERSEY": "NJ", "NEW YORK": "NY", "NORTH DAKOTA": "ND", "OHIO": "OH", "OKLAHOMA": "OK", "PENNSYLVANIA": "PA", "RHODE ISLAND": "RI", "SOUTH DAKOTA": "SD", "TEXAS": "TX", "WEST VIRGINIA": "WV", "WISCONSIN": "WI", "DISTRICT OF COLUMBIA": "DC"}  # states where federal OSHA covers private employers
LEGAL = r"\b(INC|LLC|CORP|CORPORATION|CO|COMPANY|LP|LTD|LLP|THE|OF|USA|US|INCORPORATED|LIMITED|DBA|PLC|NA)\b"
COMMON = {"PLANT", "MANUFACTURING", "SERVICES", "SERVICE", "GROUP", "INTERNATIONAL", "AMERICA", "AMERICAN", "CENTER", "FOODS", "PRODUCTS", "INDUSTRIES", "STORE", "WAREHOUSE", "DISTRIBUTION", "NORTH", "SOUTH", "EAST", "WEST"}
AMP_NOT = r"nearly amp|near amp|almost amp|possible amp|not amp|no amp|sutur\w* patient|amputee|amputation site|risk of amp|non.?amput|without amp|previous amp|prosthe|laceration/amp|lacerat\w*,? ?/ ?amp|crushed or amp|or amputat|potential amp|possibly amp|avoid amp|prior amp|cuts?[ ,/]+amput"
clean = lambda s: s.fillna("").str.upper().str.replace(r"[^A-Z0-9 ]", " ", regex=True).str.replace(LEGAL, " ", regex=True).str.split().str.join(" ")
number = lambda s: s.fillna("").str.extract(r"(\d+)")[0].fillna("")

def table(y):
    a = pd.read_parquet(O + f"ita{y}.parquet"); a["cases"] = a[T].sum(axis=1); return a

def listed():
    """4-digit industries that must hand in every case from 100 workers on (29 CFR 1904, subpart E, appendix B)"""
    t = html.unescape(re.sub("<[^>]*>", " ", open(O + "appb_osha.txt", encoding="utf8").read())); t = t[max(0, t.find("Appendix B")):]
    return sorted({x for x in re.findall(r"(?m)(?<![\d.])(\d{4})(?![\d.])\s+[A-Z]", t) if x[:2] in "11 21 22 23 31 32 33 42 44 45 48 49 51 52 53 54 56 62 71 72 81".split()})

def lists():
    L, D, out = listed(), {}, {}; f = lambda z: dict(workplaces=len(z), no_list=int((z.sent == 0).sum()), share=round(float((z.sent == 0).mean()), 4), cases_missing=int(z.cases[z.sent == 0].sum()), cases=int(z.cases.sum()))
    for y in (2024, 2025):
        a = table(y); a["sent"] = a.establishment_id.map(pd.read_parquet(O + f"est{y}.parquet").reset_index().set_index("establishment_id").cases).fillna(0); a["zip"] = a.zip_code.astype(str).str[:5]
        a = a[(a.annual_average_employees >= 100) & (a.cases > 0) & a.naics_code.str[:4].isin(L)]; b = a.sort_values("sent", ascending=False).drop_duplicates(["zip", "annual_average_employees", "total_hours_worked"] + T); D[y] = b  # the same summary sent twice counts once, with its list if either has one
        out[y] = dict(as_filed=f(a), all=f(b), federal=f(b[b.state.isin(FED.values())]), connecticut=f(b[b.state == "CT"]), workers={f"{l}-{h}": f(b[b.annual_average_employees.between(l, h)])["share"] for l, h in ((100, 249), (250, 499), (500, 10**6))}, states={k: f(x)["share"] for k, x in b.groupby("state") if len(x) >= 300})
    n = D[2024].establishment_id.map(D[2025].set_index("establishment_id").sent); z = D[2024].sent == 0; out["next_year"] = dict(none_again=round(float((n[z].dropna() == 0).mean()), 3), none_after_a_list=round(float((n[~z].dropna() == 0).mean()), 3), industries=len(L)); return out

def reports():
    s = pd.read_parquet(O + "sir.parquet"); s["d"] = pd.to_datetime(s.EventDate, errors="coerce"); s["st"] = s.State.str.upper().map(FED); s = s[s.st.notna() & (s.d >= "2023-10-01") & (s.d < "2025-04-01")].copy()
    s["zip"] = s.Zip.str[:5]; s["h"] = number(s.Address1); s["words"] = clean(s.Employer).str.split().map(lambda x: {w for w in x if len(w) > 3})
    k = pd.read_parquet(O + "amp2024.parquet"); k = k[k.state.isin(FED.values())]; n = k.NEW_NAR_INJURY_ILLNESS.fillna(""); full = n + " | " + k.NEW_NAR_WHAT_HAPPENED.fillna("") + " | " + k.NEW_INCIDENT_DESCRIPTION.fillna("")
    k = k[n.str.contains("amput", case=False) & ~full.str.contains(AMP_NOT, case=False)].copy(); k["d"] = pd.to_datetime(k.date_of_incident, errors="coerce", format="mixed"); k = k[k.d.notna() & (k.type_of_incident.fillna("1") == "1")].drop_duplicates(["establishment_id", "date_of_incident", "NEW_NAR_INJURY_ILLNESS"])
    k["zip"] = k.zip_code.str[:5].str.zfill(5); k["h"] = number(k.street_address); k["words"] = (clean(k.company_name) + " " + clean(k.establishment_name)).str.split().map(lambda x: {w for w in x if len(w) > 3} - COMMON)
    def found(shift):
        r = []
        for x in k.itertuples():
            g = s[(s.st == x.state) & ((s.d - (x.d + pd.Timedelta(days=shift))).abs() <= pd.Timedelta(days=7))]; r.append(bool((((g.zip == x.zip) & (g.h == x.h)) | g.words.map(lambda t: bool(t & x.words))).any()))
        return np.array(r)
    r = found(0); c = float((found(60).mean() + found(-60).mean()) / 2); m = lambda v: 1 - (v.mean() - c) / (1 - c); g = np.random.default_rng(1); b = [m(g.choice(r, len(r))) for _ in range(2000)]
    return dict(amputations=len(k), found=int(r.sum()), found_share=round(float(r.mean()), 4), chance=round(c, 4), missing_estimate=round(float(m(r)), 3), range95=[round(float(q), 3) for q in np.percentile(b, [2.5, 97.5])])

def hours():
    out = {}; before = None
    for y in range(2021, 2026):
        a = table(y); a = a[a.annual_average_employees.between(20, 19999) & (a.total_hours_worked > 0)].drop_duplicates("establishment_id"); a["c"] = a.total_dafw_cases + a.total_djtr_cases; a["he"] = a.total_hours_worked / a.annual_average_employees; a["rate"] = a.c * 2e5 / a.total_hours_worked; a["rate2000"] = a.c * 2e5 / (a.annual_average_employees * 2000); a["i"] = a.naics_code.str[:4]
        g = a[a.he.between(1000, 2600)].groupby("i")[["c", "total_hours_worked"]].sum(); line = np.maximum(5, 2 * a.i.map(g.c * 2e5 / g.total_hours_worked).fillna(2)); hi = a.rate >= line; bad = hi & (a.he < 500) & (a.rate2000 < line); top = a.rate.rank(ascending=False) <= 200
        out[y] = dict(workplaces=len(a), high=int(hi.sum()), only_by_hours=int(bad.sum()), share=round(float(bad.sum() / hi.sum()), 4), top_200=int((bad & top).sum()), middle_hours=round(float(a.he[bad].median())), middle_rate=round(float(a.rate[bad].median()), 1), rate_at_2000=round(float(a.rate2000[bad].median()), 1), hidden=int(((a.rate < line) & (a.he > 4000) & (a.rate2000 >= line)).sum()), top_200_middle_hours=round(float(a.he[top].median()), 1))
        if before is not None:  # which of the two numbers moved, where the same workplace had a normal year before?
            w = a[bad].set_index("establishment_id")[["annual_average_employees", "total_hours_worked"]].join(before, rsuffix="_n", how="inner"); w = w[(w.total_hours_worked_n / w.annual_average_employees_n).between(1000, 2600)]; h = w.total_hours_worked_n / w.total_hours_worked; m = w.annual_average_employees / w.annual_average_employees_n
            out[y].update(normal_year_before=len(w), hours_fell=int(((h >= 3) & m.between(.67, 1.5)).sum()), workers_rose=int(((m >= 3) & h.between(.67, 1.5)).sum()))
        b = table(y).drop_duplicates("establishment_id").set_index("establishment_id"); before = b[(b.annual_average_employees > 0) & (b.total_hours_worked > 0)][["annual_average_employees", "total_hours_worked"]]
    return out

if __name__ == "__main__":
    for w in sys.argv[1:]: r = globals()[w](); json.dump(r, open(f"research/{'injurytypo' if w == 'hours' else 'injuryzero'}/{w}.json", "w"), indent=1); print(w, json.dumps(r)[:1500])
