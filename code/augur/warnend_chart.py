"""Picture for the weather warning finding (F322).   python -m augur.warnend_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/warnend/tables.json"
NAME = {"FA.W": "Flood warning (not a river)", "FL.W": "River flood warning", "SV.W": "Severe thunderstorm warning", "FF.W": "Flash flood warning", "TO.W": "Tornado warning", "FG.Y": "Dense fog advisory", "CF.Y": "Coastal flood advisory", "WW.Y": "Winter weather advisory", "WI.Y": "Wind advisory", "HT.Y": "Heat advisory", "WS.W": "Winter storm warning", "HW.W": "High wind warning", "FZ.W": "Freeze warning"}


def draw(out="public_repo/findings/img/warning-ends.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads(F.read_text(encoding="utf8"))["still"]; INK, SOFT, BLUE = "#191919", "#666666", "#2a78d6"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 6.2), dpi=200); L = sorted(T.items(), key=lambda x: -x[1]["still"])
    for i, (k, r) in enumerate(L):
        y = -i; ax.barh(y, 100 * r["still"], height=.62, color=BLUE); ax.text(-1, y, NAME[k], ha="right", va="center", fontsize=11.5, color=INK); ax.text(100 * r["still"] + 1, y, f"{100 * r['still']:.0f}%", ha="left", va="center", fontsize=11.5, fontweight="bold", color=INK)
    ax.set_xlim(0, 52); ax.set_ylim(-len(L) + .4, .7); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("The warning has a time. Is it over by then?", x=.03, ha="left", fontsize=15.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .895, "Share of counties still under such a warning, or under the next one within 30 minutes,\nafter the time first named.", fontsize=10.5, color=SOFT, va="center"); fig.text(.03, .02, "US National Weather Service notices, January 1, 2022 to December 20, 2026, per county or forecast zone. Archive: Iowa State University.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.32, right=.97, top=.85, bottom=.06); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
