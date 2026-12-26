"""Picture for the finding on lease ends (F337).   python -m augur.lease_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
NICE = {"FORD|BRONCO SPORT": "Ford Bronco Sport", "GM|XT5": "Cadillac XT5", "NISSAN|SENTRA": "Nissan Sentra", "GM|ENCORE GX": "Buick Encore GX", "GM|TERRAIN": "GMC Terrain", "FORD|ESCAPE": "Ford Escape", "FORD|EXPLORER": "Ford Explorer", "GM|EQUINOX": "Chevrolet Equinox", "GM|TRAVERSE": "Chevrolet Traverse", "FORD|EDGE": "Ford Edge", "GM|BLAZER": "Chevrolet Blazer", "NISSAN|PATHFINDER": "Nissan Pathfinder", "FORD|F-150": "Ford F-150", "GM|SILVERADO": "Chevrolet Silverado", "WORLD|TUNDRA 4X4": "Toyota Tundra 4x4", "NISSAN|ROGUE AWD": "Nissan Rogue AWD", "FORD|MACH E": "Ford Mustang Mach-E", "GM|LYRIQ - EV": "Cadillac Lyriq (electric)", "GM|EQUINOX - EV": "Chevrolet Equinox EV", "GM|BLAZER - EV": "Chevrolet Blazer EV"}


def draw(out="public_repo/findings/img/lease-end.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    F = json.loads((R / "research/leaseend/exam.json").read_text())["facts"]; Y = F["returned, by year"]; M = F["models"]["2026"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 6.8), dpi=200, gridspec_kw={"width_ratios": [1, 1.5]}); ys = [str(y) for y in range(2018, 2027)]
    for i, y in enumerate(ys): v = 100 * Y[y]["worth_more"]; a.barh(-i, v, height=.68, color="#2f6f8f"); a.text(v + 1.5, -i, f"{v:.0f}%", va="center", fontsize=10.5, color=INK); a.text(-3, -i, y, ha="right", va="center", fontsize=10.5, color=INK)
    a.set_xlim(0, 95); a.set_ylim(-len(ys) + .4, .6); a.set_title("Returned cars worth at least $500\nmore than the buyout price", loc="left", fontsize=11, color=INK)
    L = sorted(((n, 100 * M[k][1]) for k, n in NICE.items()), key=lambda x: -x[1])
    for i, (n, v) in enumerate(L): b.barh(-i, v - 100, left=100, height=.68, color="#2f6f8f" if v >= 100 else "#c0392b"); b.text(v + (1 if v >= 100 else -1), -i, f"${v:.0f}", va="center", ha="left" if v >= 100 else "right", fontsize=9.5, color=INK); b.text(51, -i, n, ha="right", va="center", fontsize=9.5, color=INK)
    b.axvline(100, color=INK, lw=.9); b.set_xlim(52, 124); b.set_ylim(-len(L) + .4, .6); b.set_title("Average sale price for every $100 of buyout price,\nleases that ended in 2026", loc="left", fontsize=11, color=INK)
    for x in (a, b): x.set_xticks([]); x.set_yticks([]); [s.set_visible(False) for s in x.spines.values()]
    fig.suptitle("The end of a car lease: is the car worth more than the price in the contract?", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.98)
    fig.text(.03, .016, "Leases of Ford, GM, Nissan and World Omni (Toyota) in public trusts, SEC filings. 2026: January to August.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.075, right=.985, top=.85, bottom=.055, wspace=.52); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
