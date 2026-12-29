"""F490: nonprofits one missed form away from losing their exemption. Rules: research/nporisk/PLAN.md. python -m augur.nporisk count"""
import collections, csv, datetime as dt, gzip, json, sys, zipfile
O = "AUGUR_DATA/npo/"; T0 = dt.date(2025, 12, 1); T1 = dt.date(2026, 12, 7); REV = dt.date(2026, 12, 8); ACT = dt.date(2010, 5, 1)

def due(y, m, k):
    """15th day of the fifth month after a tax year ending in month m of year y+k"""
    n = (y + k) * 12 + (m - 1) + 5; return dt.date(n // 12, n % 12 + 1, 15)

def last(tp, acct, ruling):
    """(year, month) of the latest tax year on file; a group without any counts from the tax year of its ruling"""
    tp = (tp or "").strip(); a = int(acct or 0) or 12
    if len(tp) == 6 and tp.isdigit() and int(tp) > 190000 and 1 <= int(tp[4:]) <= 12: return int(tp[:4]), int(tp[4:]), True
    r = (ruling or "").strip()
    if len(r) == 6 and r.isdigit() and 1 <= int(r[4:]) <= 12: y, m = int(r[:4]), int(r[4:]); return (y if m <= a else y + 1) - 1, a, False

def must(x): return x["FILING_REQ_CD"].zfill(2) in ("01", "02") or x["PF_FILING_REQ_CD"].strip() == "1"

def cls(L, T):
    d2, d3 = due(L[0], L[1], 2), due(L[0], L[1], 3)
    if d2 >= T: return "ok" if due(L[0], L[1], 1) >= T else "one", d3
    if d3 < T: return "past", d3
    return ("sure" if (T - d2).days > 213 else "likely"), d3

def revoked():
    out = {}; Z = zipfile.ZipFile(O + "rev.zip")
    with Z.open(Z.namelist()[0]) as h:
        for l in h:
            x = l.decode("latin-1").strip().split("|")
            if len(x) >= 11 and x[9][-4:].isdigit(): out.setdefault(x[0], []).append((dt.datetime.strptime(x[9], "%d-%b-%Y").date(), x[11] if len(x) > 11 else ""))
    return out

def notices():
    """latest 990-N per group: end of the tax year"""
    out = {}; Z = zipfile.ZipFile(O + "post.zip")
    with Z.open(Z.namelist()[0]) as h:
        for l in h:
            x = l.split(b"|", 8)
            if len(x) > 7 and len(x[6]) == 10: out[x[0].decode()] = (int(x[6][6:]), int(x[6][:2]))
    return out

def rows(n):
    with gzip.open(O + n + ".csv.gz", "rt", encoding="utf8", newline="") as h: yield from csv.DictReader(h)

def count():
    R = revoked(); N = notices(); res = {}
    hit = {k: v for k, v in ((e, [d for d, _ in v if T0 <= d <= REV - dt.timedelta(122)]) for e, v in R.items()) if v}
    # the past
    t = collections.defaultdict(collections.Counter); seen = {}
    for x in rows("old2025_12"):
        e = x["EIN"].zfill(9)
        if not must(x):
            if e in hit: seen[e] = (x["STATE"], "needn't file")
            continue
        L = last(x["TAX_PERIOD"], x["ACCT_PD"], x["RULING"])
        if not L: continue
        c, d3 = cls(L, T0); c += "" if L[2] else " (never)"; w = T0 <= d3 <= REV - dt.timedelta(122)
        if e in hit: seen[e] = (x["STATE"], c)
        for s in ("US",) + (("CT",) if x["STATE"] == "CT" else ()): t[s, c, w][e in hit] += 1
    for k in sorted(t): print("test", k, dict(t[k]), "revoked %.1f%%" % (100 * t[k][True] / sum(t[k].values())))
    for s in ("US", "CT"): r = collections.Counter(c for z, c in seen.values() if s in ("US", z)); print("revoked groups that were on the old list,", s, sum(r.values()), r.most_common())
    print("revoked in the window", len(hit), "not on the old list", len(hit) - len(seen))
    # today
    n = collections.defaultdict(collections.Counter); D = collections.Counter(); better = 0; ct = []
    for x in rows("now"):
        n[x["STATE"] == "CT"]["all"] += 1
        if not must(x): n[x["STATE"] == "CT"]["needn't file"] += 1; continue
        e = x["EIN"].zfill(9); L = last(x["TAX_PERIOD"], x["ACCT_PD"], x["RULING"])
        if not L: n[x["STATE"] == "CT"]["no date"] += 1; continue
        q = N.get(e)
        if q and q > L[:2]: L = (*q, True); better += 1
        c, d3 = cls(L, T1); c += "" if L[2] else " (never)"; n[x["STATE"] == "CT"][c] += 1
        if c.split()[0] in ("sure", "likely"):
            small = float(x["INCOME_AMT"] or 0) <= 50000 and x["PF_FILING_REQ_CD"].strip() != "1"; D[x["STATE"] == "CT", c, small] += 1
            if x["STATE"] == "CT": ct.append((e, c, str(d3), L[0], L[1], int(float(x["INCOME_AMT"] or 0)), int(float(x["ASSET_AMT"] or 0)), x["SUBSECTION"], x["FOUNDATION"], small))
    print("990-N newer than the list:", better); print("rest", dict(n[False])); print("CT", dict(n[True])); print({str(k): v for k, v in sorted(D.items())}); print("CT due dates", collections.Counter(r[2] for r in ct).most_common(8))
    json.dump(ct, open(O + "ct_risk.json", "w")); print("CT list", len(ct))

if __name__ == "__main__": count()
