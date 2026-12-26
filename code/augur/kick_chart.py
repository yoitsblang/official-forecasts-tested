"""Picture for the finding on Kickstarter tips (F334).   python -m augur.kick_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; T = R / "research/kick/tips.json"
NAME = [("goal half as high", "Goal half as high"), ("30 days instead of 60", "30 days instead of 60"), ("morning (6 to 11) instead of afternoon or evening (15 to 23), US", "Start in the morning, not\nafternoon or evening"), ("Tuesday instead of the weekend", "Start on Tuesday,\nnot on the weekend"), ("draft of 30 days or more instead of 7 or less", "Prepare a month or more,\nnot a week or less")]


def draw(out="public_repo/findings/img/crowdfunding-tips.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads(T.read_text(encoding="utf8"))["2024-2026"]; INK, SOFT, A, B = "#191919", "#666666", "#c9b28f", "#1757ac"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 5.2), dpi=200); ax.axvline(0, color=INK, lw=1)
    for i, (k, n) in enumerate(NAME):
        for who, dy, c in (("different people", .17, A), ("all", -.17, B)):
            _, _, v, e = J[f"{k} | {who}"]; ax.plot([v - e, v + e], [-i + dy] * 2, color=c, lw=3, solid_capstyle="round"); ax.plot(v, -i + dy, "o", color=c, ms=9); ax.text(max(v + e, 0) + 1.1, -i + dy, f"{int(v + (.5 if v > 0 else -.5)):+d}".replace("-", "\u2212").replace("+0", "0").replace("\u22120", "0"), va="center", fontsize=11, color=INK)
        ax.text(-12, -i, n, ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(-11, 34); ax.set_ylim(-len(NAME) + .45, .6); ax.set_yticks([]); ax.set_xticks([-10, 0, 10, 20, 30]); ax.tick_params(length=0, labelsize=9.5, colors=SOFT); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("Kickstarter tips: most shrink to nothing for the same creator", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .888, "Change in the chance to reach the goal, in points.", fontsize=10, color=SOFT); fig.text(.43, .888, "\u25cf different people", fontsize=10, color="#9a7f55", fontweight="bold"); fig.text(.62, .888, "\u25cf the same creator, one campaign to the next", fontsize=10, color=B, fontweight="bold"); fig.text(.03, .02, "65,500 campaigns, April 2024 to June 2026. Lines: 95% range. Source: Web Robots crawls of public pages.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.31, right=.98, top=.86, bottom=.12); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
