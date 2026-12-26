"""Picture for the finding on rocket launches (F331).   python -m augur.launch_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/launch-dates.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads((R / "research/launchslip/table.json").read_text()); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    L = [("Launch day itself", "launch day"), ("The day before", "the day before"), ("2 to 3 days ahead", "2-3"), ("4 to 7 days", "4-7"), ("8 to 14 days", "8-14"), ("15 to 30 days", "15-30"), ("31 to 60 days", "31-60"), ("61 to 120 days", "61-120")]
    fig, ax = plt.subplots(figsize=(8.4, 4.5), dpi=200)
    for i, (n, k) in enumerate(L):
        v = T[k]; ax.barh(-i, v[3], height=.68, color="#e4e0d8"); ax.barh(-i, v[1], height=.68, color="#1f5fa8"); ax.text(v[1] - 1, -i, f"{v[1]}%", ha="right", va="center", color="white", fontsize=10.5, fontweight="bold"); ax.text(v[3] + 1, -i, f"{v[3]}%", va="center", color=SOFT, fontsize=10.5); ax.text(-1.5, -i, n, ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(0, 104); ax.set_ylim(-len(L) + .4, .6); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("A launch date is a coin flip two days before", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .885, "Launches on the listed day (blue), and within a week of it (gray), by how far ahead you look", fontsize=10, color=SOFT); fig.text(.03, .02, "Archived copies of Spaceflight Now's schedule, January 2023 to October 2026, against the actual launches. 524 missions.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.22, right=.98, top=.86, bottom=.08); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
