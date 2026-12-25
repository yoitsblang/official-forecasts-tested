"""F321: how long until a film in theaters can be watched at home? Plan: research/filmhome/PLAN.md
python -m augur.filmhome get      monthly lists of digital releases and each film's page (dvdsreleasedates.com, one page every two seconds). Goes on where it stopped"""
import gzip, re, subprocess, sys, time
from pathlib import Path
from .paths import DATA

D = DATA / "filmhome"; S = "https://www.dvdsreleasedates.com"; UA = "Mozilla/5.0 (compatible; research-script)"; M = "january february march april may june july august september october november december".split()


def page(path, f, fresh=False):
    if f.exists() and not fresh: return gzip.decompress(f.read_bytes()).decode("utf8", "replace")
    for k in range(3):
        time.sleep(2 + 30 * k); r = subprocess.run(["curl", "-s", "-L", "-f", "-m", "40", "-A", UA, S + path], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 5000: f.write_bytes(gzip.compress(r.stdout)); return r.stdout.decode("utf8", "replace")
    print("no answer", path, flush=True); return ""


def get(first="2018-01"):
    (D / "films").mkdir(parents=True, exist_ok=True); (D / "months").mkdir(exist_ok=True); films = {}
    for y in range(2026, int(first[:4]) - 1, -1):
        for m in range(12, 0, -1):
            t = page(f"/digital-releases/{y}/{m}/digital-hd-releases-{M[m - 1]}-{y}", D / f"months/{y}-{m:02d}.gz")
            if f"New Digital Releases {M[m - 1].capitalize()} {y}" not in t: print("no list for", y, m, flush=True); continue
            main = t.split("Follow DVDs Release")[0]; films.update({a: (b, f"{y}-{m:02d}") for a, b in re.findall(r"href=['\"]/movies/(\d+)/([^'\"]+)", main) if a not in films})
    for y in (2026, 2027): films.update({a: (b, "2027-01") for a, b in re.findall(r"href=['\"]/movies/(\d+)/([^'\"]+)", page(f"/new-movies-{y}/", D / f"months/new-{y}.gz")) if a not in films})
    print(len(films), "films", flush=True)
    order = lambda x: (not "2021-07" <= x[1][1] <= "2024-03", x[1][1] < "2021-07", x[1][1])          # the practice years first, then the later ones, then the old ones
    for k, (a, (b, _)) in enumerate(sorted(films.items(), key=order)):
        page(f"/movies/{a}/{b}", D / f"films/{a}.gz")
        if k % 200 == 0: print(k, "of", len(films), flush=True)
    print("done", len(list((D / "films").glob("*.gz"))))


MAKER = {"031398": "Lionsgate", "843501": "Paramount and others (843501)", "191329": "Universal", "883929": "Warner", "786936": "Disney", "043396": "Sony", "097361": "Paramount", "032429": "Paramount", "024543": "Fox/Disney", "025192": "Universal", "810162": "810162", "826663": "Shout"}


def films():
    """one row per film: theater day, digital day (confirmed only), gross in millions, first letters of the product code (tells the publisher)"""
    import html
    import pandas as pd
    R = []; day = lambda x: pd.to_datetime(x, errors="coerce")
    for f in sorted((D / "films").glob("*.gz")):
        t = gzip.decompress(f.read_bytes()).decode("utf8", "replace"); p = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t.split("Similar DVD")[0]))); h = re.search(r"<h2>(.*?)</h2>", t, re.S); h = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h[1]))) if h else ""; n = re.search(r"itemprop='name'>([^<]*)<", t); g = re.search(r"Theater gross \$([\d.,]+) ?(mil|bil|K|thousand)?", p); a = re.search(r"datePublished' content='(\d{4}-\d\d-\d\d)'", t) or re.search(r"Theater date\s*([A-Z][a-z]+ \d{1,2}, \d{4})", p); d = re.search(r"Digital HD Release Date ([A-Z][a-z]+ \d{1,2}, \d{4})", p); u = re.findall(r"UPC: (\d{12})", p); c = re.search(r"contentRating'>([^<]+)<", t); l = re.search(r"Runtime: (\d+)", p)
        R.append(dict(id=int(f.stem.split(".")[0]), name=html.unescape(n[1]).strip() if n else "", theater=day(a[1]) if a else pd.NaT, digital=day(d[1]) if d else pd.NaT, gross=float(g[1].replace(",", "")) * {"bil": 1000, "K": .001, "thousand": .001}.get(g[2], 1 if g[2] else 1e-6) if g else 0., upc="/".join(sorted({x[:6] for x in u})), genres="|".join(re.findall(r"itemprop='genre'>([^<]+)<", t)), rated=c[1] if c else "", minutes=int(l[1]) if l else None, guess=bool(re.search(r"estimated", h)), line=h))
    x = pd.DataFrame(R); x["wait"] = (x.digital - x.theater).dt.days; x["maker"] = x.upc.map(lambda v: next((MAKER[c] for c in v.split("/") if c in MAKER), v[:6] or "none")); return x


HOUSE = [("Universal", r"universal|dreamworks|illumination|blumhouse"), ("Focus", r"focus features"), ("Disney", r"disney|marvel studios|lucasfilm|pixar"), ("20th/Searchlight", r"20th century|searchlight"), ("Warner", r"warner|new line|dc studios"), ("Sony", r"sony|columbia|tristar|screen gems|crunchyroll|affirm"), ("Paramount", r"paramount|nickelodeon"), ("Lionsgate", r"lionsgate|summit"), ("Amazon MGM", r"amazon|metro|mgm|orion|united artists"), ("A24", r"\ba24\b"), ("Neon", r"\bneon\b"), ("Angel", r"angel studios"), ("Apple", r"apple"), ("Netflix", r"netflix")]


def houses(x):
    """the distributor: the first company named in Wikipedia's list of American films of that year"""
    from . import reldates as R
    N = R.newest(); N = N[(N.kind == "film") & N.due.notna()]; G = {}
    for t, k, d, r in zip(N.shown, N.key, N.due, N.rest):
        for q in {t, k}: G.setdefault(q, []).append((d, r.split(" / ")))
    def first(name, day):
        c = [(abs((d - day).days), r) for d, r in G.get(R.key(name), []) if abs((d - day).days) <= 60]
        if not c: return ""
        for part in min(c, key=lambda v: v[0])[1][:4]:
            for h, w in HOUSE:
                if re.search(w, part, re.I): return h
        return "other: " + min(c, key=lambda v: v[0])[1][0][:40]
    return [first(n, d) for n, d in zip(x["name"], x.theater)]


PAR = dict(half=180., house=8., other=.15, size=1.)          # tuned on films of 2022 and 2023


def weigh(k, day, house, gross, par=PAR, sized=True):
    """weights of the finished films k for a film of this house and size opening on this day: newer, same house and of like size count more"""
    import numpy as np
    w = .5 ** ((day - k.theater).dt.days.values / par["half"]); same = (k.house == house).values & (house != ""); w = w * np.where(same, par["house"], par["other"])
    if sized and gross > 0: w = w * np.exp(-.5 * (np.log(k.gross.values / gross) / par["size"]) ** 2) + 1e-6
    return w


def spread(k, w):
    """chance per number of days: the weighted waits, a little smoothed over neighbouring weeks"""
    import numpy as np
    g = np.zeros(400); v = k.wait.values.astype(int).clip(0, 399); np.add.at(g, v, w); g /= g.sum(); near = .7 * g + .1 * np.roll(g, 7) + .1 * np.roll(g, -7) + .05 * np.roll(g, 14) + .05 * np.roll(g, -14); return near / near.sum()


def middle(g, q=.5):
    import numpy as np
    return int(np.searchsorted(np.cumsum(g), q))


def walk(b, first, last, par=PAR, sized=True):
    """each film from what was known three days after its opening: only films already at home by then teach, and films still waiting are known to have waited so long"""
    import numpy as np, pandas as pd
    out = []
    for i, r in b[b.theater.between(first, last)].iterrows():
        now = r.theater + pd.Timedelta(days=3); k = b[b.digital < now]; g = spread(k, weigh(k, r.theater, r.house, r.gross, par, sized)); y = k[k.theater > r.theater - pd.Timedelta(days=365)]; h = k[(k.house == r.house) & (k.house != "")].tail(10); year_ = y.wait.median(); own = h.wait.median() if len(h) >= 3 else year_; c = np.cumsum(g)
        out.append(dict(id=r.id, name=r["name"], theater=r.theater, house=r.house, gross=r.gross, wait=r.wait, year=year_, own=own, mid=middle(g), lo=middle(g, .1), hi=middle(g, .9), p35=c[35], p50=c[50], y35=(y.wait <= 35).mean(), y50=(y.wait <= 50).mean(), o35=((h.wait <= 35).sum() + (y.wait <= 35).mean() * 3) / (len(h) + 3), o50=((h.wait <= 50).sum() + (y.wait <= 50).mean() * 3) / (len(h) + 3)))
    return pd.DataFrame(out)


def score(W):
    e = lambda c: (W[c] - W.wait).abs(); b = lambda c, d: round(float(((W[c] - (W.wait <= d)) ** 2).mean()), 4)
    return dict(n=len(W), mean_miss={c: round(float(e(c).mean()), 1) for c in ("year", "own", "mid")}, middle_miss={c: round(float(e(c).median()), 1) for c in ("year", "own", "mid")}, within_week={c: round(float((e(c) <= 7).mean()), 3) for c in ("year", "own", "mid")}, in_range=round(float(((W.wait >= W.lo) & (W.wait <= W.hi)).mean()), 3), width=float((W.hi - W.lo).median()), home35=[b("y35", 35), b("o35", 35), b("p35", 35)], home50=[b("y50", 50), b("o50", 50), b("p50", 50)])


def sample(least=5):
    import pandas as pd
    x = pd.read_parquet(D / "films.parquet"); b = x[(x.gross >= least) & x.wait.notna() & (x.wait >= 0) & (x.wait < 400) & (x.theater >= "2021-07-01")].copy(); b["house"] = houses(b); return b.sort_values("theater").reset_index(drop=True)


TODAY = "2026-12-25"


def table():
    x = films(); x.to_parquet(D / "films.parquet"); print(len(x), "films,", int(x.digital.notna().sum()), "with a digital day"); return x


def exam():
    """claims of PLAN.md on films opened January 2024 to September 2026. Films with no digital day by TODAY (none given, only estimated, or still ahead) count as not home yet in claims 1 to 4 and 6"""
    import json
    import numpy as np, pandas as pd
    x = pd.read_parquet(D / "films.parquet"); T = pd.Timestamp(TODAY); a = x[(x.gross >= 5) & x.theater.between("2024-01-01", "2026-09-30")].copy(); early = a[(a.wait < 0)]; a = a[~(a.wait < 0)].copy()
    a["home"] = a.digital.notna() & ~a.guess & (a.digital <= T); a["w"] = np.where(a.home, a.wait, 9999.); a["house"] = houses(a); k = a[a.home & (a.wait < 400)]; med = lambda s: float(s.median()) if len(s) else None
    size = lambda s: {n: [int(m.sum()), med(s.w[m])] for n, m in (("under 25", s.gross < 25), ("25 to 100", (s.gross >= 25) & (s.gross <= 100)), ("over 100", s.gross > 100))}; six = {h: [int((a.house == h).sum()), med(a.w[a.house == h])] for h in ("Disney", "Universal", "Warner", "Sony", "Paramount", "Lionsgate")}
    R = dict(films=len(a), home=int(a.home.sum()), not_home=a[~a.home][["name", "theater", "gross", "digital", "guess"]].astype(str).values.tolist(), digital_before_theater=early["name"].tolist(), over_400_days=a[a.home & (a.wait >= 400)]["name"].tolist())
    R["1 middle"] = [med(a.w), med(k.wait)]; R["2 within 35, 50, 65"] = [[round(float((s <= d).mean()), 3) for d in (35, 50, 65)] for s in (a.w, k.wait)]; R["3 by gross"] = size(a); R["4 six studios"] = six
    R["others"] = {h: [len(g), med(g.w)] for h, g in a.groupby("house") if h not in six and len(g) >= 5}; R["5 Tuesdays"] = round(float((k.digital.dt.dayofweek == 1).mean()), 3); R["6 by year"] = {int(y): [len(g), med(g.w)] for y, g in a.groupby(a.theater.dt.year)}
    W = walk(sample(), "2024-01-01", "2026-09-30"); W = W[W.id.isin(k.id)]; R["7 and 8"] = score(W); N = walk(sample(), "2024-01-01", "2026-09-30", sized=False); R["without size"] = score(N[N.id.isin(k.id)])
    rng = np.random.default_rng(1); d = ((W.own - W.wait).abs() - (W.mid - W.wait).abs()).values; e = (((W.o35 - (W.wait <= 35)) ** 2) - ((W.p35 - (W.wait <= 35)) ** 2)).values; ix = rng.integers(len(W), size=(4000, len(W))); R["better than the studio's last ten: days"] = [round(float(v), 2) for v in (d.mean(), *np.percentile(d[ix].mean(1), [2.5, 97.5]))]; R["and squared error"] = [round(float(v), 4) for v in (e.mean(), *np.percentile(e[ix].mean(1), [2.5, 97.5]))]
    R["commonest waits"] = {int(i): int(n) for i, n in k.wait.value_counts().head(10).items()}; W.to_parquet(D / "exam.parquet"); Path("research/filmhome/exam.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=str), encoding="utf8"); print(json.dumps(R, indent=1, ensure_ascii=False, default=str))


def now(today=TODAY, since=150, least=1.):
    """films in theaters: chance per week for the day they can be watched at home, given that they have waited so long already. In the first two weeks the gross so far counts double (a rule of thumb, not tuned). Films with an announced day show it"""
    import numpy as np, pandas as pd
    T = pd.Timestamp(today); x = pd.read_parquet(D / "films.parquet"); k = sample(); k = k[k.digital <= T]; q = x[(x.theater <= T) & (x.theater > T - pd.Timedelta(days=since)) & (x.gross >= least) & ~(x.digital <= T)].copy(); q["house"] = houses(q); out = []
    for _, r in q.sort_values("gross", ascending=False).iterrows():
        later = (k.theater - r.theater).dt.days.values.clip(0); size = r.gross * (2 if (T - r.theater).days < 14 else 1); w = weigh(k, r.theater, r.house, size) * .5 ** (later / PAR["half"])      # films that opened later count like films of the same day
        g = spread(k, w); e = (T - r.theater).days; g = np.where(np.arange(len(g)) > e, g, 0); left = g.sum(); g = g / left if left > .005 else None; on = lambda v: str((r.theater + pd.Timedelta(days=int(v))).date())
        out.append(dict(id=int(r.id), name=r["name"], theater=str(r.theater.date()), house=r.house, gross=round(float(r.gross), 1), waited=e, announced=str(r.digital.date()) if pd.notna(r.digital) and not r.guess else None, site_guess=bool(r.guess), middle=on(middle(g)) if g is not None else None, early=on(middle(g, .1)) if g is not None else None, late=on(middle(g, .9)) if g is not None else None, by_middle=round(float(g[:middle(g) + 1].sum()), 2) if g is not None else None, in_30_days=round(float(g[:e + 31].sum()), 2) if g is not None else None))
    return pd.DataFrame(out)


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
