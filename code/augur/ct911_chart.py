"""Picture for finding 72: places missing from Connecticut's published 9-1-1 address list."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=150):
    r = json.load(open("research/ct911/audit.json", encoding="utf8")); p = r["places"]; a = r["apartment_buildings_20_or_more"]; ink, red, pale = "#22262b", "#d5573b", "#dfe6ee"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    L = [("Schools", p["schools"]), ("Child care centers", p["Child Care Center"]), ("Apartment buildings, 20+ homes", a["state"]), ("the same, Stamford only", a["by_town"]["STAMFORD"]), ("All home addresses", r["home_addresses"])]
    f, x = plt.subplots(figsize=(9.6, 3.9))
    for i, (n, v) in enumerate(L): s = 100 * v["share_number_missing"]; x.barh(i, 100, color=pale, height=.6); x.barh(i, s, color=red, height=.6); x.text(s + 1.2, i, f"{s:.0f}%   {v['number_missing']:,} of {v['testable']:,}", va="center", color=ink, weight="bold")
    x.set_yticks(range(len(L)), [n for n, _ in L]); x.invert_yaxis(); x.set_xticks([]); x.tick_params(length=0); [q.set_visible(False) for q in x.spines.values()]; x.set_xlim(0, 100); x.set_title("Official address not in Connecticut's published 9-1-1 address file", loc="left", fontsize=12.5, color=ink); f.tight_layout(); f.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150)
