"""Picture for the finding on flight connections (F339).   python -m augur.connect_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/flight-connections.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E = json.loads((R / "research/connect/exam2.json").read_text()); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); N = ("0-9", "10-19", "20-29")
    L = [("lands after the departure", "after your next flight should leave"), ("lands 0-19 min before", "up to 20 minutes before"), ("lands 20-34 min before", "20 to 34 minutes before"), ("lands 35-49 min before", "35 to 49 minutes before"), ("lands 50+ min before", "50 minutes before or more")]; W = [E[y]["where"] for y in ("2025", "2026")]; al = sum(w[k][n][1] for w in W for k in w for n in N)
    fig, a = plt.subplots(figsize=(10.6, 4.7), dpi=200)
    for i, (k, t) in enumerate(L):
        n = sum(w[k][b][1] for w in W for b in N); v = 100 * sum(w[k][b][0] * w[k][b][1] for w in W for b in N) / n; a.barh(-i, v, height=.66, color="#c0392b" if i == 0 else "#2f6f8f"); a.text(v + 1, -i, f"{v:.0f}%", va="center", fontsize=13, fontweight="bold", color=INK); a.text(-1.2, -i, t, ha="right", va="center", fontsize=11, color=INK); a.text(1.2, -i, f"{100 * n / al:.0f}% of these close calls", va="center", fontsize=9, color="white")
    a.set_xlim(0, 106); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    fig.suptitle("Only 0 to 29 minutes left on paper: who still makes the connection?", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .855, "By when the plane for the next flight should land, as known when the first flight leaves the gate", fontsize=10.5, color=SOFT)
    fig.text(.03, .025, "US airlines, January 2025 to October 2026, first flight 15 minutes to 5 hours late. Made it: the next flight left 30 minutes or more after arrival at the gate.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.29, right=.985, top=.83, bottom=.08); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
