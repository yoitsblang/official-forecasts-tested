"""Picture for the finding on FAA ground stops (F316).   python -m augur.groundstops_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/groundstops/tables.json"
NAME = dict(ATL="Atlanta", BOS="Boston", BWI="Baltimore", CLT="Charlotte", DCA="Washington Reagan", DEN="Denver", DFW="Dallas-Fort Worth", EWR="Newark", IAD="Washington Dulles", IAH="Houston Bush", JFK="New York JFK", LAS="Las Vegas", LGA="New York LaGuardia", MCO="Orlando", MIA="Miami", ORD="Chicago O'Hare", PHL="Philadelphia", SFO="San Francisco")


def draw(out="public_repo/findings/img/ground-stops.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    A = json.loads(F.read_text(encoding="utf8"))["airport"]; INK, SOFT, C = "#191919", "#666666", ("#a9c8ee", "#2a78d6", "#e08a2c"); plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 7.02), dpi=200); L = sorted(NAME, key=lambda a: -A[a][0])
    for i, a in enumerate(L):
        free, went, prog, *_ = A[a]; x = 0; k = 100 / (free + went + prog)
        for v, c, ink in zip((free, went, prog), C, (INK, "white", INK)): ax.barh(-i, v * k, left=x, height=.68, color=c, edgecolor="white", linewidth=1); (v >= 3) and ax.text(x + v * k / 2, -i, f"{v}", ha="center", va="center", fontsize=10, color=ink); x += v * k
        ax.text(-1.5, -i, NAME[a], ha="right", va="center", fontsize=11, color=INK)
    x = 0
    for t, c in zip(("Over by the stated end", "Extended", "Turned into a delay program"), C): ax.add_patch(plt.Rectangle((x, .85), 2.2, .5, color=c)); ax.text(x + 3, 1.1, t, ha="left", va="center", fontsize=10, color=INK); x += (34, 18, 0)[("Over by the stated end", "Extended", "Turned into a delay program").index(t)]
    ax.set_xlim(0, 100); ax.set_ylim(-len(L) + .5, 1.6); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("A ground stop has a stated end. What came of it, in 100?", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .915, "First notices that said \"extension probability MEDIUM\" (nine of ten do), 2024 to 2026, 18 large airports", fontsize=10.5, color=SOFT); fig.text(.03, .015, "Source: FAA Air Traffic Control System Command Center advisories. Rounded, so a row can add up to 99 or 101.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.22, right=.98, top=.9, bottom=.045); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
