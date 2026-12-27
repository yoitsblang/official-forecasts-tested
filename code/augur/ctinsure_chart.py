"""Picture for the finding on insurance complaints (F362).   python -m augur.ctinsure_chart [file]"""
import json
import sys

from . import ctinsure as C


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE = "#191919", "#666666", "#c4512d", "#2f6690"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    t = json.loads((C.OUT / "exam.json").read_text(encoding="utf-8"))["table"]
    b = json.loads((C.OUT / "break.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(1, 3, figsize=(12.4, 5.8), dpi=180, gridspec_kw=dict(width_ratios=[1, 1.15, 1.15]))
    a = ax[0]
    for i, k in enumerate(("home", "car")):
        for j, (w, c) in enumerate((("late", BLUE), ("denied", RED))):
            v = 100 * t[f"{k} / {w}"]["money"]
            a.bar(i + (j - .5) * .4, v, width=.37, color=c)
            a.text(i + (j - .5) * .4, v + .5, f"{v:.0f}%", ha="center", fontsize=14, fontweight="bold", color=INK)
    a.set_xticks([0, 1], ["Home", "Car"], fontsize=12, color=INK)
    a.set_yticks([])
    a.set_ylim(0, 40)
    a.text(-.42, 36.5, "claim is late", color=BLUE, fontsize=12, fontweight="bold")
    a.text(-.42, 33.7, "claim was denied", color=RED, fontsize=12, fontweight="bold")
    a.set_title("Complaints that brought money back,\nJanuary 2025 to June 2026", loc="left", fontsize=12, color=INK, pad=10)
    for q, k in zip(ax[1:], ("home", "car")):
        h = b[f"by half year, {k}"]
        x = range(len(h))
        q.plot(x, [100 * v[0] for v in h.values()], color=BLUE, lw=2.6, marker="o", ms=5)
        q.plot(x, [100 * v[2] for v in h.values()], color=RED, lw=2.6, marker="o", ms=5)
        q.set_ylim(0, 40)
        q.set_yticks([0, 10, 20, 30], ["0", "10", "20", "30%"])
        q.set_xticks([0, 2, 4, 6, 8], ["2022", "2023", "2024", "2025", "2026"])
        q.grid(axis="y", color="#e6e6e6", lw=.8)
        q.set_axisbelow(True)
        q.set_title(f"{k.capitalize()} insurance,\nhalf year by half year", loc="left", fontsize=12, color=INK, pad=10)
    for q in ax:
        q.tick_params(length=0, labelsize=11, colors=SOFT)
        [q.spines[s].set_visible(False) for s in ("top", "right", "left")]
    ax[0].tick_params(axis="x", labelsize=12.5, colors=INK)
    fig.suptitle("Complaints to the state bring money back far more often on stuck claims than after a no", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "Complaints by customers to Connecticut's Insurance Department. Source: State of Connecticut open data.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.03, right=.985, top=.78, bottom=.12, wspace=.16)
    fig.savefig(out)


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/insurance-complaints.png")
