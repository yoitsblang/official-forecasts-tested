"""F528: police grant money (JAG) set aside by name, and what was awarded. Rules: research/jagmoney/PLAN.md
python -m augur.jagmoney table   (after `lists` was run with a Python that has pymupdf)"""
import glob, json, re, sys
D = "AUGUR_DATA/jag/"


def lists():
    import pymupdf
    out, bad = [], []
    for f in sorted(glob.glob(D + "pdf/2*.pdf")):
        f = f.replace("\\", "/"); y = int(f.split("/")[-1][:4]); m = re.search(r"-([A-Za-z]{2})\.pdf$", f)
        if not m or "state-alloc" in f or "state-local" in f: continue
        st = m[1].upper(); pend = []; ents = []; total = None; W = []
        for pn, p in enumerate(pymupdf.open(f)): W += [(pn, w[0], (w[1] + w[3]) / 2, w[2], w[4]) for w in p.get_text("words")]
        TYPE = r"County|Municipal|Township|Tribal|City|Borough|Parish|Special|District|Village|Sheriff|Police|Consolidated|Unified|Department"
        marks = [w for w in W if re.fullmatch(TYPE, w[4]) and any(v[0] == w[0] and abs(v[2] - w[2]) < 5 and v[1] > w[1] and re.fullmatch(r"\*|\$[\d,]+(\.00)?", v[4]) for v in W)]
        marks = [w for w in marks if not any(v[0] == w[0] and abs(v[2] - w[2]) < 5 and v[1] > w[1] for v in marks)]
        if not marks: bad.append((y, st, "no rows"))
        for pn, x, ym, _, _ in sorted(marks, key=lambda w: (w[0], w[2])):
            row = sorted([w for w in W if w[0] == pn and abs(w[2] - ym) < 5.5 and w[4] != st], key=lambda w: w[1]); t = [w[4] for w in row]
            typ = next((i for i in range(len(t) - 1, -1, -1) if re.fullmatch(r"County|Municipal|Township|Tribal|City|Borough|Parish|Special|District|Village|Sheriff|Police|Consolidated|Unified|Department", t[i]) and i > 0), None)
            if typ is None: bad.append((y, st, " ".join(t)[:80])); continue
            name = " ".join(t[:typ]); money = [int(re.sub(r"\D", "", v.replace(".00", ""))) for v in t[typ + 1:] if re.fullmatch(r"\$?[\d,]+(\.00)?", v) and re.search(r"\d", v)]; star = "*" in "".join(t[typ + 1:]); own = 0 if star else (money[0] if money else None); joint = money[-1] if len(money) == (1 if star else 2) else None
            pend.append((name, t[typ], own))
            if joint is not None:
                k = 0; s = 0
                for j in range(len(pend) - 1, -1, -1):
                    s += pend[j][2] or 0
                    if s == joint: k = j; break
                else: bad.append((y, st, "sum", pend, joint)); k = 0
                while k > 0 and pend[k - 1][2] == 0: k -= 1
                ents += [dict(y=y, st=st, names=[(n, g, a)], amount=a) for n, g, a in pend[:k]]; ents.append(dict(y=y, st=st, names=pend[k:], amount=joint)); pend = []
        ents += [dict(y=y, st=st, names=[(n, g, a)], amount=a) for n, g, a in pend]
        txt = " ".join(w[4] for w in W); m = re.findall(r"[Ll]ocal [Tt]otal:?\s*\$?([\d,]+)", txt); total = int(m[-1].replace(",", "")) if m else None; s = sum(e["amount"] or 0 for e in ents)
        if total != s: bad.append((y, st, "TOTAL", total, s))
        out += ents
    json.dump(out, open(D + "lists.json", "w")); print("entries", len(out), "places", sum(len(e["names"]) for e in out)); [print(b) for b in bad[:60]]; print("odd", len(bad))


STATE = dict(AL="ALABAMA", AK="ALASKA", AZ="ARIZONA", AR="ARKANSAS", CA="CALIFORNIA", CO="COLORADO", CT="CONNECTICUT", DE="DELAWARE", FL="FLORIDA", GA="GEORGIA", HI="HAWAII", ID="IDAHO", IL="ILLINOIS", IN="INDIANA", IA="IOWA", KS="KANSAS", KY="KENTUCKY", LA="LOUISIANA", ME="MAINE", MD="MARYLAND", MA="MASSACHUSETTS", MI="MICHIGAN", MN="MINNESOTA", MS="MISSISSIPPI", MO="MISSOURI", MT="MONTANA", NE="NEBRASKA", NV="NEVADA", NH="NEW HAMPSHIRE", NJ="NEW JERSEY", NM="NEW MEXICO", NY="NEW YORK", NC="NORTH CAROLINA", ND="NORTH DAKOTA", OH="OHIO", OK="OKLAHOMA", OR="OREGON", PA="PENNSYLVANIA", RI="RHODE ISLAND", SC="SOUTH CAROLINA", SD="SOUTH DAKOTA", TN="TENNESSEE", TX="TEXAS", UT="UTAH", VT="VERMONT", VA="VIRGINIA", WA="WASHINGTON", WV="WEST VIRGINIA", WI="WISCONSIN", WY="WYOMING", PR="PUERTO RICO", DC="DISTRICT OF COLUMBIA")
DROP = set("THE OF CITY TOWN TOWNSHIP TWP VILLAGE BOROUGH MUNICIPALITY MUNICIPAL INC INCORPORATED CORPORATION CORP POLICE DEPARTMENT DEPT PD DIVISION HALL CHARTER GOVERNMENT GOVT COUNTY COUNTYWIDE CO PARISH SHERIFF SHERIFFS SHERIFF'S OFFICE COMMISSION COMMISSIONERS COMMISSIONER BOARD CONSOLIDATED UNIFIED METRO METROPOLITAN TREASURER FISCAL COURT AND FINANCE OFFICES COUNCIL SUPERVISORS TREASURERS AUDITOR AUDITORS PUBLIC SAFETY LAW ENFORCEMENT EXECUTIVE GENERAL FUND URBAN LOCAL".split())


def key(n, st):
    n = re.sub(r"[^A-Z' ]", " ", n.upper().replace("-", " ").replace(".", "")).replace("'", ""); county = bool(re.search(r"\b(COUNTY|PARISH|SHERIFFS?)\b", n)); t = [w for w in n.split() if w not in DROP]
    full = " ".join(t).replace("SAINT ", "ST ").replace("FORT ", "FT ").replace("MOUNT ", "MT "); s = STATE.get(st, "")
    if full not in (s, "") and full.endswith(" " + s): full = full[:-len(s) - 1]
    if full.endswith(" " + st) and len(full) > 3: full = full[:-3]
    return full.replace(" ", ""), county


ALIAS = {("MA", "MARLBOROUGH"): "MARLBORO", ("MT", "BUTTESILVERBOW"): "BUTTESILVERBOW"}
NAMES = {("MA", 14314): "WEST SPRINGFIELD TOWN", ("KY", 653561): "LOUISVILLE", ("KY", 847059): "LOUISVILLE", ("KY", 785870): "LOUISVILLE", ("GA", 47756): "AUGUSTARICHMOND COUNTY", ("GA", 52106): "AUGUSTARICHMOND COUNTY", ("GA", 56630): "ATHENS"}


def counties():
    """place name -> set of counties, per state (Census 2020 places and county subdivisions)"""
    C = {}
    for f, k in (("pbc.txt", "PLACENAME"), ("cousub.txt", "COUSUBNAME")):
        rows = [l.rstrip("\n").split("|") for l in open(D + f, encoding="latin1")]; h = rows[0]; a, b, c = h.index("STATE"), h.index("COUNTYNAME"), h.index(k)
        for r in rows[1:]:
            nm = re.sub(r" (city|town|village|borough|township|CDP|municipality|charter township|city and borough|plantation|CCD|district)$", "", r[c]); C.setdefault((r[a], key(nm, r[a])[0]), set()).add(key(r[b], r[a])[0])
    return C


def awards():
    A = []
    for f in glob.glob(D + "aw_*.json"):
        st = f[-7:-5]
        for x in json.load(open(f)).values():
            m = re.match(r"15PBJA(\d\d)[A-Z]{2}\d+(\w{4})$", x["Award ID"].replace("-", ""))
            if m and m[2].startswith("JAGX"): A.append(dict(st=st, y=2000 + int(m[1]), who=x["Recipient Name"], amt=x["Award Amount"], first=x["Base Obligation Date"], id=x["Award ID"], used=0))
    return A


def table(show="CT"):
    import itertools
    import pandas as pd
    L = json.load(open(D + "lists.json")); A = awards(); by = {}
    if not any(e["y"] == 2022 and e["st"] == "VT" for e in L): L += [dict(y=2022, st="VT", names=[[n, "Municipal", a]], amount=a) for n, a in (("BENNINGTON TOWN", 15880), ("BURLINGTON CITY", 50092), ("ST ALBANS CITY", 15647), ("NEWPORT CITY", 10392), ("RUTLAND CITY", 21835), ("BARRE CITY", 22886), ("BRATTLEBORO TOWN", 15530), ("HARTFORD TOWN", 12027))]
    for a in A: by.setdefault((a["st"], a["y"]), []).append(a)
    flat = lambda t: re.sub(r"[^A-Z]", "", t.upper().replace("SAINT ", "ST ").replace("FORT ", "FT ").replace("MOUNT ", "MT "))
    def take(e, h, how): h["used"] = 1; e["how"], e["got"], e["who"], e["id"] = how, h["amt"], h["who"], h["id"]
    for e in L:
        if (e["st"], e["amount"]) in NAMES: e["names"][-1][0] = NAMES[e["st"], e["amount"]]
        e["how"] = ""; e["k"] = [key(n + (" COUNTY" if g == "County" and "COUNTY" not in n else ""), e["st"]) for n, g, a in e["names"]]; e["k"] = [(ALIAS.get((e["st"], a), a), b) for a, b in e["k"]]
    free = lambda e: [a for a in by.get((e["st"], e["y"]), []) if not a["used"]]
    named = lambda e, a: key(a["who"], a["st"]) in e["k"] or any(len(k) > 3 and k in flat(a["who"]) for k, c in e["k"])
    for step in (0, 1, -1):   # the exact amount first, also under the number of the year after or before
        for e in sorted(L, key=lambda e: -e["amount"]):
            if e["how"]: continue
            hit = [a for a in by.get((e["st"], e["y"] + step), []) if not a["used"] and abs(a["amt"] - e["amount"]) < 1.5 and named(e, a)]
            if hit: take(e, hit[0], "exact" if step == 0 else "exact, number of another year")
    who = {}   # one award for two or three years' money of the same place (found by the second counter)
    for e in L:
        if not e["how"]:
            for k in set(e["k"]): who.setdefault((e["st"], k), []).append(e)
    for (st, k), es in who.items():
        for a in [a for y in range(2021, 2027) for a in by.get((st, y), []) if not a["used"]]:
            es2 = [e for e in es if not e["how"]]
            if key(a["who"], st) != k and not (len(k[0]) > 3 and k[0] in flat(a["who"]) and k[1] == key(a["who"], st)[1]): continue
            z = [z for n in (2, 3) for z in itertools.combinations(es2, n) if len({e["y"] for e in z}) == n and abs(sum(e["amount"] for e in z) - a["amt"]) < 2]
            if z:
                for e in z[0]: take(e, a, "one award for several years"); e["got"] = e["amount"]
            else:
                z = [e for e in es2 if abs(e["amount"] - a["amt"]) < 1.5 and 0 <= a["y"] - e["y"] <= 2]
                if z: take(e := z[0], a, "exact, number of another year")
    for how, test in (("name", lambda e, a: a["amt"] <= e["amount"] * 1.02 + 1 and key(a["who"], a["st"]) in e["k"]),
                      ("amount", lambda e, a: abs(a["amt"] - e["amount"]) < 1.5 and not re.search("STATE|COMMISSION ON|DEPARTMENT OF|OFFICE OF", a["who"])),
                      ("name inside", lambda e, a: .3 * e["amount"] <= a["amt"] <= e["amount"] * 1.02 + 1 and any(len(k) > 3 and k in flat(a["who"]) for k, c in e["k"])),
                      ("larger award", lambda e, a: not re.search(r"STATE OF|COMMISSION|DEPARTMENT OF|OFFICE OF|CRIMINAL JUSTICE", a["who"]) and a["amt"] > e["amount"] and (key(a["who"], a["st"]) in e["k"] or any(len(k) > 4 and k in flat(a["who"]) for k, c in e["k"])))):
        for e in sorted(L, key=lambda e: -e["amount"]):
            if e["how"]: continue
            hit = [a for a in free(e) if test(e, a)]
            if hit and (how != "amount" or len(hit) == 1): take(e, max(hit, key=lambda a: a["amt"]) if how != "larger award" else min(hit, key=lambda a: a["amt"]), how)
    C = counties(); where = lambda e: set().union(*[({k} if c else C.get((e["st"], k), set())) for k, c in e["k"]]); pooled = 0
    for e in sorted(L, key=lambda e: -e["amount"]):
        if e["how"] != "larger award": continue
        over = e["got"] - e["amount"]; w = where(e); c = [x for x in L if x["st"] == e["st"] and x["y"] == e["y"] and not x["how"] and x["amount"] <= over + 1 and where(x) & w]; done = False
        for n in range(1, min(len(c), 12) + 1):
            for z in itertools.combinations(c, n):
                if abs(sum(x["amount"] for x in z) - over) < 1.5 * n + 1:
                    for x in z: x["how"], x["got"], x["who"], x["id"] = "in a shared award", x["amount"], e["who"], e["id"]
                    e["got"] = e["amount"]; done = True; break
            if done: break
        if not done: print("extra not explained", e["y"], e["st"], e["names"][-1][0], e["amount"], e["got"], e["who"], "| free in the county:", [(x["names"][-1][0], x["amount"]) for x in c][:8]); e["got"] = min(e["got"], e["amount"])
    d = pd.DataFrame([dict(y=e["y"], st=e["st"], place=" + ".join(n for n, g, a in e["names"]), kind=e["names"][-1][1], n=len(e["names"]), listed=e["amount"], how=e["how"], got=e.get("got", 0), who=e.get("who", ""), id=e.get("id", "")) for e in L]); d.to_pickle(D + "table.pkl")
    u = pd.DataFrame([a for a in A if not a["used"]]); u.to_pickle(D + "unused.pkl"); d["none"] = d.how == ""; d["left"] = d.listed.where(d.none, 0); d["back"] = (d.listed - d.got).where(~d.none, 0)
    print(d.groupby("y").agg(entries=("none", "size"), none=("none", "sum"), listed=("listed", "sum"), left=("left", "sum"), back=("back", "sum"))); print(d.how.value_counts().to_dict()); print("unused awards", len(u)); print(d[(d.st == show) & d.none].drop(columns=["id", "who", "how", "got"]).to_string())
    return d


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
