"""F461: lines of the federal land list (PILT) that double and stay doubled, and what the second half paid.
python -m augur.piltdouble      (needs `python -m augur.pilt get` first)"""
import glob, html, os, re, sys
import pandas as pd
RAW = "AUGUR_DATA/pilt/raw/"
AG = "BLM FS BOR NPS COE ARMY FWS URC OTHER".split()

def rows(f):
    s = open(f, encoding="utf8", errors="replace").read()
    for tr in re.split(r"(?i)<tr", s):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() for x in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", tr)]
        if len(c) >= 3: yield c

def num(x): return int(re.sub(r"[^\d-]", "", x) or 0)

def lines():
    R = []
    for f in glob.glob(RAW + "agency_*.htm"):
        _, y, s = os.path.basename(f)[:-4].split("_")
        for c in rows(f):
            if len(c) >= 11 and re.fullmatch(r"[\d,]+", c[1] or "x") and c[0].upper() != "TOTAL":
                R += [(int(y), s, re.sub(r" CTY$", " COUNTY", c[0].upper()), a, num(v)) for a, v in zip(AG, c[1:10])]
    return pd.DataFrame(R, columns="y st name ag ac".split()).pivot_table(index=["st", "name", "ag"], columns="y", values="ac", aggfunc="sum")

def paid(st, name, y):
    for c in rows(f"{RAW}county_{y}_{st}.htm"):
        if c[0].upper().startswith(name[:12]) and re.fullmatch(r"[\d,]+", c[-1]): return num(c[-2]), num(c[-1])   # 2015 has two part payments, then the sum
    return None, None

def steps(w, lo=2.0, tol=.003, size=200):
    """years in which a line goes to `lo` times its size (up) or back (down)"""
    S = []
    ys = list(w.columns)
    for k, r in w.iterrows():
        v = [0 if x != x else x for x in r]
        for i in range(1, len(ys)):
            a, b = v[i - 1], v[i]
            if min(a, b) > 0 and max(a, b) >= size:
                for d, q in (("up", b / a), ("down", a / b)):
                    if abs(q / lo - 1) <= tol: S.append((*k, ys[i], d, int(a), int(b), int(v[-1])))
    return pd.DataFrame(S, columns="st name ag y dir before after now".split())

def doubled(w, st, name, first, base):
    """years from the doubling on in which the line is still at least 1.5 times the old size"""
    r = w.loc[(st, name, "COE")]; out = []
    for y in range(first, int(w.columns[-1]) + 1):
        if r[y] < 1.5 * base: break
        p, ac = paid(st, name, y); ex = r[y] - base
        out.append((st, name, y, int(r[y]), int(ex), ac, p, None if p is None or not ac else p * ex / ac))
    return out

def main():
    w = lines(); print("years", w.columns.min(), w.columns.max())
    print("states a year", {y: w[y].dropna().index.get_level_values("st").nunique() for y in w.columns})
    s = steps(w); up = s[(s.ag == "COE") & (s.dir == "up") & (s.y >= 2010)]   # payments by county are loaded from 2010 on
    print(s.sort_values(["ag", "y"]).to_string())
    for q in (1.5, 3.0):
        t = steps(w, q); print("control", q, len(t), t.ag.value_counts().to_dict())
    n = (w.max(axis=1) >= 200).groupby("ag").sum(); print("lines of 200 acres and more", n.to_dict())
    R = [r for _, u in up.iterrows() for r in doubled(w, u.st, u["name"], u.y, u.before)]
    R = pd.DataFrame(R, columns="st name y acres extra total_ac paid share".split()); R.to_csv("AUGUR_DATA/pilt/doubled.csv", index=False)
    print(R.groupby(["st", "name"]).agg(years=("y", "size"), first=("y", "min"), last=("y", "max"), extra=("extra", "last"), share=("share", "sum"), nopay=("share", lambda x: int(x.isna().sum()))).to_string())
    print(R.groupby("y").agg(n=("name", "size"), extra=("extra", "sum"), share=("share", "sum")).round(0).to_string(), "\nall", round(R.share.sum()))

if __name__ == "__main__": main()
