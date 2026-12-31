"""F683, finding 201. Two New York State sites that put some counties' foster care numbers beside the wrong county.
python -m augur.nyfoster [folder for the saved pages]   -> research/nyfoster/count.json
Reads the table hfc5-3hsu from data.ny.gov and the three foster care topics of the Kids' Well-being Indicators site, one page a second."""
import itertools, json, re, sys, time, urllib.request
from pathlib import Path
import numpy as np, pandas as pd

SITE = "https://www.nyskwic.org/get_data/indicator_profile.cfm"
TOPIC = {"91": "admissions", "96": "discharges", "51": "children_in_care"}
ABUSE = "107"                                                          # children in indicated reports of abuse or maltreatment, number and rate per 1,000
PAIRS = [(2000, 2004), (2005, 2006), (2007, 2008), (2009, 2010), (2011, 2012), (2013, 2014), (2015, 2016), (2016, 2017), (2017, 2018), (2019, 2020), (2021, 2022), (2022, 2023)]
SIX = ["ST. LAWRENCE", "SARATOGA", "SCHENECTADY", "SCHOHARIE", "SCHUYLER", "SENECA"]
M = "ST. REGIS MOHAWK"


def rule(names):
    """beside each name (plain alphabet) the place whose numbers stand there (list with St. filed as Saint)"""
    return dict(zip(sorted(names), sorted(names, key=lambda x: x.replace("ST. ", "SAINT ").replace("SAINT ", "SAINT!"))))


def page(topic, a, b, folder, rates=False):
    f = folder / f"{topic}_{a}_{b}.html"
    if not f.exists():
        u = f"{SITE}?subIndicatorID={topic}&indYear1={a}&indYear2={b}"
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()); time.sleep(1)
    h = f.read_text(encoding="utf8", errors="replace"); years = [int(v) for v in re.findall(r'<option value="(\d{4})" selected', h)][:2]; out = {}
    if len(years) != 2: return out                                   # the site doesn't have one of the two years
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", h, flags=re.S):
        c = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", x)).strip() for x in re.findall(r"<td[^>]*>(.*?)(?=<td|</td>|$)", tr, flags=re.S)]
        if len(c) >= 5 and c[0].endswith(" County"):
            for k, y in enumerate(years):
                v = pd.to_numeric(c[1 + 2 * k].replace("*", "").replace(",", "").strip(), errors="coerce")
                if v == v: out[(TOPIC.get(topic, topic), y, c[0][:-7].upper())] = (int(v), pd.to_numeric(c[2 + 2 * k].replace("*", "").strip(), errors="coerce")) if rates else int(v)
    return out


def main(folder):
    folder.mkdir(parents=True, exist_ok=True); o = pd.read_csv("https://data.ny.gov/resource/hfc5-3hsu.csv?$limit=100000"); o["county"] = o.county.str.upper().str.strip(); W = {}
    for t in TOPIC:
        for a, b in PAIRS: W.update(page(t, a, b, folder))
    w = pd.Series(W); w.index.names = ["what", "year", "county"]; O = o.set_index(["year", "county"]); R = dict(rows_open_table=len(o), numbers_other_site=len(w))
    ag = []
    for (what, y), s in w.groupby(level=[0, 1]):
        s = s.droplevel([0, 1]); j = [c for c in s.index if (y, c) in O.index]; t = O.loc[y][what].reindex(j); d = (s[j] - t).abs(); ag.append(dict(what=what, year=int(y), compared=len(j), differ=int((d > 0).sum()), largest_gap=int(d.max()), over_15={c: [int(t[c]), int(s[c])] for c in j if d[c] > 15} if (d > 15).sum() < 9 else int((d > 15).sum())))
    R["open_table_against_other_site"] = ag
    seven, six, N6 = rule(SIX + [M]), rule(SIX), sorted(SIX); R["rule_2016"] = seven; R["rule_2015"] = six
    x = {what: [sum(int(O.loc[(2016, n)][what]) == w[(what, 2016, r)] for n, r in seven.items() if r in SIX), sum(int(O.loc[(2016, n)][what]) == w[(what, 2016, n)] for n in SIX)] for what in TOPIC.values()}
    R["open_table_2016_equal_after_and_before_moving"] = x
    fix = O.discharges[2015].copy(); fix[["ST. LAWRENCE", M]] = fix[[M, "ST. LAWRENCE"]].values
    R["other_site_2015_equal_after_and_before_moving"] = {w_: [sum(w[(w_, 2015, n)] == v[r] for n, r in six.items()), sum(w[(w_, 2015, n)] == v[n] for n in SIX)] for w_, v in (("admissions", O.admissions[2015]), ("discharges", fix))}
    A = pd.DataFrame({k: O[k][2016] for k in TOPIC.values()}); N = sorted(SIX + [M]); hit = [sum(int(A.loc[n, k]) == w[(k, 2016, r)] for n, r in zip(N, p) if r != M for k in A) for p in itertools.permutations(N)]
    R["all_orders_2016"] = dict(orders=len(hit), numbers_equal_best=int(max(hit)), orders_with_the_best=int(np.sum(np.array(hit) == max(hit))), second=int(sorted(set(hit))[-2]))
    bal = []
    for c in SIX + [M]:
        P = lambda y, k, q: float(O.loc[(y, q)][k]); inv = {r: n for n, r in seven.items()}
        bal.append(dict(county=c, as_shown=round(P(2015, "children_in_care", c) + P(2016, "admissions", c) - P(2016, "discharges", c) - P(2016, "children_in_care", c)), moved_back=round(P(2015, "children_in_care", c) + P(2016, "admissions", inv[c]) - P(2016, "discharges", inv[c]) - P(2016, "children_in_care", inv[c]))))
    R["balance_2016"] = bal
    R["discharges_2015"] = {c: dict(in_care_2014=int(O.loc[(2014, c)].children_in_care), admissions=int(O.loc[(2015, c)].admissions), discharges=int(O.loc[(2015, c)].discharges), in_care_2015=int(O.loc[(2015, c)].children_in_care)) for c in ("ST. LAWRENCE", M)}
    code = [c.replace("ST. ", "SAINT ").replace("SAINT ", "SAINT!") for c in w["admissions"][2005].index]; C = [c.replace("SAINT!", "ST. ") for c in sorted(code)]; i = C.index("HAMILTON"); a5, w5 = O.admissions[2005], w["admissions"][2005]
    q = [(n, int(a5[n]), int(w5[r])) for n, r in zip(C[i:-1], C[i + 1:])]; R["admissions_2005"] = dict(from_hamilton=len(q), equal_to_the_next_county=sum(a == b for _, a, b in q), within_4_of_the_next=sum(abs(a - b) <= 4 for _, a, b in q), equal_to_their_own=sum(int(a5[n]) == w5[n] for n, _, _ in q), before_hamilton_within_3=[sum(abs(a5[c] - w5[c]) <= 3 for c in C[:i]), i], examples={c: [int(a5[c]), int(w5[c])] for c in ("MONROE", "MADISON", "WESTCHESTER", "HAMILTON")}, open_table_new_york_city=int(a5["NEW YORK CITY"]), open_table_mohawk=int(a5[M]), last=[C[-1], int(a5[C[-1]])], column_sum=int(a5.sum()), the_37_plus_the_first_ones_plus_1=int(sum(a5[c] for c in C[:i]) + sum(a for _, a, _ in q) + a5[C[-1]] + 1))
    sv = [c for c in o.columns if "served" in c]
    for k in sv[:1]:
        n17 = O.children_in_care[2017] + O.discharges[2017]; s16 = O[k][2016]; oth = [c for c in s16.index if c not in seven]; R["children_served_2016"] = dict(column=k, others_equal_to_2017=[int(sum(s16[c] == n17[c] for c in oth)), len(oth)], seven_after_moving=[int(sum(s16[n] == n17[r] for n, r in seven.items())), 7], how_the_other_years_are_built=[int(sum(O[k][2018][c] == O.children_in_care[2018][c] + O.discharges[2018][c] for c in O[k][2018].index)), len(O[k][2018])])
    B = {}
    for a, b in [(2013, 2014), (2015, 2016), (2017, 2018)]: B.update(page(ABUSE, a, b, folder, rates=True))
    B = pd.DataFrame({k[1:]: v for k, v in B.items()}, index=["number", "rate"]).T; num = B.number.unstack(0); young = (1000 * B.number / B.rate).unstack(0); ok = [2013, 2014, 2017, 2018]; mid, pop = num[ok].median(axis=1), young[ok].median(axis=1); L = {}
    for y in (2015, 2016):
        D = np.abs(np.log(num.loc[N6, y].values[:, None] / mid[N6].values[None, :])); order = [N6.index(six[n]) for n in N6]; al = {q: sum(D[i, q[i]] for i in range(6)) for q in itertools.permutations(range(6))}
        L[y] = dict(shown=num.loc[N6, y].astype(int).to_dict(), usual=mid[N6].astype(int).to_dict(), usual_of_the_county_the_rule_names={n: int(mid[six[n]]) for n in N6}, young_people_by_number_and_rate=young.loc[N6, y].round(-2).astype(int).to_dict(), young_people_other_years=pop[N6].round(-2).astype(int).to_dict(), average_distance_as_shown=round(al[tuple(range(6))] / 6, 3), after_moving=round(al[tuple(order)] / 6, 3), place_of_the_rule_among_720=1 + sum(v < al[tuple(order)] - 1e-9 for v in al.values()))
    R["children_in_abuse_reports_other_site"] = L
    p = Path("research/nyfoster"); p.mkdir(parents=True, exist_ok=True); (p / "count.json").write_text(json.dumps(R, indent=1, default=lambda v: v.item()), encoding="utf8"); print(json.dumps({k: v for k, v in R.items() if k != "open_table_against_other_site"}, indent=None, default=lambda v: v.item())); print([(z["what"][:4], z["year"], z["differ"], z["largest_gap"]) for z in ag])


if __name__ == "__main__": main(Path(sys.argv[1] if len(sys.argv) > 1 else "nyfoster_pages"))
