"""Picture for finding 73: homes allowed in 2025, the state's count and the federal count, for the towns furthest apart."""
import csv, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(out, dpi=150):
    L = list(csv.DictReader(open("research/ctpermits/list_2025.csv", encoding="utf8"))); T = [r for r in L if r["months_reported"] == "12"][:10] + [r for r in L if r["town"] == "Stamford"]; ink, blue, pale = "#22262b", "#2f6fb0", "#d9e1ea"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11}); f, x = plt.subplots(figsize=(9.6, 5.4)); T.sort(key=lambda r: -int(r["state"])); m = 900
    for i, r in enumerate(T):
        s, v = int(r["state"]), int(r["federal"]); cut = min(s, m); x.barh(i, cut, color=pale, height=.66); x.barh(i, min(v, m), color=blue, height=.66)
        x.text(cut + 10, i, f"state {s:,}   federal {v:,}", va="center", color=ink)
        if s > m: x.text(m - 34, i, "//", va="center", color="white", weight="bold")
    x.set_yticks(range(len(T)), [r["town"] for r in T]); x.invert_yaxis(); x.set_xticks([]); x.tick_params(length=0); [q.set_visible(False) for q in x.spines.values()]; x.set_xlim(0, 1210)
    x.set_title("New homes allowed in 2025: Stamford, and the ten towns with the largest gaps\nbetween the two counts. All eleven are listed as reporting every month.", loc="left", fontsize=12, color=ink); f.tight_layout(); f.savefig(out, dpi=dpi); print(out)


if __name__ == "__main__": draw(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150)
