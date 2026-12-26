"""Tables and picture for the finding on car recalls (F329).   python -m augur.recalls_chart"""
import json
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[1]; F = R / "research/recalls/tables.json"
NAME = {"AIR BAGS": "Air bags", "BACK OVER PREVENTION": "Backup camera", "ELECTRICAL SYSTEM": "Electrical system", "ENGINE": "Engine", "EXTERIOR LIGHTING": "Outside lights", "FORWARD COLLISION AVOIDANCE": "Automatic braking", "FUEL": "Fuel or electric drive", "LANE DEPARTURE": "Lane keeping", "LATCHES/LOCKS/LINKAGES": "Doors, latches, locks",
        "PARKING BRAKE": "Parking brake", "POWER TRAIN": "Transmission, power train", "SEAT BELTS": "Seat belts", "SEATS": "Seats", "SERVICE BRAKES": "Brakes", "STABILITY CONTROL": "Stability control", "STEERING": "Steering", "STRUCTURE": "Body, hood, frame", "SUSPENSION": "Suspension", "VEHICLE SPEED CONTROL": "Accelerator, speed control", "VISIBILITY": "Windows, wipers, mirrors", "WHEELS": "Wheels"}


def tables():
    Z = pd.read_parquet("AUGUR_DATA/recalls/exam_rows.parquet"); s = lambda k: {str(i): [int(v["size"]), int(v["sum"]), round(100 * v["mean"], 2)] for i, v in Z.groupby(k, observed=True).y.agg(["size", "sum", "mean"]).iterrows()}
    T = dict(what="group: [car-and-part cases, recalled within 12 months, percent]", part=s("part"), age=s(pd.cut(Z.S.dt.year - Z.yr, [-9, 0, 1, 2, 3, 5, 8, 12, 20], labels=["0 or newer", "1", "2", "3", "4-5", "6-8", "9-12", "13-20"])), complaints=s(pd.cut(Z.n12, [-1, 2, 4, 9, 19, 49, 99, 1e9], labels=["0-2", "3-4", "5-9", "10-19", "20-49", "50-99", "100+"])))
    F.write_text(json.dumps(T, indent=1)); print(json.dumps(T))


def draw(out="public_repo/findings/img/recalls.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    A = json.loads(F.read_text(encoding="utf8"))["part"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); L = sorted((k for k in A if k in NAME and A[k][0] >= 400), key=lambda k: -A[k][2]); fig, ax = plt.subplots(figsize=(8.4, .36 * len(L) + 1.5), dpi=200); top = max(A[k][2] for k in L)
    for i, k in enumerate(L): v = A[k][2]; ax.barh(-i, v, height=.66, color="#c0392b" if i < 3 else "#d9a39c"); ax.text(v + top * .012, -i, f"{v:.0f}%" if v >= 1 else "under 1%", va="center", fontsize=11, color=INK); ax.text(-top * .015, -i, NAME[k], ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(0, top * 1.1); ax.set_ylim(-len(L) + .4, .6); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("Owners complain about a part. Is it recalled within a year?", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .905, "Share of cases (one part of one make, model and year with three or more complaints), 2023 to 2026", fontsize=10.5, color=SOFT); fig.text(.03, .015, "Source: NHTSA complaints and recalls. Parts with at least 400 cases. Exploding air bag inflators left out.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.27, right=.98, top=.88, bottom=.05); fig.savefig(R / out); print(out)


if __name__ == "__main__": tables(); draw()
