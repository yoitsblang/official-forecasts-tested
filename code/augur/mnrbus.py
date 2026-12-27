"""Are substitute buses counted as trains that are on time? (F371)   python -m augur.mnrbus
Notes: research/mnrbus/PLAN.md"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from . import mnrtrains as M

R = Path("research/mnrbus")


def runs():
    """every trip of the three lines by day from the newest timetable of that day; buses carry letters in their number"""
    P = []
    for f in sorted(M.D.glob("g_*.zip")):
        z = M.opened(f); r = lambda n: pd.read_csv(z.open(n), dtype=str); t = r("trips.txt"); t = t[t.route_id.isin(list("123456"))][["route_id", "service_id", "trip_short_name"]]; S = set()
        if "calendar.txt" in z.namelist():
            for c in r("calendar.txt").itertuples(): w = [c.monday, c.tuesday, c.wednesday, c.thursday, c.friday, c.saturday, c.sunday]; S |= {(c.service_id, d) for d in pd.date_range(c.start_date, c.end_date) if w[d.dayofweek] == "1"}
        for c in r("calendar_dates.txt").itertuples(): k = (c.service_id, pd.Timestamp(c.date)); S.add(k) if c.exception_type == "1" else S.discard(k)
        x = t.merge(pd.DataFrame(sorted(S), columns=["service_id", "day"]), on="service_id"); x["cap"] = pd.Timestamp(f.stem[2:10]); P.append(x.drop_duplicates(["day", "trip_short_name"]))
    x = pd.concat(P); c = x[["day", "cap"]].drop_duplicates(); old, new = c[c.cap <= c.day].groupby("day").cap.max(), c[c.cap > c.day].groupby("day").cap.min(); x = x.join(old.combine_first(new).rename("use"), on="day"); x = x[x.cap == x.use]; x["bus"] = ~x.trip_short_name.str.fullmatch(r"\d+").fillna(False).astype(bool); x["mon"] = x.day.dt.strftime("%Y-%m"); x["line"] = x.route_id.map({"1": "Hudson", "2": "Harlem"}).fillna("New Haven"); return x


def table():
    g = runs().groupby(["mon", "line"]).agg(timetable=("bus", "size"), bus=("bus", "sum"), days=("day", "nunique")).reset_index(); s = pd.read_csv(M.D / "jt9p-47ua.csv"); s["mon"] = s.month.str[:7]; o = pd.read_csv(M.D / "83hw-i6xw.csv"); o["mon"] = o.month.str[:7]; v = M.late(); v["mon"] = v.day.dt.strftime("%Y-%m"); v["line"] = v.branch.where(v.branch.isin(["Hudson", "Harlem"]), "New Haven"); v["bad"] &= v.status != "Bus Substitution"; b = v[v.bad].drop_duplicates(["day", "train"]).groupby(["mon", "line"]).size().rename("bad").reset_index()
    h = g.merge(s[["mon", "line", "scheduled"]], on=["mon", "line"]).merge(o.rename(columns=dict(branch_line="line"))[["mon", "line", "otp"]], on=["mon", "line"]).merge(b, on=["mon", "line"]); h = h[pd.to_datetime(h.mon + "-01").dt.days_in_month == h.days].copy(); h["with_buses"] = 1 - h.bad / h.scheduled; h["trains_only"] = 1 - h.bad / (h.scheduled - h.bus); return h.reset_index(drop=True)


def clocks():
    """timetable minus listed departure, minutes, by month"""
    o = pd.read_parquet(M.D / "days.parquet"); L = M.late(); L["dm"] = (pd.to_datetime(L.depart_time) - L.day).dt.total_seconds() / 60; m = L.merge(o[["day", "train", "dep"]], on=["day", "train"]); d = m.dep - m.dm; return dict(rows=len(m), within_10_minutes=int((d.abs() <= 10).sum()), four_hours=int(d.between(235, 245).sum()), five_hours=int(d.between(295, 305).sum()))


def run():
    h = table(); every = h[h.bus / h.scheduled > .02]; b = every[every.mon >= "2026"]; A = np.linspace(-.5, 1.5, 401); q = lambda z: float(A[np.argmin([((z.otp - (1 - z.bad / (z.scheduled - a * z.bus))) ** 2).sum() for a in A])]); r = np.random.default_rng(0)
    o = dict(months=len(h), with_many_buses=len(b), buses=int(b.bus.sum()), left_out=[round(q(b), 2)] + [round(float(x), 2) for x in np.quantile([q(b.iloc[r.integers(0, len(b), len(b))]) for _ in range(500)], [.025, .975])], miss_with_buses=round(100 * float((b.otp - b.with_buses).abs().median()), 2), miss_trains_only=round(100 * float((b.otp - b.trains_only).abs().median()), 2), rows=json.loads(every.round(4).to_json(orient="records")), clocks=clocks()); R.mkdir(exist_ok=True); (R / "audit.json").write_text(json.dumps(o, indent=1)); return o


if __name__ == "__main__": print(json.dumps(run()))
