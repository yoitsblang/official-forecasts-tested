"""F343: same job, same place: how much does the company decide?   python -m augur.wages load | practice | exam
Source: US Department of Labor, LCA disclosure data (offers for H-1B and similar visas), quarterly files."""
import json, re, sys
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D = DATA / "wages"
KEEP = "CASE_NUMBER CASE_STATUS RECEIVED_DATE DECISION_DATE VISA_CLASS JOB_TITLE SOC_CODE SOC_TITLE FULL_TIME_POSITION TOTAL_WORKER_POSITIONS NEW_EMPLOYMENT CONTINUED_EMPLOYMENT CHANGE_EMPLOYER EMPLOYER_NAME EMPLOYER_FEIN NAICS_CODE SECONDARY_ENTITY WORKSITE_CITY WORKSITE_COUNTY WORKSITE_STATE WAGE_RATE_OF_PAY_FROM WAGE_RATE_OF_PAY_TO WAGE_UNIT_OF_PAY PREVAILING_WAGE PW_UNIT_OF_PAY PW_WAGE_LEVEL H_1B_DEPENDENT".split()      # people's names and addresses are left out here
YEAR = {"Year": 1, "Hour": 2080, "Week": 52, "Bi-Weekly": 26, "Month": 12}


def load():
    """One small parquet per quarter; a finished one is not read again."""
    import openpyxl
    for f in sorted((D / "raw").glob("20*_*.xlsx")):
        o = D / f"q{f.stem}.parquet"
        if o.exists(): continue
        try: w = openpyxl.load_workbook(f, read_only=True, data_only=True)
        except Exception as e: print(f.name, "not readable yet", type(e).__name__, flush=True); continue
        rows = w.worksheets[0].iter_rows(values_only=True); h = [str(c).strip().upper() for c in next(rows)]; ix = [h.index(k) if k in h else None for k in KEEP]; miss = [k for k, i in zip(KEEP, ix) if i is None]
        t = pd.DataFrame([[None if i is None or i >= len(r) or r[i] is None else str(r[i]) for i in ix] for r in rows], columns=KEEP); w.close(); t.to_parquet(o); print(f.name, len(t), "missing", miss, flush=True)


def tidy(years, first=False):
    """Certified full-time H-1B offers with a wage per year. fy = fiscal year of the decision (the file).
    first=True: as in the first opening of the exam, before two repairs (2026 writes NEW YORK COUNTY for NEW YORK; some rows of 2025 have no county)."""
    O = []
    for f in sorted(D.glob("q20*_*.parquet")):
        fy = int(f.stem[1:5])
        if fy not in years: continue
        t = pd.read_parquet(f); t = t[(t.CASE_STATUS.str.strip().str.upper() == "CERTIFIED") & t.VISA_CLASS.fillna("").str.startswith("H-1B") & (t.FULL_TIME_POSITION.fillna("").str[:1].str.upper() == "Y")]
        num = lambda c: pd.to_numeric(t[c].str.replace(r"[$,]", "", regex=True), errors="coerce"); up = lambda c: t[c].fillna("").str.upper().str.replace(r"[^A-Z0-9 ]", " ", regex=True).str.replace(r" +", " ", regex=True).str.strip()
        name = up("EMPLOYER_NAME").str.replace(r"\b(INC|LLC|LLP|LP|CORP|CORPORATION|LTD|LIMITED|CO|COMPANY|INCORPORATED|US|USA|PC|PLLC)\b", "", regex=True).str.replace(r" +", " ", regex=True).str.strip()
        O.append(pd.DataFrame({"case": t.CASE_NUMBER, "fy": fy, "emp": name, "title": up("JOB_TITLE"), "occ": t.SOC_CODE.fillna("").str[:7], "place": up("WORKSITE_COUNTY") + "|" + up("WORKSITE_STATE"), "city": up("WORKSITE_CITY"), "level": t.PW_WAGE_LEVEL.fillna("none").str.strip(), "wage": num("WAGE_RATE_OF_PAY_FROM") * t.WAGE_UNIT_OF_PAY.map(YEAR), "top": num("WAGE_RATE_OF_PAY_TO") * t.WAGE_UNIT_OF_PAY.map(YEAR), "floor": num("PREVAILING_WAGE") * t.PW_UNIT_OF_PAY.map(YEAR), "new": (num("NEW_EMPLOYMENT").fillna(0) + num("CHANGE_EMPLOYER").fillna(0)) > 0, "dep": t.H_1B_DEPENDENT.fillna("").str[:1], "placed": t.SECONDARY_ENTITY.fillna("").str[:1]}))
    x = pd.concat(O, ignore_index=True).drop_duplicates("case")
    if not first: x["place"] = x.place.str.replace(r" (COUNTY|PARISH|BOROUGH|CENSUS AREA)\|", "|", regex=True); x = x[~x.place.str.startswith("|")]
    x = x[x.wage.between(30000, 900000) & x.occ.str.match(r"\d\d-\d{4}")]; x["w"] = np.log(x.wage); return x.reset_index(drop=True)


CELL = ["fy", "occ", "place", "level"]


def premium(x, cell=CELL, least=3):
    """Company against the other companies of its cell (each company once), in log wage. Cells with at least `least` others."""
    g = x.groupby(cell + ["emp"]).agg(m=("w", "mean"), n=("w", "size")).reset_index(); k = g.groupby(cell).m; g["others"] = k.transform("size") - 1; g = g[g.others >= least]; g["ref"] = (g.groupby(cell).m.transform("sum") - g.m) / g.others; g["p"] = g.m - g.ref; return g


def company(g, by=("fy", "emp")):
    """One premium per company: mean over its cells, a cell counts by the root of its cases."""
    g = g.assign(a=np.sqrt(g.n)); g["pa"] = g.p * g.a; o = g.groupby(list(by)).agg(pa=("pa", "sum"), a=("a", "sum"), n=("n", "sum"), cells=("n", "size")); o["p"] = o.pa / o.a; return o.reset_index()


r3 = lambda v: round(float(v), 3)
pct = lambda v: round(100 * (float(np.exp(v)) - 1), 1)      # log difference as percent


def spread(x, seed=1, CELL=CELL):
    """A: top against bottom quarter of the companies of a cell. One random half of each company's offers picks, the other measures."""
    z = x.assign(u=np.random.default_rng(seed).random(len(x))); k = CELL + ["emp"]; z["half"] = z.sort_values("u").groupby(k).cumcount() % 2; h = z.pivot_table(index=k, columns="half", values="w", aggfunc="mean").dropna().reset_index(); h.columns = k + ["a", "b"]
    h = h[h.groupby(CELL).a.transform("size") >= 8].copy(); q = h.groupby(CELL).a.rank(pct=True); h["r"] = np.where(q > .75, 1, np.where(q <= .25, -1, 0)); m = h[h.r != 0].groupby(CELL + ["r"]).b.mean().unstack(); d = m[1] - m[-1]; a = h[h.r != 0].groupby(CELL + ["r"]).a.mean().unstack(); return dict(cells=len(d), companies=int(h.emp.nunique()), top_over_bottom_pct=pct(d.median()), naive_pct=pct((a[1] - a[-1]).median()))


def last(c, a, b, least=5):
    """B: company premium of year a against year b."""
    l = c[(c.fy == a) & (c.n >= least)].set_index("emp").p; t = c[(c.fy == b) & (c.n >= least)].set_index("emp").p; j = pd.concat([l, t], axis=1, keys=["l", "t"]).dropna(); q = j.l.rank(pct=True); G = {n: dict(n=int(v.sum()), last_pct=pct(j.l[v].median()), now_pct=pct(j.t[v].median()), above=r3((j.t[v] > 0).mean())) for n, v in (("lowest tenth", q <= .1), ("lowest quarter", q <= .25), ("middle half", (q > .25) & (q <= .75)), ("top quarter", q > .75), ("top tenth", q > .9))}; return dict(companies=len(j), order=r3(j.l.corr(j.t, method="spearman")), corr=r3(j.l.corr(j.t)), groups=G)


def carry(g, least=3):
    """C: premium of a company in one kind of work against its premium in all other kinds (first two digits of the occupation)."""
    g = g.assign(kind=g.occ.str[:2]); c = company(g, ("fy", "emp", "kind")); c = c[c.n >= least].copy(); s = c.groupby(["fy", "emp"]); c["k"] = s.p.transform("size"); c = c[c.k >= 2]; s = c.groupby(["fy", "emp"]); c["other"] = (s.p.transform("sum") - c.p) / (c.k - 1); q = c.other.rank(pct=True); return dict(n=len(c), companies=int(c.emp.nunique()), order=r3(c.p.corr(c.other, method="spearman")), top_quarter_pct=pct(c.p[q > .75].median()), top_above=r3((c.p[q > .75] > 0).mean()), low_quarter_pct=pct(c.p[q <= .25].median()), low_above=r3((c.p[q <= .25] > 0).mean()))


def guess(x, a, b, K=3.0, cell=("occ", "place", "level")):
    """D: offers of year b guessed from year a. All guesses on the same offers (cell known a year before with 3 companies or more)."""
    o, t = x[x.fy == a], x[x.fy == b].copy(); cell = list(cell); ce = o.groupby(cell + ["emp"]).w.agg(["median", "size"]).reset_index(); base = ce.groupby(cell)["median"].agg(["median", "size"]); base = base[base["size"] >= 3]["median"].rename("cell").reset_index(); t = t.merge(base, on=cell); up = 0.0
    p = company(premium(o, ["fy"] + cell)).set_index("emp"); t["cp"] = t.emp.map(p.p * p.n / (p.n + K)).fillna(0.0); own = ce.rename(columns={"median": "own", "size": "on"}); t = t.merge(own, on=cell + ["emp"], how="left"); ti = o.groupby(["emp", "title", "place"]).w.median().rename("tw").reset_index(); t = t.merge(ti, on=["emp", "title", "place"], how="left")
    g = {"job, place, level": t.cell, "and company": t.cell + t.cp, "and company in this cell": np.where(t.own.notna(), t.own, t.cell + t.cp)}; g["and same title"] = np.where(t.tw.notna(), t.tw, g["and company in this cell"]); known = t.emp.isin(p.index); O = dict(offers=len(t), company_known=r3(known.mean()), title_known=r3(t.tw.notna().mean()))
    ew = 1 / t.groupby("emp").w.transform("size")
    for n, v in g.items(): e = (t.w - v).abs(); O[n] = dict(mean_error=r3(e.mean()), middle_error=r3(e.median()), within_10=r3((e < np.log(1.1)).mean()), mean_error_each_company=r3(np.average(e, weights=ew)))
    e = {n: (t.w - v)[known].abs() for n, v in g.items()}; O["known companies, each once"] = {n: r3(np.average(v, weights=(1 / t[known].groupby("emp").w.transform("size")))) for n, v in e.items()}; return O


def floors(x, a, b):
    """E: offers at the legal floor (within half a percent)."""
    z = x[(x.floor > 20000)].copy(); z["at"] = z.wage <= z.floor * 1.005; t = z[z.fy == b]; c = z.groupby(["fy", "emp"]).at.agg(["mean", "size"]).reset_index(); c = c[c["size"] >= 10]; j = c[c.fy == a].merge(c[c.fy == b], on="emp"); q = j.mean_x; hi = q >= .5
    return dict(offers=r3(t["at"].mean()), each_company=r3(t.groupby("emp")["at"].mean().mean()), dependent=r3(t[t.dep == "Y"]["at"].mean()), other=r3(t[t.dep == "N"]["at"].mean()), sent_to_clients=r3(t[t.placed == "Y"]["at"].mean()), order=r3(j.mean_x.corr(j.mean_y, method="spearman")), companies=len(j), half_or_more_last_year=dict(n=int(hi.sum()), now=r3(j.mean_y[hi].mean())), under_a_tenth_last_year=dict(n=int((q < .1).sum()), now=r3(j.mean_y[q < .1].mean())), above_floor_middle_pct=round(100 * float((t.wage / t.floor - 1).median()), 1))


def facts(x, a, b):
    g = premium(x); c = company(g); y = x[x.fy == b]; nl = premium(x, ["fy", "occ", "place"]); big = y.groupby("emp").size(); return dict(offers=len(y), companies=int(y.emp.nunique()), spread=spread(y), last=last(c, a, b), last_without_level=last(company(nl), a, b), last_20_offers=last(c, a, b, 20), carry=carry(g[g.fy == b]), carry_without_level=carry(nl[nl.fy == b]), spread_without_level=spread(y, CELL=["fy", "occ", "place"]), same_title=last(company(premium(x[x.title.str.len() > 3], ["fy", "title", "place"])), a, b), new_people=last(pd.concat([company(nl[nl.fy == a]), company(premium(x[(x.fy == b) & x.new], ["fy", "occ", "place"]))]), a, b), guess=guess(x, a, b), guess_without_level=guess(x, a, b, cell=("occ", "place")), floor=floors(x, a, b))


def practice():
    x = tidy((2022, 2023, 2024)); o = {f"{b}": facts(x, b - 1, b) for b in (2023, 2024)}; o["two years"] = last(company(premium(x)), 2022, 2024); o["two years, without level"] = last(company(premium(x, ["fy", "occ", "place"])), 2022, 2024); Path("research/wages/practice.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


def claims(o):
    Y = [o["2025"], o["2026"]]; ev = lambda f: all(f(v) for v in Y); C = {}; G = lambda v, k, n: v[k]["groups"][n]
    C[1] = ev(lambda v: 18 <= v["spread"]["top_over_bottom_pct"] <= 29); C[2] = ev(lambda v: 38 <= v["spread_without_level"]["top_over_bottom_pct"] <= 60); C[3] = ev(lambda v: .62 <= v["last"]["order"] <= .80 and .75 <= v["last_without_level"]["order"] <= .89)
    C[4] = ev(lambda v: 15 <= G(v, "last_without_level", "top quarter")["now_pct"] <= 25 and G(v, "last_without_level", "top quarter")["above"] >= .89 and G(v, "last_without_level", "lowest quarter")["above"] <= .09); C[5] = ev(lambda v: v["new_people"]["order"] >= .70); C[6] = ev(lambda v: v["same_title"]["order"] >= .62 and G(v, "same_title", "top quarter")["now_pct"] >= 8)
    C[7] = ev(lambda v: v["carry_without_level"]["order"] >= .42 and v["carry_without_level"]["top_above"] >= .77); C[8] = ev(lambda v: 1 - v["guess_without_level"]["and same title"]["mean_error"] / v["guess_without_level"]["job, place, level"]["mean_error"] >= .18 and v["guess_without_level"]["and same title"]["within_10"] >= .38)
    C[9] = ev(lambda v: .30 <= v["floor"]["offers"] <= .48 and v["floor"]["dependent"] - v["floor"]["other"] >= .20); C[10] = ev(lambda v: v["floor"]["half_or_more_last_year"]["now"] >= .65 and v["floor"]["under_a_tenth_last_year"]["now"] <= .13); C[11] = .70 <= o["two years, without level"]["order"] <= .86; return {k: bool(v) for k, v in C.items()}


def exam(first=False):
    """Once: fiscal 2025 and 2026 (exam.json, first=True). exam_fixed.json: the same after the two repairs of the place names."""
    x = tidy((2024, 2025, 2026), first); o = {f"{b}": facts(x, b - 1, b) for b in (2025, 2026)}; o["two years"] = last(company(premium(x)), 2024, 2026); o["two years, without level"] = last(company(premium(x, ["fy", "occ", "place"])), 2024, 2026); o["claims"] = claims(o); Path("research/wages/exam.json" if first else "research/wages/exam_fixed.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


if __name__ == "__main__":
    if sys.argv[1] == "load": load()
    if sys.argv[1] == "practice": print(json.dumps(practice(), indent=1))
    if sys.argv[1] == "exam": print(json.dumps(exam(), indent=1))
