"""Picture for the finding on used cars (F336).   python -m augur.car_chart   ("table" first writes research/carlife/models.json)"""
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
SHOW = {"TOYOTA PRIUS": "Toyota Prius", "HONDA CR-V": "Honda CR-V", "LEXUS IS250": "Lexus IS 250", "VOLVO XC90": "Volvo XC90", "HONDA ACCORD": "Honda Accord", "TOYOTA COROLLA": "Toyota Corolla", "AUDI A4": "Audi A4", "HONDA CIVIC": "Honda Civic", "TOYOTA RAV4": "Toyota RAV4", "VOLKSWAGEN GOLF": "Volkswagen Golf", "FORD KUGA": "Ford Kuga (Escape)", "SUBARU FORESTER": "Subaru Forester", "VOLKSWAGEN PASSAT": "Volkswagen Passat", "FORD FIESTA": "Ford Fiesta", "FIAT 500": "Fiat 500", "HYUNDAI SANTA FE": "Hyundai Santa Fe", "KIA SPORTAGE": "Kia Sportage", "MAZDA 3": "Mazda 3", "FORD FOCUS": "Ford Focus", "KIA RIO": "Kia Rio", "VOLKSWAGEN JETTA": "Volkswagen Jetta", "HYUNDAI TUCSON": "Hyundai Tucson"}


def table():
    import pandas as pd
    d = {y: pd.read_parquet(f"AUGUR_DATA/mot/models{y}.parquet") for y in (2013, 2019)}; j = d[2019].join(d[2013], rsuffix="_13").sort_values("mean", ascending=False); f = lambda x: None if x != x else round(100 * float(x), 1)
    (R / "research/carlife/models.json").write_text(json.dumps({"columns": ["cars 2019", "points 2019 to 2024", "points 2013 to 2018"], "models": {str(k): [int(r["size"]), f(r["mean"]), f(r["mean_13"])] for k, r in j.iterrows()}}, indent=0)); print(len(j))


def draw(out="public_repo/findings/img/used-cars.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    M = json.loads((R / "research/carlife/models.json").read_text())["models"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    L = sorted(((n, M[k][1]) for k, n in SHOW.items()), key=lambda x: -x[1]); fig, ax = plt.subplots(figsize=(8.4, 7.2), dpi=200)
    for i, (n, v) in enumerate(L):
        ax.barh(-i, v, height=.7, color="#2f6f8f" if v >= 0 else "#c0392b"); ax.text(v + (.35 if v >= 0 else -.35), -i, "0.0" if abs(v) < .05 else f"{v:+.1f}".replace("-", "\u2212"), va="center", ha="left" if v >= 0 else "right", fontsize=10.5, color=INK); ax.text(-13.2, -i, n, ha="right", va="center", fontsize=10.5, color=INK)
    ax.axvline(0, color=INK, lw=.9); ax.set_xlim(-13, 22); ax.set_ylim(-len(L) + .4, .6); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("Same age, same miles: which cars are still on the road five years later", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.98); fig.text(.03, .925, "Percentage points above or below the average car of the same age and miles", fontsize=10, color=SOFT)
    fig.text(.03, .016, "British yearly car tests of January to June 2019, cars of 5 to 12 years, followed to 2024. Models also sold in the US.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.27, right=.98, top=.905, bottom=.05); fig.savefig(R / out); print(out)


if __name__ == "__main__": table() if "table" in sys.argv else draw()
