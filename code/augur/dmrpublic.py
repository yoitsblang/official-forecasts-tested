"""F408: the lists that may be public (public sewage plants by name, everyone else as counts). python -m augur.dmrpublic"""
import json
import pandas as pd
from .dmrcopy import D
from .dmrearly2 import kinds
O = "research/dmrcopy/"
NOT_SURE = {"IN0035378", "NJ0027677", "IA0079871", "KY0074969"}   # called public in EPA's list, but run by a company, or not clearly public: counted, not named
UNDER = {("IL0021661", 0), ("IL0029246", 2020), ("KY0020974", 0), ("MO0021750", 0), ("MTG589009", 0), ("NY0261360", 0), ("TX0062049", 0), ("GAJ020095", 0)}   # second count: under 90% once "<" values count too, or spray fields


def nice(s): return " ".join(str(s).split())


if __name__ == "__main__":
    K = kinds(); f = json.load(open(D + "facilities.json")); c = pd.read_csv(D + "copies3.csv"); c = c[c.keep].copy(); g = c.permit.map(lambda p: (f.get(p) or {}).get("CWPFacilityTypeIndicator")); c["public"] = (c.permit.map(K.FACILITY_TYPE_INDICATOR) == "POTW") & (g == "POTW"); c["name"] = c.permit.map(lambda p: nice((f.get(p) or {}).get("CWPName"))); c["state"] = c.permit.str[:2]
    y = c.groupby("year").agg(pairs=("permit", "size"), permits=("permit", "nunique"), neighbours=("gap", lambda s: int((s == 1).sum())), later_report_in_before_month_was_over=("before_end", "sum")); bad = lambda r: any(r.permit == a and b in (0, r.year) for a, b in UNDER)
    p = c[c.public & (c.allshare >= .9) & ~c.permit.isin(NOT_SURE) & ~((c.flowlines > 0) & (c.flowsame == 0))]; p = p[[not bad(r) for r in p.itertuples()]].copy(); w = pd.to_datetime(p.a) > pd.to_datetime(p.b); p.loc[w, ["a", "b", "gotA", "gotB"]] = p.loc[w, ["b", "a", "gotB", "gotA"]].values
    p["month_1"] = pd.to_datetime(p.a).dt.strftime("%Y-%m"); p["month_2"] = pd.to_datetime(p.b).dt.strftime("%Y-%m"); p["flow_the_same"] = (p.flowsame > 0).map({True: "yes", False: "no flow in the report"}); p = p.sort_values(["state", "permit", "month_1"])
    p.rename(columns=dict(all="numbers_compared", allsame="numbers_the_same", gotA="received_1", gotB="received_2"))[["state", "permit", "name", "month_1", "month_2", "numbers_compared", "numbers_the_same", "flow_the_same", "received_1", "received_2"]].to_csv(O + "copied_public.csv", index=False, lineterminator="\n")
    A = dict(source="EPA ECHO, npdes_dmrs_fy2018 to fy2026", rule="90% or more of the numbers with three or more digits the same, 8 or more of them, at least 5 different numbers", pairs=len(c), permits=int(c.permit.nunique()), every_number_the_same=int((c["all"] == c.allsame).sum()), neighbouring_months=int((c.gap == 1).sum()), flow_there_but_different=int(((c.flowlines > 0) & (c.flowsame == 0)).sum()), later_report_in_before_month_was_over=int(c.before_end.sum()), public_pairs=int(c.public.sum()), public_permits=int(c[c.public].permit.nunique()), named_pairs=len(p), named_permits=int(p.permit.nunique()), named_later_report_in_before_month_was_over=int(p.before_end.sum()), by_year=y.reset_index().to_dict("records"), by_state={k: int(v) for k, v in c.drop_duplicates("permit").state.value_counts().items()})
    json.dump(A, open(O + "audit.json", "w", newline="\n"), indent=1, default=int); print({k: v for k, v in A.items() if k not in ("by_year", "by_state")}); print({k: A["by_state"][k] for k in list(A["by_state"])[:8]}, "CT", A["by_state"].get("CT")); print(p[p.permit.isin(["TN0061727", "CT0101010"])][["permit", "all", "allsame", "different", "gotA", "gotB"]].to_string()); print(c[c.permit == "FL0620564"][["a", "b", "all", "allsame", "different"]].to_string())
