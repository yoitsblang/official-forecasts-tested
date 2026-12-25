"""Picture for the power return finding (F319).   python -m augur.power_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/power-back-by-six.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads((R / "research/poweron/people_exam.json").read_text())["all"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(10, 4.6), dpi=170)
    L = [("The first time\ncustomers see", T["customers_back"], "back by then"), ("The company's\nown measure", T["official"], "back by the automatic time, or within\ntwo hours of the first hand-set one"), ("The last time shown\nbefore it came back", T["last"], "back by then, after all the moves")]
    ax.barh(range(3), [100 * v for _, v, _ in L], color=["#c8472b", "#e2a08f", "#e2a08f"], height=.6); ax.invert_yaxis()
    for i, (_, v, t) in enumerate(L): ax.text(100 * v - 1.5, i, f"{100 * v:.0f}%", va="center", ha="right", fontsize=17, fontweight="bold", color="white" if i == 0 else INK); ax.text(1.5, i, t, va="center", ha="left", fontsize=10, color="white" if i == 0 else INK)
    ax.set_yticks(range(3), [n for n, _, _ in L], fontsize=11.5, color=INK); ax.set_xlim(0, 100); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(length=0)
    fig.suptitle("Same power cuts, three ways to say \"accurate\"", x=.02, ha="left", fontsize=15.5, fontweight="bold", color=INK, y=.975); fig.text(.02, .865, f"Share of customers whose power was back in time. {T['n']:,} unplanned outages in northern California,\nJanuary 2021 to April 2022", fontsize=11, color=SOFT, va="center")
    fig.text(.02, .02, "PG&E's outage map, copied about every ten minutes by Simon Willison (github.com/simonw/pge-outages-pre-2024).", fontsize=9, color=SOFT); fig.subplots_adjust(left=.2, right=.98, top=.79, bottom=.08); fig.savefig(R / out); plt.close(fig)


if __name__ == "__main__": draw()
