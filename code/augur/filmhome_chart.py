"""Picture for the theater-to-home finding (F321).   python -m augur.filmhome_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/filmhome/tables.json"


def draw(out="public_repo/findings/img/theater-to-home.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads(F.read_text(encoding="utf8"))["studios"]; INK, SOFT, BLUE = "#191919", "#666666", "#2a78d6"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 6), dpi=200); L = sorted(T.items(), key=lambda x: (x[1]["middle"], x[1]["p90"]))
    for i, (n, r) in enumerate(L):
        y = -i; ax.plot([r["p10"], r["p90"]], [y, y], color=BLUE, alpha=.28, lw=9, solid_capstyle="round"); ax.plot(r["middle"], y, "o", ms=12, color=BLUE, mec="white", mew=1.6); ax.text(-2, y, n, ha="right", va="center", fontsize=11.5, color=INK); ax.text(134, y, f"{r['middle']:.0f} days", ha="right", va="center", fontsize=11.5, fontweight="bold", color=INK)
    ax.set_xlim(0, 134); ax.set_ylim(-len(L) + .4, .7); ax.set_yticks([]); ax.set_xticks([0, 20, 40, 60, 80, 100], ["opening", "20 days", "40", "60", "80", "100"], fontsize=10, color=SOFT); ax.grid(axis="x", color="#e8e8e8", lw=.8); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(length=0)
    fig.suptitle("From the theater to your couch, by studio", x=.03, ha="left", fontsize=15.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .892, "Days until a film can be rented or bought online. Dot: the middle film. Bar: 8 of 10 films.", fontsize=10.5, color=SOFT); fig.text(.03, .02, "Studios with at least 10 of the 298 films that made $5 million or more in US theaters, opened January 2024 to September 2026. Dates: dvdsreleasedates.com.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.285, right=.965, top=.86, bottom=.1); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
