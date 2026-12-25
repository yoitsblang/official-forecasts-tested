"""Picture for the drug shortage finding (F313).   python -m augur.drug_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/drug-shortage-dates.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    O = json.loads((R / "research/drugshort/curve.json").read_text()); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=150); D = [0, 14, 30, 45, 60, 90, 120, 180, 270, 365]
    for k, c in (("2022 to 2026", "#257de0"), ("2019 to 2021", "#f47230")):
        v = [O[k]["all"][str(d)] for d in D]; ax.plot(D, v, color=c, lw=2, marker="o", ms=7, mec="white", mew=1.5, clip_on=False); ax.text(373, v[-1], f"{v[-1]}%  promised\n{k}", va="center", fontsize=11, color=INK)
        for d in ((0, 45, 180) if k == "2022 to 2026" else (45, 180)): ax.text(d - 5, v[D.index(d)] + (4 if d else 0), f"{v[D.index(d)]}%", ha="right", va="center", fontsize=11, color=INK)
    ax.text(-5, O["2019 to 2021"]["all"]["0"], f"{O['2019 to 2021']['all']['0']}%", ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(-22, 455); ax.set_ylim(0, 100); ax.set_xticks([0, 45, 90, 180, 270, 365], ["promised\nday", "45 days\nlater", "90", "180", "270", "365"], fontsize=10.5, color=SOFT); ax.set_yticks([0, 25, 50, 75, 100], ["0", "25%", "50%", "75%", "100%"], fontsize=10.5, color=SOFT); ax.grid(axis="y", color="#e4e4e4", lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("Missing medicines come back later than their makers say", x=.02, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.02, .895, "Share of packages listed as available again at least once, by days after the first promised date", fontsize=11, color=SOFT)
    fig.text(.02, .015, "FDA drug shortage list, 150 copies kept by the Internet Archive. The older copies are further apart, so part of the difference between the lines is not real.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .035, 1, .88)); fig.savefig(R / out, facecolor="white"); print(out)


if __name__ == "__main__": draw()
