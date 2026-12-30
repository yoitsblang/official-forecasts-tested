"""F564: Connecticut's share of online casino games, sports bets and fantasy contests, recomputed per operator and month.
python -m augur.betshare [get]     Rules: research/betshare/PLAN.md"""
import sys
import pandas as pd, requests

D = "AUGUR_DATA/betshare/"
T = {"casino": "imqd-at3c", "sports": "xf6g-659c", "shops": "yb54-t38r", "fantasy": "cnz5-ik5d", "transfers": "9pva-kvvq"}


def get():
    for i in T.values(): r = requests.get(f"https://data.ct.gov/resource/{i}.csv", params={"$limit": 50000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=120); r.raise_for_status(); open(D + i + ".csv", "wb").write(r.content)


def load(k):
    d = pd.read_csv(D + T[k] + ".csv"); d = d[d.month_ending.notna()].copy(); d["m"] = pd.to_datetime(d.month_ending); d = d.rename(columns={"month_ending": "me"})
    for a, b in (("monthly_resettlements", "re"), ("online_casino_gaming_win", "win"), ("online_sports_wagering_win", "win"), ("federal_excise_tax", "fet"), ("unadjusted_monthly_gaming", "unadj"), ("promotional_coupons_or_credits", "free"), ("promotional_deduction", "ded"), ("total_gross_gaming", "ggr"), ("tax_payment", "pay"), ("payment", "pay")):
        for c in list(d.columns):
            if c.startswith(a): d = d.rename(columns={c: b})
    return d


def cap(m): return .25 if m < pd.Timestamp("2022-10-01") else .20 if m < pd.Timestamp("2023-10-01") else .15


def check(k):
    d = load(k)
    if k == "fantasy":
        net = d.entry_fees_from_all - d.patron_winnings_2; loc = (d.entry_fees_from_in_state / d.entry_fees_from_all).round(3); d["c_win"] = net - d.net_fantasy_contest_revenue; d["c_loc"] = loc - d.location_percentage_5; d["c_ggr"] = net * d.location_percentage_5 - d.in_state_total_fantasy_contest; d["want"] = (net * loc * .1375).clip(lower=0); d["c_pay"] = d.pay - d.want; return d
    if "re" not in d: d["re"] = 0
    if "fet" not in d: d["fet"] = 0
    if "unadj" not in d: d["unadj"] = d.win
    w = d.wagers - d.patron_winnings - d.cancelled_wagers - d.re.fillna(0); d["c_win"] = w - d.win
    if k != "casino": d["c_fet"] = (d.wagers - d.cancelled_wagers) * .0025 - d.fet; d["c_un"] = w - d.fet - d.unadj
    base = (w - d.fet); lim = base.clip(lower=0) * d.m.map(cap); use = pd.concat([d.free.fillna(0), lim], axis=1).min(axis=1); d["c_ded"] = d.ded.fillna(0) - use; g = base - use; d["c_ggr"] = d.ggr - g
    rate = d.m.map(lambda m: .20 if m >= pd.Timestamp("2026-10-01") else .18) if k == "casino" else .1375; d["want"] = (g * rate).clip(lower=0); d["c_pay"] = d.pay.fillna(0) - d.want; return d


def main():
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); n = ok = 0
    for k in ("casino", "sports", "shops", "fantasy"):
        d = check(k); c = [x for x in d if x.startswith("c_")]; b = d[d.c_pay.abs() > (3 if k == "fantasy" else 1.01)]; n += len(d); ok += len(d) - len(b)
        print("\n==", k, "rows", len(d), "operators", d.licensee.nunique(), "months", d.m.min().date(), d.m.max().date(), "paid", round(d["pay"].sum() / 1e6, 3), "want", round(d.want.sum() / 1e6, 3)); print({x: int((d[x].abs() > 3).sum()) if x != "c_loc" else int((d[x].abs() > .0006).sum()) for x in c})
        q = d[(d[[x for x in c if x != "c_loc"]].abs() > 3).any(axis=1)]; print(q[["licensee", "m", "free", "win", "pay", "want"] + c if "free" in q else ["licensee", "m", "pay", "want"] + c].round(1).head(30).to_string(index=False))
    print("\nagree on the share", ok, "of", n, round(ok / n * 100, 1))


if __name__ == "__main__":
    if "get" in sys.argv: get()
    main()
