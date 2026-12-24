"""When will a federal rule really come out? The government's own calendar against what happened.

Twice a year every federal agency lists the rules it is writing and the month in which it means to print the next step
(the Unified Agenda, reginfo.gov, every edition since fall 1995). The Federal Register shows when each step really came out.

  parse   agenda files -> one row for each rule in each edition (never the officials' names, phones or addresses)
  get     newer months of the Federal Register; settle = what became of a sealed list
  run     the exam's forecasts, in parts; tables = everything it shows -> research/lateness/exam.json
  seal    chances for every rule still open in the newest calendar -> ledger/world2027/rules_<day>.json
Plan, claims and results: research/lateness/PLAN.md. Data: AUGUR_DATA/lateness/rules
"""
from __future__ import annotations
import io, re, sys, json, gzip, glob, html, hashlib
from pathlib import Path
from .paths import DATA
from xml.etree import ElementTree as ET
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent
D = DATA / "lateness/rules"
# Day each edition went online: to 2017 from the American Action Forum's table, later ones from release news (checked in PLAN.md)
OUT = {"199510": "1995-11-28", "199604": "1996-04-25", "199610": "1996-11-18", "199704": "1997-04-04", "199710": "1997-10-01", "199804": "1998-04-15", "199810": "1998-10-27", "199904": "1999-04-12", "199910": "1999-11-09",
       "200004": "2000-04-13", "200010": "2000-10-30", "200104": "2001-04-25", "200110": "2001-11-05", "200204": "2002-04-30", "200210": "2002-10-30", "200304": "2003-05-07", "200310": "2003-12-05", "200404": "2004-06-17",
       "200410": "2004-11-22", "200504": "2005-04-27", "200510": "2005-10-07", "200604": "2006-04-24", "200610": "2006-12-01", "200704": "2007-03-29", "200710": "2007-11-21", "200804": "2008-04-24", "200810": "2008-11-12",
       "200904": "2009-04-22", "200910": "2009-11-18", "201004": "2010-04-07", "201010": "2010-11-29", "201104": "2011-06-01", "201110": "2011-12-19", "201210": "2012-12-21", "201304": "2013-07-03", "201310": "2013-11-26",
       "201404": "2014-05-23", "201410": "2014-11-21", "201504": "2015-05-21", "201510": "2015-11-19", "201604": "2016-05-18", "201610": "2016-11-17", "201704": "2017-07-20", "201710": "2017-12-14", "201804": "2018-05-09",
       "201810": "2018-10-17", "201904": "2019-05-22", "201910": "2019-11-20", "202004": "2020-06-30", "202010": "2020-12-09", "202104": "2021-06-11", "202110": "2021-12-10", "202204": "2022-06-21", "202210": "2023-01-04",
       "202304": "2023-06-13", "202310": "2023-12-06", "202404": "2024-07-05", "202410": "2024-12-13", "202504": "2025-09-04", "202510": "2026-07-03"}
KEEP = ["RIN", "RULE_TITLE", "PRIORITY_CATEGORY", "RIN_STATUS", "RULE_STAGE", "MAJOR", "RPLAN_ENTRY", "RFA_REQUIRED", "FEDERALISM", "INTERNATIONAL_INTEREST", "EO_13771_DESIGNATION"]
txt = lambda e, k: (e.findtext(k) or "").strip()
clean = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", re.sub(r"<head>.*?</head>", " ", s or "", flags=re.S)))).strip()


def edition(p: Path) -> str:
    if "SPRING" in p.name: return "201804"
    k = re.search(r"_(\d{4,6})\.xml", p.name).group(1); return k + "10" if len(k) == 4 else k


def parse_one(p: Path) -> pd.DataFrame:
    rows, ed = [], edition(p)
    raw = re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]", b"", p.read_bytes()); raw = re.sub(rb"&(?!(#\d+|#x[0-9a-fA-F]+|amp|lt|gt|quot|apos);)", b"&amp;", raw)      # two files of 2004 hold stray control characters
    if ed in ("200404", "200410"): raw = raw.decode("utf8", "replace").encode("utf8")
    for _, e in ET.iterparse(io.BytesIO(raw), events=("end",)):
        if e.tag != "RIN_INFO": continue
        r = {k: txt(e, k) for k in KEEP}; ag, pa = e.find("AGENCY"), e.find("PARENT_AGENCY")
        r["agency"], r["agency_name"] = (txt(ag, "CODE"), txt(ag, "NAME")) if ag is not None else ("", "")
        r["parent"], r["parent_name"] = (txt(pa, "CODE"), txt(pa, "NAME")) if pa is not None else (r["agency"], r["agency_name"])
        r["abstract"] = clean(txt(e, "ABSTRACT"))[:1500]; r["ncfr"] = len(e.findall("CFR_LIST/CFR"))
        r["times"] = json.dumps([[txt(t, "TTBL_ACTION"), txt(t, "TTBL_DATE"), txt(t, "FR_CITATION")] for t in e.findall("TIMETABLE_LIST/TIMETABLE")])
        r["dead"] = json.dumps([[txt(t, "DLINE_TYPE"), txt(t, "DLINE_ACTION_STAGE"), txt(t, "DLINE_DATE")] for t in e.findall("LEGAL_DLINE_LIST/LEGAL_DLINE_INFO")])
        rows.append(r); e.clear()
    return pd.DataFrame(rows).assign(edition=ed, asof=pd.Timestamp(OUT[ed]))


def parse():
    (D / "rows").mkdir(exist_ok=True)
    for p in sorted((D / "agenda").glob("*.xml")):
        q = D / "rows" / f"{edition(p)}.parquet"
        if q.exists(): continue
        try: d = parse_one(p)
        except ET.ParseError as x: print("BAD", p.name, x); continue
        d.to_parquet(q); print(edition(p), len(d), d.RULE_STAGE.value_counts().to_dict(), flush=True)


# ---------- what was really printed ----------
NOT = r"correct|extension|extend|reopen|re-open|hearing|meeting|delay|postpon|withdraw|stay\b|confirm|availab|cancel|effective date|suspen|technical amend|announcement|deviation|closure|inseason|in-season|adjustment to"
def printed() -> pd.DataFrame:
    """every rule or proposal in the Federal Register that carries a RIN: rin, day, kind (prop, pre or final), whether it is a real step"""
    q = D / "printed.parquet"
    if q.exists(): return pd.read_parquet(q)
    rows = []
    for p in sorted((D / "fr").glob("*.json.gz")):
        for d in json.load(gzip.open(p, "rt", encoding="utf8")):
            for r in d["regulation_id_numbers"] or []: rows.append((r.strip().upper(), d["publication_date"], d["type"], (d["action"] or "").lower(), d["document_number"], bool(d["correction_of"])))
    f = pd.DataFrame(rows, columns=["rin", "day", "type", "action", "doc", "corr"]); f["day"] = pd.to_datetime(f.day); a = f.action
    f["kind"] = np.where(f.type == "Rule", "final", np.where(a.str.contains(r"advance|anprm|request for information|inquiry"), "pre", "prop"))
    f["real"] = ~f["corr"] & ~a.str.contains(NOT) | a.str.contains(r"^(?:direct |interim |temporary )?final rule[;,.]? *(?:request|with|$)|^(?:supplemental )?notice of proposed rulemaking") & ~a.str.contains(r"correct|extension|reopen|withdraw|delay|cancel|hearing\.$")
    f["real"] |= a.str.contains(r"^notice of proposed rulemaking(?: \(nprm\))?,? and notice of public hearing")
    f = f.drop_duplicates(["rin", "doc"]); f.to_parquet(q); return f


KIND = [("pre", r"anprm|advance notice|request for (?:information|comment)|\brfi\b|notice of inquiry"), ("prop", r"nprm|proposed rule|reproposal|proposed rulemaking|proposed directive"),
        ("final", r"final|temporary (?:rule|regulation)|\bifr\b|report and order|r&o")]
SKIP = r"effective|comment|hearing|meeting|correct|withdraw|undetermined|review|analy|petition|briefing|staff|extended|reopen|delay|request for hearing"
def kind(action: str) -> str:
    a = html.unescape(action or "").lower()
    if re.search(SKIP, a) and not re.search(r"^(interim final rule|final rule|nprm|direct final rule) (and|with|;) *request for comment|^final rule with comment$|^interim final rule with comment", a): return ""
    for k, r in KIND:
        if re.search(r, a): return k
    return ""
def when(d: str):
    """-> (months since year 0, day or 0) or None"""
    m = re.match(r"(\d\d?)/(\d\d?)/(\d{4})$", d or "")
    if not m or not 1 <= int(m[1]) <= 12: return None
    return int(m[3]) * 12 + int(m[1]) - 1, int(m[2])


def promises() -> pd.DataFrame:
    """one row for each open rule in each edition whose next printed step has a month: what the agency promised and all that its own entry says"""
    q = D / "promises.parquet"
    if q.exists(): return pd.read_parquet(q)
    out = []
    for p in sorted((D / "rows").glob("*.parquet")):
        d = pd.read_parquet(p); a = d["asof"].iloc[0]; am = a.year * 12 + a.month - 1; af = am + (a.day - 1) / 30.4
        for r in d.itertuples():
            if r.RULE_STAGE == "Completed Actions": continue
            fut, past = [], []
            for ac, dt, fr in json.loads(r.times):
                w = when(dt); k = kind(ac)
                if w is None: continue
                if w[1] == 0 and w[0] >= am and k: fut.append((w[0], k, ac))
                elif w[1] > 0 and w[0] + (w[1] - 1) / 30.4 <= af: past.append((w[0] + (w[1] - 1) / 30.4, k, ac, bool(fr)))
            o = dict(rin=r.RIN.upper(), edition=r.edition, asof=a, stage=r.RULE_STAGE, title=r.RULE_TITLE, abstract=r.abstract, priority=r.PRIORITY_CATEGORY, status=r.RIN_STATUS, major=r.MAJOR, plan=r.RPLAN_ENTRY, rfa=r.RFA_REQUIRED, fed=r.FEDERALISM,
                     intl=r.INTERNATIONAL_INTEREST, eo=r.EO_13771_DESIGNATION, agency=r.agency, agency_name=r.agency_name, parent=r.parent, parent_name=r.parent_name, ncfr=r.ncfr, am=am)
            o["dated"] = bool(fut)
            if fut:
                t = min(fut); o.update(target=t[0], want=t[1], words=t[2], lead=t[0] - am, nfut=len(fut))
            steps = [x for x in past if x[1]]; o["nsteps"] = len(steps); o["since"] = af - max(x[0] for x in steps) if steps else np.nan; o["lastkind"] = max(steps)[1] if steps else ""
            o["age"] = af - min(x[0] for x in past) if past else np.nan
            ce = [when(dt) for ac, dt, fr in json.loads(r.times) if "comment" in ac.lower() and "end" in ac.lower() and when(dt)]; o["comment"] = max(x[0] for x in ce) - am if ce else np.nan
            dl = json.loads(r.dead); o["statute"] = any("tat" in x[0] for x in dl); o["court"] = any("udic" in x[0] for x in dl); z = [when(x[2]) for x in dl if when(x[2])]; o["deadline"] = min((x[0] for x in z), key=lambda m: abs(m - am)) - am if z else np.nan
            out.append(o)
    f = pd.DataFrame(out).drop_duplicates(["rin", "edition"]).sort_values(["asof", "rin"]).reset_index(drop=True); f.to_parquet(q); return f


def reported() -> pd.DataFrame:
    """steps that later editions report as done, with their day: the second witness beside the Federal Register"""
    q = D / "reported.parquet"
    if q.exists(): return pd.read_parquet(q)
    seen = {}
    for p in sorted((D / "rows").glob("*.parquet")):
        d = pd.read_parquet(p, columns=["RIN", "times", "asof"]); a = d["asof"].iloc[0]
        for rin, t in zip(d.RIN, d.times):
            for ac, dt, fr in json.loads(t):
                w = when(dt)
                if not w or not w[1]: continue
                k = kind(ac) or ("withdrawn" if re.search(r"withdr", ac.lower()) else "")
                if not k: continue
                try: day = pd.Timestamp(w[0] // 12, w[0] % 12 + 1, w[1])
                except ValueError: continue
                if day <= a: seen.setdefault((rin.upper(), day, k), (a, bool(fr), ac))
    f = pd.DataFrame([(r, d, k, v[0], v[1], v[2]) for (r, d, k), v in seen.items()], columns=["rin", "day", "kind", "told", "cited", "words"]); f.to_parquet(q); return f


def steps() -> pd.DataFrame:
    """both witnesses together: the Federal Register by RIN, and what later editions of the calendar report as printed"""
    a = printed(); b = reported(); return pd.concat([a[a.real][["rin", "day", "kind"]], b[b.kind.isin(["pre", "prop", "final"])][["rin", "day", "kind"]]]).drop_duplicates()


def outcome(f: pd.DataFrame, steps: pd.DataFrame) -> pd.Series:
    """first day after the edition came out on which the promised kind of step (or a later kind) was printed"""
    rank = {"pre": 0, "prop": 1, "final": 2}; s = steps[steps.kind.isin(rank)].assign(k=lambda x: x.kind.map(rank)).sort_values(["rin", "day"]); by = {r: (g.day.values, g.k.values) for r, g in s.groupby("rin")}; out = []
    for r, a, w in zip(f.rin, f["asof"].values, f.want.map(rank).values):
        g = by.get(r)
        if g is None or w != w: out.append(np.datetime64("NaT")); continue
        ok = (g[0] > a) & (g[1] >= w); out.append(g[0][ok][0] if ok.any() else np.datetime64("NaT"))
    return pd.Series(pd.to_datetime(out), index=f.index)


# ---------- what could be known on the day the calendar came out ----------
def queue() -> pd.DataFrame:
    """the White House review desk (OIRA): each rule sent there, when it came in and when it was cleared"""
    q = D / "queue.parquet"
    if q.exists(): return pd.read_parquet(q)
    rows = []
    for p in sorted((D / "oira").glob("*.xml")):
        for g in re.findall(r"<REGACT>(.*?)</REGACT>", p.read_text(encoding="utf8", errors="replace"), flags=re.S):
            t = lambda k: (re.search(rf"<{k}>(.*?)</{k}>", g, flags=re.S) or [0, ""])[1].strip()
            rows.append((t("RIN").upper(), t("STAGE"), t("DATE_RECEIVED"), t("DATE_COMPLETED"), t("DECISION")))
    f = pd.DataFrame(rows, columns=["rin", "stage", "came", "done", "decision"]); f["came"], f["done"] = pd.to_datetime(f.came, errors="coerce"), pd.to_datetime(f.done, errors="coerce")
    f = f.dropna(subset=["came"]).sort_values("done").drop_duplicates(["rin", "stage", "came"]); f.to_parquet(q); return f

PARTY = [("1993-01-20", 0), ("2001-01-20", 1), ("2009-01-20", 0), ("2017-01-20", 1), ("2021-01-20", 0), ("2025-01-20", 1)]      # days a new party took over
ELECT = [("2000-11-07", "2001-01-20"), ("2008-11-04", "2009-01-20"), ("2016-11-08", "2017-01-20"), ("2020-11-03", "2021-01-20"), ("2024-11-05", "2025-01-20")]      # the vote that decided it

STRICT = False      # the exam ran with False


def today(f: pd.DataFrame) -> pd.DataFrame:
    """what depends on the day of the forecast (f.asof): review desk, politics, distance to the promised month"""
    q0 = queue(); by = {k: g for k, g in q0.groupby("rin")}; o = []
    if STRICT:      # second version (Dec 24, 2026): a review counts only if it is of the step that is due, and only until something is printed; months since the last print come from the Federal Register too
        p = printed(); p = p[p.real]; pr = {r: g.day.values for r, g in p.groupby("rin")}; last = [max((d for d in pr.get(r, ()) if d <= a), default=None) for r, a in zip(f.rin, f["asof"].values)]
        m = np.array([np.nan if d is None else (a - d) / np.timedelta64(1, "D") / 30.4 for d, a in zip(last, f["asof"].values)]); f["since0"] = f.since; f["since"] = np.fmin(f.since.astype(float), m)
    for rin, a, since, w in zip(f.rin, f["asof"], f.since, f.want):
        g = by.get(rin); g = g[g.came <= a] if g is not None else None
        if STRICT and g is not None: g = g[g.stage.str.contains("Final") if w == "final" else ~g.stage.str.contains("Prerule|Notice")]
        if g is None or not len(g): o.append((0, np.nan, np.nan, 0)); continue
        z = g.sort_values("came").iloc[-1]; open_ = pd.isna(z.done) or z.done > a; t = (a - (z.came if open_ else z.done)).days / 30.4
        fresh = not open_ and (np.isnan(since) or t < since) and "ithdraw" not in (z.decision or ""); o.append((2 if fresh else 1 if open_ else 0, t if (open_ or fresh) else np.nan, t, len(g)))
    f[["desk", "deskage", "desklast", "deskn"]] = o
    a = f["asof"]; f["party"] = 0; f["newparty"] = 0.
    for d, k in PARTY: m = a >= d; f.loc[m, "party"] = k; f.loc[m, "newparty"] = (a[m] - pd.Timestamp(d)).dt.days / 30.4
    f["lame"] = np.nan
    for v, d in ELECT: m = (a >= v) & (a < d); f.loc[m, "lame"] = (pd.Timestamp(d) - a[m]).dt.days / 30.4      # months left of a president whose successor is of the other party
    f["term"] = ((pd.DatetimeIndex(a).year - 1993) % 4) * 12 + pd.DatetimeIndex(a).month; f["tdays"] = [((pd.Timestamp(int(m) // 12, int(m) % 12 + 1, 1) + pd.offsets.MonthEnd(0)) - x).days / 30.4 for m, x in zip(f.target, a)]
    f["tmonth"] = f.target % 12 + 1; f["amonth"] = f.am % 12 + 1; y = f.title.str.extract(r"((?:19|20)\d\d)")[0].astype(float); f["yearin"] = y - f.target // 12; f["annual"] = f.title.str.contains(r"annual|fiscal year|\bFY\b|\bCY\b|payment system|fee schedule|quota|frameworks|season", case=False).astype(int)
    return f


def table() -> pd.DataFrame:
    """promises with history, review desk and politics; nothing dated after the edition"""
    q = D / "table.parquet"
    if q.exists(): return pd.read_parquet(q)
    f = promises().copy(); f["title"] = f.title.fillna("")
    eds = {e: i for i, e in enumerate(sorted(f.edition.unique()))}; f["en"] = f.edition.map(eds); H = {}; rows = []
    for r in f.itertuples():      # rows are in order of time
        h = H.setdefault(r.rin, dict(first=r.en, am0=r.am, seen=0, last=None, tar0=None, t0kind=None, moves=0, nodate=0)); L = h["last"]; same = bool(L is not None and r.dated and L[2] and L[1] == r.want)
        if r.dated and h["t0kind"] != r.want: h.update(tar0=r.target, t0kind=r.want, moves=0, am1=r.am)
        rows.append((h["seen"], r.am - h["am0"], r.en - L[0] if L else np.nan, r.target - L[2] if same else np.nan, h["moves"] + bool(same and r.target > L[2]), r.target - h["tar0"] if r.dated else np.nan, r.am - h.get("am1", r.am), h["nodate"], L[3] if L else ""))
        if same and r.target > L[2]: h["moves"] += 1
        h["seen"] += 1; h["nodate"] += not r.dated; h["last"] = (r.en, r.want if r.dated else None, r.target if r.dated else None, r.stage)
    f[["seen", "listed", "gap", "slip1", "moves", "slipall", "waiting", "nodate", "stage0"]] = rows
    f = f[f.dated & f.want.isin(["prop", "final"]) & (f.lead <= 60)].reset_index(drop=True)
    f = today(f); f.to_parquet(q); return f


# ---------- the forecaster: chance of coming out in each stretch of months, given that it is still pending ----------
EDGE = np.array([0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 21, 24.])
CAT = ["agency", "parent", "want", "stage", "priority", "status", "major", "plan", "rfa", "fed", "intl", "eo", "lastkind", "stage0"]
NUM = ["ncfr", "nsteps", "since", "age", "comment", "deadline", "statute", "court", "nfut", "seen", "listed", "gap", "slip1", "moves", "slipall", "waiting", "nodate", "desk", "deskage", "desklast", "deskn", "party", "newparty", "lame", "tdays", "tmonth", "amonth", "yearin", "annual", "rec12", "recn"]
DESK = ["desk", "deskage", "desklast", "deskn"]
BUCK = [-1, 1.5, 3.5, 6.5, 9.5, 12.5, 100]


def kept_early(f: pd.DataFrame) -> list:
    """printed in the five months before the calendar came out and not yet in its entry: that promise was already kept"""
    p = printed(); p = p[p.real & p.kind.isin(["prop", "final"])]; by = {r: list(zip(g.day.values, g.kind)) for r, g in p.groupby("rin")}; D1 = np.timedelta64(1, "D")
    return [any(a - 150 * D1 <= d <= a and (k == w or k == "final") and (np.isnan(s) or (a - d) / D1 < s * 30.4 - 6) for d, k in by.get(r, ())) for r, a, w, s in zip(f.rin, f["asof"].values, f.want, f.since0 if "since0" in f else f.since)]


def ready(steps: pd.DataFrame, now: str) -> pd.DataFrame:
    """table + outcome (T = months from the release to the print, NaN = not yet) + each agency's own record as known on the release day"""
    f = table(); f["out"] = outcome(f, steps); f["T"] = (f["out"] - f["asof"]).dt.days / 30.4; f["seenfor"] = (pd.Timestamp(now) - f["asof"]).dt.days / 30.4; f["buck"] = np.digitize(f.tdays, BUCK)
    p = printed(); p = p[p.real]; by = {r: np.sort(g.day.values) for r, g in p.groupby("rin")}      # umbrella numbers (Coast Guard zones, airworthiness orders) cover many small rules: more than 4 prints in the 3 years before
    f["prints3"] = [0 if (g := by.get(r)) is None else int(((g <= a) & (g > a - np.timedelta64(1096, "D"))).sum()) for r, a in zip(f.rin, f["asof"].values)]; f = f[f.prints3 <= 4].reset_index(drop=True)
    f["early"] = kept_early(f)
    f["y12"] = (f["T"] <= 12).astype(float); f["rec12"], f["recn"], f["base12"], f["rival12"] = np.nan, 0., np.nan, np.nan; f["cap"] = f["T"].fillna(99).clip(upper=24); f["basemed"], f["rivalmed"] = np.nan, np.nan
    for a in sorted(f["asof"].unique()):
        m = f["asof"] == a; old = f[(f["asof"] <= a - pd.Timedelta(days=366)) & (f["asof"] >= a - pd.Timedelta(days=366 * 9))]
        if len(old) < 2000: continue
        b = old.groupby(["want", "buck"]).y12.mean(); key = pd.MultiIndex.from_frame(f.loc[m, ["want", "buck"]]); base = b.reindex(key).fillna(old.y12.mean()).values
        z = old.assign(e=old.y12 - b.reindex(pd.MultiIndex.from_frame(old[["want", "buck"]])).values); g = z.groupby("agency").e.agg(["sum", "size"]); sh = g["sum"] / (g["size"] + 30)
        f.loc[m, "base12"] = base; f.loc[m, "rec12"] = f.loc[m, "agency"].map(sh).fillna(0).values; f.loc[m, "recn"] = np.log1p(f.loc[m, "agency"].map(g["size"]).fillna(0)).values; f.loc[m, "rival12"] = np.clip(base + f.loc[m, "rec12"].values, .01, .99)
        o2 = f[(f["asof"] <= a - pd.Timedelta(days=731)) & (f["asof"] >= a - pd.Timedelta(days=366 * 10))]
        if len(o2) < 2000: continue
        bm = o2.groupby(["want", "buck"]).cap.median(); f.loc[m, "basemed"] = bm.reindex(key).fillna(24).values; am = o2.groupby(["agency", "want"]).cap.agg(["median", "size"]); k2 = pd.MultiIndex.from_frame(f.loc[m, ["agency", "want"]]); am = am.reindex(k2)
        f.loc[m, "rivalmed"] = np.where(am["size"].fillna(0) >= 30, am["median"], bm.reindex(key).fillna(24).values)
    return f


def words(f: pd.DataFrame) -> pd.Series:
    """a score from the title and summary alone: for each edition, learned only from promises made at least a year earlier"""
    from sklearn.feature_extraction.text import HashingVectorizer, TfidfTransformer
    from sklearn.linear_model import LogisticRegression
    t = (f.title + " . " + f.title + " . " + f.abstract.fillna("").str[:600]).str.lower(); V = HashingVectorizer(n_features=2 ** 16, ngram_range=(1, 2), stop_words="english", alternate_sign=False, norm=None, binary=True).transform(t).tocsr(); r = pd.Series(np.nan, index=f.index)
    for a in sorted(f["asof"].unique()):
        m = np.flatnonzero(f["asof"] == a); o = np.flatnonzero((f["asof"] <= a - pd.Timedelta(days=366)) & (f["asof"] >= a - pd.Timedelta(days=366 * 7)))
        if len(o) < 2000: continue
        tf = TfidfTransformer(sublinear_tf=True).fit(V[o]); c = LogisticRegression(C=.5, solver="liblinear").fit(tf.transform(V[o]), f.y12.values[o] > 0); r.iloc[m] = c.decision_function(tf.transform(V[m]))
    return r


def later(days: int, steps_: pd.DataFrame, now: str) -> pd.DataFrame:
    """the same promises looked at again `days` after the calendar came out: rules printed since are gone, the review desk and the time to the promised month are new"""
    f = table().drop(columns=["desk", "deskage", "desklast", "deskn", "party", "newparty", "lame", "term", "tdays", "tmonth", "amonth", "yearin", "annual"]); f["out0"] = outcome(f, steps_); f = f[~np.array(kept_early(f))].copy(); f["asof0"] = f["asof"]; f["asof"] = f["asof"] + pd.Timedelta(days=days)
    f = f[~(f.out0 <= f["asof"]) & (f["asof"] <= pd.Timestamp(now))].reset_index(drop=True); old = f.am.copy(); f["am"] = f["asof"].dt.year * 12 + f["asof"].dt.month - 1
    for c in ("since", "age", "waiting", "listed"): f[c] = f[c] + days / 30.4
    for c in ("comment", "deadline"): f[c] = f[c] - (f.am - old)
    f = today(f); f["tdays"] = f.tdays.clip(lower=-24); t = table; globals()["table"] = lambda: f
    try: return ready(steps_, now)
    finally: globals()["table"] = t



def cells(f: pd.DataFrame) -> pd.DataFrame:
    """the strongest rule one could keep on a card: past share by step wanted x review desk x earlier slips x how soon it is promised, moved by the agency's own record; learned from the nine years before"""
    k = pd.DataFrame(dict(want=f.want, desk=f.desk, mv=f.moves.clip(upper=5), near=(f.tdays > 6.5).astype(int), new=(f.seen == 0).astype(int))); K = list(k); z = pd.concat([f[["asof", "agency", "y12", "cap"]], k], axis=1); o = pd.DataFrame(index=f.index, columns=["card12", "cardmed"], dtype=float)
    for a in sorted(f["asof"].unique()):
        m = z["asof"] == a; old = z[(z["asof"] <= a - pd.Timedelta(days=366)) & (z["asof"] >= a - pd.Timedelta(days=366 * 9))]
        if len(old) < 2000: continue
        g = old.groupby(K).y12.agg(["mean", "size"]); two = old.groupby(["want", "desk"]).y12.mean(); g["p"] = (g["mean"] * g["size"] + 20 * two.reindex(g.index.droplevel(["mv", "near", "new"])).values) / (g["size"] + 20)
        fit = lambda q: g.p.reindex(pd.MultiIndex.from_frame(q[K])).fillna(old.y12.mean()).values
        e = pd.Series(old.y12.values - fit(old)).groupby(old.agency.values).agg(["sum", "size"]); sh = e["sum"] / (e["size"] + 40); o.loc[m, "card12"] = np.clip(fit(z[m]) + z.loc[m, "agency"].map(sh).fillna(0).values, .01, .99)
        o2 = z[(z["asof"] <= a - pd.Timedelta(days=731)) & (z["asof"] >= a - pd.Timedelta(days=366 * 10))]
        if len(o2) >= 2000: o.loc[m, "cardmed"] = o2.groupby(K).cap.median().reindex(pd.MultiIndex.from_frame(z.loc[m, K])).fillna(24).values
    return o


def stretch(f: pd.DataFrame, upto=None) -> tuple:
    """one row for each rule and stretch of months it was still pending in; upto = months it could be watched for training"""
    n = len(EDGE) - 1; i = np.repeat(np.arange(len(f)), n); b = np.tile(np.arange(n), len(f)); lo, hi = EDGE[b], EDGE[b + 1]; T = f["T"].fillna(999).values[i]
    if upto is None: keep = np.ones(len(i), bool); y = None
    else: w = np.asarray(upto)[i]; keep = (T > lo) & (w >= hi); y = (T <= hi)[keep].astype(np.int8)      # only stretches watched to their end: a half-watched one would count only when something came
    i, lo, hi = i[keep], lo[keep], hi[keep]; mid = (lo + hi) / 2
    X = f[NUM].astype(np.float32).iloc[i].reset_index(drop=True); X["lo"], X["wide"], X["rel"] = lo.astype(np.float32), (hi - lo).astype(np.float32), (mid - f.tdays.values[i]).astype(np.float32)
    X["cal"] = ((f.am.values[i] + (f["asof"].dt.day.values[i] / 30.4) + mid) % 12).astype(np.float32); X["term"] = ((f.term.values[i] - 1 + mid) % 48).astype(np.float32)
    for c in CAT: X[c] = f[c].values[i]
    return X, y, i


def forecast(f: pd.DataFrame, e: str, drop=(), seed=0, rounds=350) -> pd.DataFrame:
    """train on what was known the day edition e came out, then give each of its rules a chance for every stretch"""
    import lightgbm as lgb
    te = f[f.edition == e]; a = te["asof"].iloc[0]; tr = f[(f["asof"] < a - pd.Timedelta(days=30)) & (f["asof"] > a - pd.Timedelta(days=366 * 13))]; w = ((a - tr["asof"]).dt.days / 30.4).values
    X, y, _ = stretch(tr, w); Z, _, i = stretch(te); X, Z = X.drop(columns=list(drop)), Z.drop(columns=list(drop))
    for c in [c for c in CAT if c in X]: u = X[c].astype("category").cat.categories; X[c] = pd.Categorical(X[c], categories=u); Z[c] = pd.Categorical(Z[c], categories=u)
    m = lgb.train(dict(objective="binary", learning_rate=.05, num_leaves=48, min_data_in_leaf=150, feature_fraction=.6, bagging_fraction=.7, bagging_freq=1, lambda_l2=5, cat_smooth=30, min_data_per_group=100, num_threads=3, verbosity=-1, seed=seed), lgb.Dataset(X, y), rounds)
    h = m.predict(Z).reshape(len(te), -1); S = np.cumprod(1 - h, axis=1); C = 1 - S
    o = te[["rin", "edition"]].copy(); cdf = np.c_[np.zeros(len(te)), C]
    for k in (3, 6, 12, 24): o[f"p{k}"] = cdf[:, list(EDGE).index(k)]
    o["med"] = [np.interp(.5, c, EDGE) if c[-1] >= .5 else 24. for c in cdf]; o["ptar"] = [np.interp(min(t, 24), EDGE, c) for t, c in zip(te.tdays, cdf)]; o["mean"] = [np.sum(np.diff(EDGE) * (1 - (c[1:] + c[:-1]) / 2)) for c in cdf]
    return o


def score(d: pd.DataFrame) -> dict:
    """d = rows with forecasts; three questions: out within 12 months, months of error (watched for 24), best list of N for 3 months (N = as many as the agencies say are due)"""
    r = {}; z = d[(d.tdays <= 12) & (d.seenfor >= 12)]
    if len(z): r.update(n12=len(z), came=z.y12.mean(), said=z.p12.mean(), ours=((z.p12 - z.y12) ** 2).mean(), rival=((z.rival12 - z.y12) ** 2).mean(), base=((z.base12 - z.y12) ** 2).mean(), card=((z.card12 - z.y12) ** 2).mean(), agency=(1 - z.y12).mean(), ontime=(z["T"] <= z.tdays + .05).mean())
    z = d[(d.seenfor >= 23.9)]
    if len(z): r.update(n24=len(z), e_ours=(z.med - z.cap).abs().mean(), e_rival=(z.rivalmed - z.cap).abs().mean(), e_base=(z.basemed - z.cap).abs().mean(), e_card=(z.cardmed - z.cap).abs().mean(), e_agency=(z.tdays.clip(upper=24) - z.cap).abs().mean())
    N = a = b = c = 0      # a list of 200 for each edition: the agencies' 200 soonest (ties shared out evenly) against our 200 surest, out within 6 months
    for _, g in d[d.seenfor >= 5.6].groupby("edition"):
        hit = (g["T"] <= 6).values; cut = np.sort(g.target.values)[199]; sure, tie = g.target.values < cut, g.target.values == cut; a += hit[sure].sum() + hit[tie].mean() * (200 - sure.sum()); b += hit[np.argsort(-g.p6.values)[:200]].sum()
        c += hit[np.argsort(-g.card12.values - 1e-6 * (99 - g.tdays.values))[:200]].sum()
        N += 200
    if N: r.update(top_n=N, top_agency=a / N, top_ours=b / N, top_card=c / N)
    N = a = b = 0
    for _, g in d[d.seenfor >= 3].groupby("edition"):
        due = g[g.tdays <= 3.1]; n = len(due); N += n; a += (due["T"] <= 3.1).sum(); b += (g.nlargest(n, "p3")["T"] <= 3.1).sum()
    if N: r.update(list_n=N, list_agency=a / N, list_ours=b / N)
    return r


FIELDS = "document_number type publication_date regulation_id_numbers action title agency_names significant effective_on correction_of".split()
def get(first: str, last: str):
    """months of the Federal Register, 'get 2026-12 2027-03': one request at a time with a pause, because the service refuses more"""
    import time, urllib.parse as P, urllib.request as U
    for m in pd.period_range(first, last, freq="M"):
        for k in ("RULE", "PRORULE"):
            o = []; url = "https://www.federalregister.gov/api/v1/documents.json?" + P.urlencode([("per_page", 1000)] + [("fields[]", x) for x in FIELDS] + [("conditions[type][]", k), ("conditions[publication_date][gte]", str(m.start_time.date())), ("conditions[publication_date][lte]", str(m.end_time.date()))])
            while url:
                j = json.load(U.urlopen(U.Request(url, headers={"User-Agent": "ResearchClient/1.0"}), timeout=60)); o += j.get("results", []); url = j.get("next_page_url"); time.sleep(1.5)
            with gzip.open(D / "fr" / f"{m.year}_{m.month:02d}_{k}.json.gz", "wt", encoding="utf8") as g: json.dump(o, g)
            print(m, k, len(o))
    (D / "printed.parquet").unlink(missing_ok=True)


def settle(day: str, now: str):
    """what became of a sealed list by `now` (run get first): settle 2026-12-23 2027-03-23"""
    j = json.loads((ROOT / f"ledger/world2027/rules_{day}.json").read_text(encoding="utf8")); d = pd.DataFrame(j["list"], columns=["rin", "want", "due", "p3", "p6", "p12", "p24", "card12"]); p = printed(); p = p[p.real & p.kind.isin(["prop", "final"]) & (p.day > day) & (p.day <= now)]; by = {r: list(zip(g.day, g.kind)) for r, g in p.groupby("rin")}
    d["day"] = [min([x for x, k in by.get(r, ()) if k == w or k == "final"], default=pd.NaT) for r, w in zip(d.rin, d.want)]; age = (pd.Timestamp(now) - pd.Timestamp(day)).days / 30.4; T = (d.day - pd.Timestamp(day)).dt.days / 30.4; print(len(d), "rules,", d.day.notna().sum(), "printed so far")
    for m, c in ((3, "p3"), (6, "p6"), (12, "p12"), (24, "p24")):
        if age >= m - .1: y = (T <= m).astype(int); print(m, "months: expected", round(d[c].sum(), 1), "came", y.sum(), "squared error", round(((d[c] - y) ** 2).mean(), 4), *(["card", round(((d.card12 - y) ** 2).mean(), 4), "first 200: ours", y[d.p12.rank(ascending=False, method="first") <= 200].sum(), "card", y[d.card12.rank(ascending=False, method="first") <= 200].sum()] if m == 12 else []))
    return d


def run(k: str = "0", of: str = "3", first: str = "201610"):
    """the exam's forecasts in parts: run 0 3, run 1 3, run 2 3 can go at the same time"""
    f = pd.read_parquet(D / "ready.parquet"); f = f[~f.early].reset_index(drop=True); E = sorted(e for e in f.edition.unique() if e >= first)[int(k)::int(of)]
    pd.concat([forecast(f, e) for e in E]).to_parquet(D / f"exam_p{k}.parquet"); pd.concat([forecast(f, e, drop=DESK) for e in E]).to_parquet(D / f"examnd_p{k}.parquet")


def tables():
    """everything the exam shows -> research/lateness/exam.json"""
    full = pd.read_parquet(D / "ready.parquet"); f = full[~full.early].reset_index(drop=True); f[["card12", "cardmed"]] = cells(f); get = lambda n: pd.concat([pd.read_parquet(p) for p in sorted(glob.glob(str(D / f"{n}_p?.parquet")))]).merge(f, on=["rin", "edition"])
    d = get("exam"); R3 = lambda x: round(float(x), 4); J = dict(made=pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"), main={k: R3(v) for k, v in score(d).items()}, without_review_desk={k: R3(v) for k, v in score(get("examnd")).items() if k in ("ours", "e_ours", "top_ours")})
    x = full[(full.edition >= "201610") & (full.edition <= "202504")]; ok = lambda q, g: ((q["T"] <= q.tdays + g + .05) | q.early)[q.seenfor >= q.tdays + g]; big = x[x.priority.str.contains("ignific") & ~x.priority.str.contains("Nonsig")]
    J["kept_after_extra_months"] = {str(g): [R3(ok(x, g).mean()), int(len(ok(x, g))), R3(ok(big, g).mean())] for g in (0, 3, 6, 12, 24)}
    y = full[(full.seenfor >= 12) & (full.edition <= "202504")]; J["kept_by_year"] = {k: [int(len(q)), R3(ok(q, 0).mean())] for k, q in y.groupby(y.edition.str[:4])}
    z = d[(d.tdays <= 12) & (d.seenfor >= 12)].copy(); z["go"] = (z.p12 - z.y12) ** 2; z["gc"] = (z.card12 - z.y12) ** 2; u = z.groupby("rin").agg(a=("gc", "sum"), b=("go", "sum"), n=("go", "size")); r = np.random.default_rng(1); B = []
    for _ in range(500): q = u.iloc[r.integers(0, len(u), len(u))]; B.append((q.a.sum() - q.b.sum()) / q.n.sum())
    one = z.sample(frac=1, random_state=1).drop_duplicates("rin"); J["gap_to_card"] = dict(gap=R3((z.gc - z.go).mean()), low=R3(np.percentile(B, 2.5)), high=R3(np.percentile(B, 97.5)), rules=len(u), each_rule_once=[len(one), R3(one.go.mean()), R3(one.gc.mean())])
    pres = np.select([z.edition < "201704", z.edition <= "202010", z.edition <= "202410"], ["Obama", "Trump, first term", "Biden"], "Trump, second term"); J["by_president"] = {k: [len(q), R3(q.p12.mean()), R3(q.y12.mean()), R3(q.go.mean()), R3(q.gc.mean())] for k, q in z.groupby(pres)}
    J["said_and_came"] = [[len(q), R3(q.p12.mean()), R3(q.y12.mean())] for _, q in z.groupby(pd.cut(z.p12, np.arange(0, 1.01, .1)))]
    c = x[(x.seenfor >= 12) & ~x.early].copy(); c["slips"] = pd.cut(c.moves, [-1, 0, 1, 2, 4, 99], labels=["0", "1", "2", "3-4", "5+"]).astype(str); c["desk"] = c.desk.map({0: "no", 1: "on it", 2: "cleared"}); J["slips"] = {k: [len(q), R3(q.y12.mean())] for k, q in c.groupby("slips")}; J["review_desk"] = {k: [len(q), R3(q.y12.mean())] for k, q in c.groupby("desk")}
    J["card"] = {f"{w}, {k} moves": [len(q), R3(q.y12.mean())] for (w, k), q in c[c.desk == "no"].groupby(["want", "slips"])}
    z["kept"] = z["T"] <= z.tdays + .05; J["departments"] = {k: [len(q), R3(q.kept.mean()), R3(q.y12.mean()), R3(q.p12.mean())] for k, q in z.groupby("parent_name") if len(q) >= 400}
    e = d[d.seenfor >= 23.9]; h = e[e.cap < 24]; J["months"] = dict(never_in_24=R3((e.cap >= 24).mean()), only_those_that_came=dict(n=len(h), agency=R3((h.tdays.clip(upper=24) - h.cap).abs().mean()), ours=R3((h.med - h.cap).abs().mean()), card=R3((h.cardmed - h.cap).abs().mean())), within_3_months=[R3(((e.tdays.clip(upper=24) - e.cap).abs() <= 3).mean()), R3(((e.med - e.cap).abs() <= 3).mean())])
    (ROOT / "research/lateness/exam.json").write_text(json.dumps(J, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(J)[:6000])


def seal(day: str, second: str = "", edition_: str = "202510"):
    """chances for every rule still open in the newest calendar, as of `day` (the Federal Register files must reach it); never rewritten"""
    globals()["STRICT"] = second == "b"; out = ROOT / f"ledger/world2027/rules_{day}{second}.json"; assert not out.exists(), "already sealed"
    f = later((pd.Timestamp(day) - pd.Timestamp(OUT[edition_])).days, steps(), day); f = f[~f.early].reset_index(drop=True); f[["card12", "cardmed"]] = cells(f)
    o = sum(forecast(f, edition_, seed=k).set_index("rin").drop(columns="edition") for k in range(5)) / 5; d = o.reset_index().merge(f[f.edition == edition_], on="rin").sort_values("p12", ascending=False)
    rows = [[r.rin, r.want, f"{int(r.target) // 12}-{int(r.target) % 12 + 1:02d}", round(r.p3, 3), round(r.p6, 3), round(r.p12, 3), round(r.p24, 3), round(r.card12, 3)] for r in d.itertuples()]
    j = dict(made=pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"), asof=day, what="US federal rules open in the calendar of July 3, 2026 with a month promised and not printed yet: chance that the promised step (proposal or final rule), or a later one, is in the Federal Register within 3, 6, 12 and 24 months of the day above. Umbrella numbers with more than 4 prints in 3 years left out.",
             columns=["rule number", "step", "month promised", "3 months", "6 months", "12 months", "24 months", "simple card, 12 months"], rules=len(rows), expected={k: round(float(d[k].sum()), 1) for k in ("p3", "p6", "p12", "p24")},
             note="In 24 earlier calendars looked at half a year on, the total was off by 3.5 points on average and 11.6 at worst. The first six months of this calendar came in below the forecast (19.5% against 25.7%), so the total is more likely to be too high than too low. Correcting for that did not help in the past, so the chances are left as they are.",
             claims=["1. squared error of the 12-month chances below the card's", "2. of our 200 surest for 12 months, more come than of the card's 200 surest", "3. between 24% and 40% of all come within 12 months"], list=rows)
    if second: j["note"] = "Second version, made the same day. The first (same name without b) used the method of the exam, which also counts a White House review of an earlier step, for example of the proposal when the final rule is due. Here only a review of the step that is due counts, and only until something is printed. On 24 calendars from 2013 to 2024, looked at half a year on, the squared error went from 0.1621 to 0.1615. Both lists stay and both will be scored. " + j["note"]
    b = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); out.write_bytes(b); h = hashlib.sha256(b).hexdigest(); print(out.name, len(rows), j["expected"], h); return h


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
