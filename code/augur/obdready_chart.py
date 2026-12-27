"""Picture for the finding on car inspections after a new battery or a cleared code (F365).   python -m augur.obdready_chart [file]"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "research/obdready"
NAME = {"MERCEDES-BENZ": "Mercedes", "BMW": "BMW", "GMC": "GMC", "RAM": "Ram", "VOLKSWAGEN": "Volkswagen", "LAND ROVER": "Land Rover"}


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, GREY = "#191919", "#666666", "#c4512d", "#2f6690", "#aab4bb"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    p, e = (json.loads((R / f"{n}.json").read_text(encoding="utf-8")) for n in ("practice", "exam"))
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 8), dpi=180, gridspec_kw=dict(width_ratios=[1, 1.25]))
    K = list(e["curve"])[:9]
    for i, k in enumerate(K):
        v = e["curve"][k][1]; a.barh(i, v, height=.68, color=RED if v > 10 else GREY); a.text(v + 1.2, i, f"{v:.0f}%", va="center", fontsize=13, fontweight="bold", color=INK)
    a.set_yticks(range(len(K)), [k.replace("-", " to ") + (" miles" if i == 0 else "") for i, k in enumerate(K)], fontsize=11.5, color=INK); a.invert_yaxis(); a.set_xlim(0, 96)
    a.set_title("All cars: turned away as \"not ready\",\nby miles driven since the memory was wiped", loc="left", fontsize=12, color=INK, pad=10)
    M = sorted(e["makes"].items(), key=lambda t: t[1]["m90"])
    for i, (m, d) in enumerate(M):
        v = d["m90"]; q = p["makes"].get(m, {}).get("m90"); b.barh(i, v, height=.66, color=RED if v >= 180 else BLUE if v <= 65 else GREY); b.text(max(v, q or 0) + 5, i, f"{round(v, -1):.0f}", va="center", fontsize=10.5, color=INK, fontweight="bold")
        if q: b.plot([q, q], [i - .33, i + .33], color=INK, lw=1.8)
    b.set_yticks(range(len(M)), [NAME.get(m, m.title()) for m, _ in M], fontsize=10.5, color=INK); b.invert_yaxis(); b.set_xlim(0, 370)
    b.set_title("Miles until nine of ten cars are ready, by make\n(black mark: the same count half a year earlier)", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b):
        q.set_xticks([]); q.tick_params(length=0); [q.spines[w].set_visible(False) for w in ("top", "right", "bottom")]
    fig.suptitle("New battery or cleared code? How far to drive before the car can pass inspection", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "920,371 first inspections of gasoline cars, model year 2001 and newer, New Jersey, July to December 2025. Source: State of New Jersey open data.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.105, right=.985, top=.85, bottom=.06, wspace=.24)
    fig.savefig(out)


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/car-inspection.png")
