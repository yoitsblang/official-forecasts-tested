"""College-by-year table for the closure study (public data only).
python -m augur.collegetab quarters | base | table
Unit: one main campus = first six digits of the federal OPEID. Row year t = "as of 1 January of year t".
Outcome: main campus on the government's closed-school list with a closing date in t, t+1 or t+2."""
import sys, re, glob, os, warnings
import numpy as np, pandas as pd
from .paths import DATA
warnings.filterwarnings("ignore")
R = str(DATA / "college") + "/"
OUT = R + "tab/"
os.makedirs(OUT, exist_ok=True)


def closures():
    c = pd.read_excel(R + "closed/css_20250401112047.xlsx", header=None, sheet_name=0, skiprows=31, usecols=[0, 1, 2, 3, 6, 8], dtype=str)
    c.columns = ["d", "ope", "name", "loc", "state", "country"]
    c["d"] = pd.to_datetime(c.d.astype(str).str.strip(), errors="coerce", format="%m/%d/%Y")
    c["ope"] = c.ope.astype(str).str.strip()
    c = c[c.d.notna() & c.ope.str.fullmatch(r"\d{8}")].copy()
    c["root"] = c.ope.str[:6]
    c["main"] = c.ope.str.endswith("00")
    return c


def _quarter(f):
    """one workbook -> root, dollars, recipients (first sheet = that quarter alone)"""
    x = pd.ExcelFile(f)
    sh = [n for n in x.sheet_names if n.strip().lower() == "quarterly activity"] or [n for n in x.sheet_names if n.strip().upper().endswith(" AY")] or x.sheet_names[:1]
    d = pd.read_excel(x, sheet_name=sh[0], header=None, dtype=object)
    i = [k for k in range(14) if str(d.iloc[k, 0]).strip().upper().replace(" ", "").startswith("OPEID")][0]
    h = [re.sub(r"\s+", " ", str(x)).strip().lower() for x in d.iloc[i]]
    x = d.iloc[i + 1:]
    ope = x[0].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(8)
    num = lambda js: x[js].apply(lambda s: pd.to_numeric(s, errors="coerce")).fillna(0)
    if any("$ of disb" in t for t in h):
        usd = num([j for j, t in enumerate(h) if "$ of disb" in t]).sum(axis=1)
        rec = num([j for j, t in enumerate(h) if t == "recipients"]).max(axis=1)
    else:                                                     # grants: Pell is the first pair
        js = [j for j, t in enumerate(h) if "disbursement" in t][:1]; jr = [j for j, t in enumerate(h) if "recipients" in t][:1]
        usd, rec = num(js).sum(axis=1), num(jr).sum(axis=1)
    o = pd.DataFrame({"root": ope.str[:6].values, "usd": usd.values, "rec": rec.values, "typ": x[4].astype(str).str.lower().str.strip().values})
    o = o[o.root.str.fullmatch(r"\d{6}")]
    return o.groupby("root").agg(usd=("usd", "sum"), rec=("rec", "sum"), typ=("typ", "first")).reset_index()


def quarters():
    P = []
    for kind, pat in (("dl", "loans/dl_*.xls"), ("fl", "loans/fl_*.xls"), ("pell", "grants/gr_*.xls")):
        for f in sorted(glob.glob(R + pat)):
            y, q = map(int, re.search(r"_(\d{4})q(\d)", f).groups())
            o = _quarter(f); o["kind"], o["q"] = kind, (y * 4 + q + 1)          # q index: calendar quarter = 4*year+0..3; Jul-Sep of y -> 4y+2
            P.append(o); print(kind, y, q, len(o), round(o.usd.sum() / 1e9, 2), flush=True)
    d = pd.concat(P)
    d["kind2"] = d.kind.replace({"fl": "loan", "dl": "loan"})
    a = d.groupby(["root", "q", "kind2"]).agg(usd=("usd", "sum"), rec=("rec", "sum")).unstack("kind2").fillna(0)
    a.columns = [f"{k}_{m}" for m, k in a.columns]
    a.reset_index().to_parquet(OUT + "quarters.parquet")
    d[["root", "q", "typ"]].drop_duplicates(["root"], keep="last").to_parquet(OUT + "typ.parquet")
    print("quarters", a.shape)


def _read(name, **k):
    return pd.read_csv(R + f"ipeds/colleges_{name}.csv", low_memory=False, **k)


def base():
    """yearly facts by main campus (no future fields used)"""
    d = _read("ipeds_directory", usecols=["unitid", "year", "opeid", "inst_name", "state_abbr", "county_fips", "inst_control", "institution_level", "title_iv_indicator", "sector",
                                          "inst_system_name", "hbcu", "urban_centric_locale", "degree_granting", "offering_highest_level", "hospital", "date_closed"], dtype={"opeid": str})
    d = d[(d.year >= 1995)].copy()
    d["opeid"] = d.opeid.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(8)
    d = d[d.opeid.str.fullmatch(r"\d{8}") & (d.opeid != "00000000")]
    d["root"] = d.opeid.str[:6]
    m = d[["unitid", "year", "root"]]
    neg = lambda x, cs: x[cs].apply(lambda s: pd.to_numeric(s, errors="coerce")).where(lambda v: ~v.isin([-1, -2, -3]))
    # enrollment
    e = _read("ipeds_enrollment-fte"); e["fte"] = neg(e, ["rep_fte"]).rep_fte.fillna(neg(e, ["est_fte"]).est_fte)
    e = e.pivot_table(index=["unitid", "year"], columns="level_of_study", values="fte", aggfunc="sum")
    e = pd.DataFrame({"fte_ug": e.get(1), "fte_gr": e.drop(columns=[1, 99], errors="ignore").sum(axis=1, min_count=1)}).reset_index()
    H = []
    for ch in pd.read_csv(R + "ipeds/colleges_ipeds_headcount.csv", chunksize=3_000_000, usecols=["unitid", "year", "race", "sex", "ftpt", "level_of_study", "degree_seeking", "class_level", "headcount"]):
        H.append(ch[(ch.race == 99) & (ch.sex == 99)])
    h = pd.concat(H); h["headcount"] = neg(h, ["headcount"]).headcount
    print("headcount levels", h.groupby(["ftpt", "level_of_study", "degree_seeking", "class_level"]).size().sort_values().tail(8).to_dict())
    h = h[(h.ftpt == 99) & (h.level_of_study.isin([99]))].groupby(["unitid", "year"]).headcount.max().rename("heads").reset_index()
    # staff
    s = _read("ipeds_salaries_is", usecols=["unitid", "year", "academic_rank", "contract_length", "sex", "instruc_staff_count", "salary_outlays"])
    s = s[(s.academic_rank == 99) & (s.sex == 99)]; s[["n", "pay"]] = neg(s, ["instruc_staff_count", "salary_outlays"]).values
    s = s[s.contract_length == 99] if (s.contract_length == 99).any() else s
    s = s.groupby(["unitid", "year"]).agg(fac_n=("n", "max"), fac_pay=("pay", "max")).reset_index()
    a = _read("ipeds_admissions-enrollment"); a = a[a.sex == 99]; a[["ap", "ad", "en"]] = neg(a, ["number_applied", "number_admitted", "number_enrolled_total"]).values
    a = a[["unitid", "year", "ap", "ad", "en"]].drop_duplicates(["unitid", "year"])
    r = _read("ipeds_fall-retention"); r = r[r.ftpt == 1]; r["ret"] = neg(r, ["retention_rate"]).retention_rate; r["cohort"] = neg(r, ["prev_cohort"]).prev_cohort
    r = r[["unitid", "year", "ret", "cohort"]].drop_duplicates(["unitid", "year"])
    fin = ["rev_tuition_fees_gross", "rev_tuition_fees_net", "rev_auxiliary_enterprises_net", "rev_auxiliary_enterprises_gross", "rev_investment_return", "rev_gifts_grants_contracts", "rev_total_current", "exp_instruc_total",
           "exp_total_current", "exp_total_salaries", "exp_total_depr", "exp_total_interest", "sch_total_student_aid", "sch_allowances_total", "endowment_end", "assets", "liabilities", "assets_net", "longterm_debt",
           "plant_prop_equip_debt", "equity_total", "equity_end", "income_net", "equity_changes_total", "plant_prop_equip_net", "longterm_investments", "def_outflows_resources", "own_endowment_assets", "sch_pell_grant"]
    f = _read("ipeds_finance", usecols=["unitid", "year"] + fin); f[fin] = f[fin].apply(lambda s: pd.to_numeric(s, errors="coerce")).where(lambda v: ~v.isin([-1, -2, -3]))
    for n, t in (("fte", e), ("head", h), ("staff", s), ("adm", a), ("ret", r), ("fin", f)):
        t = t.merge(m, on=["unitid", "year"]); val = [c for c in t if c not in ("unitid", "year", "root")]
        if n == "ret": g = t.sort_values("cohort").groupby(["root", "year"])[val].last()
        else: g = t.groupby(["root", "year"])[val].sum(min_count=1)
        g.reset_index().to_parquet(OUT + f"b_{n}.parquet"); print(n, g.shape, flush=True)
    d["is_main"] = d.opeid.str.endswith("00")
    d = d.sort_values(["root", "year", "is_main", "opeid"], ascending=[True, True, False, True])
    g = d.groupby(["root", "year"]).agg(unitid=("unitid", "first"), name=("inst_name", "first"), state=("state_abbr", "first"), county=("county_fips", "first"), control=("inst_control", "first"),
                                        level4=("institution_level", lambda s: float((s == 4).any())), lev=("offering_highest_level", "max"), t4=("title_iv_indicator", lambda s: float((s == 1).any())), sector=("sector", "first"),
                                        system=("inst_system_name", "first"), hbcu=("hbcu", "first"), locale=("urban_centric_locale", "first"), degree=("degree_granting", "max"), units=("unitid", "nunique"), has_main=("is_main", "max"),
                                        ipeds_closed=("date_closed", "first")).reset_index()
    g.to_parquet(OUT + "b_dir.parquet"); print("dir", g.shape)


if __name__ == "__main__":
    {"quarters": quarters, "base": base}[sys.argv[1]]()
