"""F492: expired town development plans in Connecticut. Rules: research/townplans/PLAN.md. python -m augur.townplans count"""
import csv, datetime as dt, collections, json
O = "AUGUR_DATA/townplans/"; T = dt.date(2026, 12, 29)
def day(s):
    try: return dt.date.fromisoformat((s or "")[:10])
    except ValueError: return None
def end(d): return dt.date(d.year + 10, d.month, d.day if (d.month, d.day) != (2, 29) else 28)
def rows(): return list(csv.DictReader(open(O + "plans.csv", encoding="utf8")))
def count():
    R = rows(); print(len(R), collections.Counter(x["discretionary_state_funding_eligibility"] for x in R), "no date", [x["municipality"] for x in R if not day(x["adoption_date"])])
    late = sorted((day(x["adoption_date"]), x["municipality"], x["planning_horizon"], x["discretionary_state_funding_eligibility"]) for x in R if day(x["adoption_date"]) and end(day(x["adoption_date"])) < T)
    print("expired", len(late)); [print("  ", *x) for x in late]
    print("not marked expired but not plainly eligible:", [(x["municipality"], x["adoption_date"][:10], x["discretionary_state_funding_eligibility"]) for x in R if (y := day(x["adoption_date"])) and end(y) >= T and x["discretionary_state_funding_eligibility"].strip().lower() not in ("eligible", "yes")])
    n = sorted((str(end(day(x["adoption_date"]))), x["municipality"]) for x in R if day(x["adoption_date"]) and end(day(x["adoption_date"])).year == 2027); print("2027", len(n), n)
if __name__ == "__main__": count()
