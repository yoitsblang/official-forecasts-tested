"""F607: can the drops in heat complaints given by the New York City Comptroller's 2025 heat report be rebuilt? Plan: research/heatfix/PLAN.md
python -m augur.heatreport
Tables of data.cityofnewyork.us: complaints ygpa-z7cr, violations wvxf-dwi5 (27-2028, 27-2029), court cases 59kj-x8nc, repair charges sbnd-xujn and mdbu-nrqn."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from augur import heatfix as H
OUT = Path(__file__).resolve().parents[1] / "research/heatfix"
REPORT = {"violations": (40, 62), "court cases": (39, 63), "city repairs": (31, 58)}


def season(d): return np.where(d.dt.month >= 10, d.dt.year, np.where(d.dt.month <= 5, d.dt.year - 1, 0))


def table(f, day, keep=None):
    t = pd.read_csv(H.D / f, dtype=str); t = t[keep(t)] if keep else t
    return pd.DataFrame({"b": t.buildingid.values, "S": season(pd.to_datetime(t[day].str[:10], errors="coerce"))}).dropna()


def drop(k, w, SS):
    a = b = n = 0
    for s in SS: i = w[w.S.eq(s)].b.unique(); n += len(i); a += sum(k.get((x, s), 0) for x in i); b += sum(k.get((x, s + 1), 0) for x in i)
    return {"building_winters": n, "complaints": int(a), "next_winter": int(b), "drop_percent": round(100 * (1 - b / a), 1)}


def main():
    c = pd.read_parquet(H.D / "c.parquet"); c = c[c.S > 0]; K = {e: c[c.d <= e].groupby(["building_id", "S"]).size().to_dict() for e in ("2024-10-01", "2024-10-15", "2024-10-31", "2026-05-31")}
    W = {"violations": table("viol2.csv", "approveddate"), "court cases": table("lit.csv", "caseopendate", lambda t: t.casetype.str.upper().eq("HEAT AND HOT WATER")), "city repairs": pd.concat([table("hwo.csv", "hwocreatedate"), table("omo.csv", "omocreatedate")])}; J = {}
    for n, w in W.items():
        J[n] = {"report 2017-2021": REPORT[n][0], "report 2022-2024": REPORT[n][1], "winters 2017-18 to 2020-21": drop(K["2024-10-15"], w, range(2017, 2021))}
        for e in K: J[n]["winters 2021-22 to 2023-24, " + ("all data" if e[:4] == "2026" else "data to " + e)] = drop(K[e], w, range(2021, 2024))
        J[n]["each winter, all data"] = {f"{s}-{s-1999}": drop(K["2026-05-31"], w, [s])["drop_percent"] for s in range(2017, 2025)}
    z = set(zip(W["violations"].b, W["violations"].S)); u = c[["building_id", "S"]].drop_duplicates().rename(columns={"building_id": "b"}); u = u[[(x, s) not in z for x, s in zip(u.b, u.S)]]; J["complaints but no violation"] = {n: drop(K["2026-05-31"], u, r) for n, r in (("winters 2017-18 to 2020-21", range(2017, 2021)), ("winters 2021-22 to 2023-24", range(2021, 2024)))}
    (OUT / "report.json").write_text(json.dumps(J, indent=1), encoding="utf-8"); return J


if __name__ == "__main__": print(json.dumps(main(), indent=1))
