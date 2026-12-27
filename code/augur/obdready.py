"""F365: miles until a car is ready for inspection after its codes were cleared (New Jersey, 2025).
python -m augur.obdready get practice|exam   (January-June | July-December; one download at a time)"""
import sys, time, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA
D = DATA / "obdready"; B = "https://data.nj.gov/resource/gvur-kt7q.csv?"
COL = ("model_yr make model gvwr no_of_cyl eng_size trans_type fuel_cd test_type test_start_dt emiss_test_type old_stik_dt insp_mode_code rit_cd pos1_tech_src wait_time catalyst_mon_res heat_cat_mon_res evap_sys_mon_res "
       "sec_air_sys_mon_res oxy_sens_mon_res htd_oxy_sns_mon_res egr_sys_mon_res misfire_mon_res fuel_sys_mon_res comp_cmpnt_res tot_unset_rdy_mon readiness_status chk_eng_light_on mil_command_stat communic_res "
       "dtc1 tot_stored_dtcs overall_obd2_res overall_test_res exempt_from_obd exempt_from_readiness obd_code_cleared_distance obd_code_cleared_time obd_mil_on_distance obd_warmups prev_res_sys_no cert_no").split()
MON = {"practice": range(1, 7), "exam": range(7, 13)}


def get(part):
    D.mkdir(parents=True, exist_ok=True)
    for m in MON[part]:
        out = D / f"{part}_{m:02d}.csv"
        if out.exists(): continue
        q = urllib.parse.urlencode({"$select": ",".join("nja_" + c for c in COL), "$where": f"starts_with(nja_test_start_dt, '{m}/')", "$order": ":id", "$limit": 600000})
        t = time.time(); tmp = out.with_suffix(".part")
        with urllib.request.urlopen(urllib.request.Request(B + q, headers={"User-Agent": "ResearchClient/1.0"}), timeout=900) as r, open(tmp, "wb") as f:
            while (b := r.read(1 << 20)): f.write(b)
        tmp.rename(out); print(out.name, sum(1 for _ in open(out, "rb")) - 1, f"{time.time() - t:.0f}s", flush=True)


MON8 = dict(cat="catalyst", evap="evap_sys", o2="oxy_sens", heat="htd_oxy_sns", egr="egr_sys", air="sec_air_sys")
FAR = 40723          # the counter's end (65,535 km), in miles: the file's distances are miles


def load(part):
    """gasoline, model year 2001+, plugged in, readiness judged, miles since clearing known; x = turned away as not ready"""
    import pandas as pd
    use = ["model_yr", "make", "model", "gvwr", "fuel_cd", "test_type", "test_start_dt", "old_stik_dt", "rit_cd", "tot_unset_rdy_mon", "readiness_status", "communic_res", "exempt_from_readiness", "dtc1", "mil_command_stat",
           "overall_obd2_res", "obd_code_cleared_distance", "obd_warmups", "cert_no", "prev_res_sys_no"] + [v + "_mon_res" for v in MON8.values()]
    a = pd.concat([pd.read_csv(D / f"{part}_{m:02d}.csv", usecols=["nja_" + c for c in use], dtype=str) for m in MON[part]], ignore_index=True); a.columns = [c[4:] for c in a.columns]
    a = a.drop_duplicates(["cert_no", "test_start_dt"]); n = lambda c: pd.to_numeric(a[c], errors="coerce")
    a["yr"], a["mi"], a["w"], a["u"] = n("model_yr"), n("obd_code_cleared_distance"), n("obd_warmups"), n("tot_unset_rdy_mon"); a["d"] = pd.to_datetime(a.test_start_dt.str.split(" ").str[0], format="%m/%d/%Y")
    a = a[a.fuel_cd.eq("GASO") & a.yr.ge(2001) & a.communic_res.eq("P") & a.exempt_from_readiness.eq("N") & a.readiness_status.isin(["R", "X"])]
    a["x"] = a.readiness_status.eq("X"); a["known"] = a.mi.notna() & a.w.notna() & ~(a.mi.eq(0) & a.w.gt(3))
    a["dtc"] = a.dtc1.notna(); a["first"] = a.test_type.eq("I"); a["state"] = a.rit_cd.str.startswith("CIF") if a.rit_cd.str.startswith("CIF").any() else a.cert_no.str.startswith("CIF")
    return a


GM, TOY = ["CHEVROLET", "GMC", "BUICK", "CADILLAC"], ["TOYOTA", "LEXUS"]
CUT = [0, 10, 20, 35, 50, 75, 100, 150, 200, 300, 450, 700, 1100, 1800, 3000]


def miles_for(q, level=0.10):
    """miles since clearing at which the share turned away falls to this level (never rising by miles; straight line between the groups' middle miles, on a log scale)"""
    import numpy as np
    import pandas as pd
    from sklearn.isotonic import IsotonicRegression
    q = q[q.mi.between(1, 3000)]; t = q.groupby(pd.cut(q.mi, CUT), observed=True).agg(m=("mi", "median"), x=("x", "mean"), n=("x", "size")); m = np.log(t.m.to_numpy())
    y = IsotonicRegression(increasing=False).fit(m, t.x, sample_weight=t.n).predict(m); i = int(np.argmax(y <= level))
    if y[i] > level: return None
    if i == 0: return round(float(t.m.iloc[0]), 1)
    return round(float(np.exp(m[i - 1] + (m[i] - m[i - 1]) * (y[i - 1] - level) / (y[i - 1] - y[i]))), 1)


def study(part, out=None):
    import json
    import pandas as pd
    a = load(part); f = a[a["first"]]; g = f[f.known].copy(); g["mk"] = g.make.str.upper(); pc = lambda s: round(100 * float(s.mean()), 2) if len(s) else None
    B = lambda q, lo, hi: q[q.mi.gt(lo) & q.mi.le(hi)]; near = g[g.mi.between(50, 150)]; n = near.groupby("mk").x.agg(["size", "mean"]); mk = n[n["size"].ge(200)].sort_values("mean")
    R = dict(part=part, tests=len(a), first=len(f), known=len(g), away=int(g.x.sum()), away_pct=pc(g.x), arrive100=pc(g.mi <= 100), away_within100=pc(g[g.x].mi <= 100),
             curve={f"{lo + 1 if lo >= 0 else 0}-{hi}": [len(B(g, lo, hi)), pc(B(g, lo, hi).x)] for lo, hi in [(-1, 10), (10, 25), (25, 50), (50, 100), (100, 150), (150, 200), (200, 300), (300, 500), (500, 1000), (1000, 5000), (5000, 99999)]},
             m80=miles_for(g, .2), m90=miles_for(g), m95=miles_for(g, .05), makes={k: dict(n=int(r["size"]), pct=round(100 * r["mean"], 2), m90=miles_for(g[g.mk.eq(k)])) for k, r in mk.iterrows()})
    for nm, S in (("gm", GM), ("toyota", TOY), ("hyundai_kia", ["HYUNDAI", "KIA"]), ("others", None)):
        q = g[g.mk.isin(S)] if S else g[~g.mk.isin(GM + TOY)]; z = q[q.mi.between(50, 150)]
        R[nm] = dict(n=len(z), pct=pc(z.x), m90=miles_for(q), evap_open=pc(z.evap_sys_mon_res.eq("X")), cat_open=pc(z.catalyst_mon_res.eq("X")), o2_open=pc(z.oxy_sens_mon_res.eq("X")), far=pc(q[q.mi.ge(300) & q.w.ge(10)].x))
    R["models"] = {f"{k[0]} {k[1]}": [len(q), pc(q.x)] for k, q in near.groupby(["mk", "model"]) if len(q) >= 250}
    h = B(g, 100, 200); R["starts_100_200"] = {k: [len(q), pc(q.x)] for k, q in (("0-2", h[h.w.le(2)]), ("3-4", h[h.w.between(3, 4)]), ("5-6", h[h.w.between(5, 6)]), ("7-14", h[h.w.between(7, 14)]), ("15-30", h[h.w.between(15, 30)]), ("31+", h[h.w.gt(30)]))}
    h = B(g, 200, 400); R["starts_200_400"] = {k: [len(q), pc(q.x)] for k, q in (("0-4", h[h.w.le(4)]), ("7-20", h[h.w.between(7, 20)]))}
    bad = f[f.overall_obd2_res.eq("F")]; R["computer_fail"] = dict(n=len(bad), not_ready=pc(bad.x), light_off=pc(bad[bad.x].mil_command_stat.eq("P")), no_code=pc(~bad[bad.x].dtc))
    R["rule_300_10"] = pc(g[g.mi.ge(300) & g.w.ge(10) & g.mi.le(1000)].x); R["rule_100"] = pc(B(g, 100, 200).x)
    if out: Path(out).write_text(json.dumps(R, indent=1), encoding="utf-8")
    return R


def judge(P, R):
    from scipy.stats import spearmanr
    both = [k for k in P["makes"] if k in R["makes"]]; rho = float(spearmanr([P["makes"][k]["pct"] for k in both], [R["makes"][k]["pct"] for k in both])[0])
    kk = [k for k in both if P["makes"][k]["m90"] and R["makes"][k]["m90"]]; near = sum(1 for k in kk if 1 / 1.35 <= R["makes"][k]["m90"] / P["makes"][k]["m90"] <= 1.35) / len(kk); top = list(R["makes"])[-4:]
    s, t = R["starts_100_200"], R["starts_200_400"]; c = R["computer_fail"]
    return {"1 after 51-100 miles at least 15% are still turned away": (R["curve"]["51-100"][1], R["curve"]["51-100"][1] >= 15), "2 nine of ten ready at 110-165 miles, all cars": (R["m90"], 110 <= (R["m90"] or 0) <= 165),
            "3 Toyota and Lexus: nine of ten ready within 60 miles": (R["toyota"]["m90"], (R["toyota"]["m90"] or 999) <= 60), "4 General Motors: nine of ten ready only at 170-290 miles": (R["gm"]["m90"], 170 <= (R["gm"]["m90"] or 0) <= 290),
            "5 at 50-150 miles GM is turned away at least 6 times as often as Toyota and Lexus": (round(R["gm"]["pct"] / R["toyota"]["pct"], 2), R["gm"]["pct"] >= 6 * R["toyota"]["pct"]), "6 the four GM makes are the four worst": (top, set(top) == set(GM)),
            "7 order of makes stays (rank correlation 0.88 or more)": (round(rho, 3), rho >= 0.88), "8 miles needed per make within a factor 1.35 for at least 75% of makes": (round(near, 3), near >= 0.75),
            "9 Hyundai Sonata and Elantra both 22% or more at 50-150 miles": ([R["models"].get(k) for k in ("HYUNDAI SONATA", "HYUNDAI ELANTRA")], all((R["models"].get(k) or [0, 0])[1] >= 22 for k in ("HYUNDAI SONATA", "HYUNDAI ELANTRA"))),
            "10 at 101-200 miles, 0-2 starts are turned away at least twice as often as 7-14 starts": (round(s["0-2"][1] / s["7-14"][1], 2), s["0-2"][1] >= 2 * s["7-14"][1]), "11 at 201-400 miles, 0-4 starts at least twice as often as 7-20 starts": (round(t["0-4"][1] / t["7-20"][1], 2), t["0-4"][1] >= 2 * t["7-20"][1]),
            "12 fuel-vapor test open at 50-150 miles: GM 90% or more, Toyota and Lexus 25% or less": ([R["gm"]["evap_open"], R["toyota"]["evap_open"]], R["gm"]["evap_open"] >= 90 and R["toyota"]["evap_open"] <= 25),
            "13 of first tests that fail the computer check, 65% or more were not ready, and 85% or more of these had no warning light": ([c["not_ready"], c["light_off"]], c["not_ready"] >= 65 and c["light_off"] >= 85)}


if __name__ == "__main__":
    if sys.argv[1] in MON:
        import json
        W = Path("research/obdready"); R = study(sys.argv[1], W / f"{sys.argv[1]}.json"); P = json.loads((W / "practice.json").read_text(encoding="utf-8")); J = judge(P, R)
        print(json.dumps({k: v for k, v in R.items() if k not in ("makes", "models")}, indent=0)); print({k: (v["pct"], v["m90"]) for k, v in R["makes"].items()})
        for k, v in J.items(): print("YES" if v[1] else "NO ", k, v[0])
        print(sum(v[1] for v in J.values()), "of", len(J))
        if sys.argv[1] == "exam": R["claims"] = {k: [v[0], bool(v[1])] for k, v in J.items()}; (W / "exam.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    if sys.argv[1] == "get": get(sys.argv[2])
