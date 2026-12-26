"""Picture for the finding on refused care (F333).   python -m augur.denied_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/denied/exam.json"
NAME = {"weight or diabetes shots (Wegovy and its kind)": "Weight and diabetes shots", "knee gel shots": "Gel shots for the knee", "continuous glucose monitor": "Glucose monitor", "migraine drugs": "Migraine medicine", "residential treatment": "Residential treatment", "magnetic brain stimulation (TMS)": "Brain stimulation (TMS)", "antibody infusions (IVIG)": "Antibody infusions", "genetic test": "Genetic test", "autism therapy (ABA)": "Autism therapy", "proton beam": "Proton beam", "opioid pain drugs": "Opioid pain medicine", "physical therapy": "Physical therapy", "skilled nursing": "Skilled nursing stay", "power wheelchair or scooter": "Power wheelchair", "lipoprotein test": "Lipoprotein test"}


def draw(out="public_repo/findings/img/denied-care.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads(F.read_text(encoding="utf8")); A = {k: v for k, v in J["asks"].items() if v["now"][0] >= 25}; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); L = sorted(A, key=lambda k: -A[k]["now"][1]); fig, ax = plt.subplots(figsize=(8.4, .36 * len(L) + 1.7), dpi=200)
    for i, k in enumerate(L):
        v, o = 100 * A[k]["now"][1], 100 * A[k]["before"][1]; ax.barh(-i, v, height=.62, color="#c0392b" if v >= 80 else "#d9a39c"); ax.plot([o, o], [-i - .4, -i + .4], color=INK, lw=2); ax.text(max(v, o) + 1.4, -i, f"{v:.0f}%", va="center", fontsize=11, color=INK); ax.text(-1.4, -i, NAME.get(k, k), ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(0, 108); ax.set_ylim(-len(L) + .4, .6); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("The insurer said no. The patient asked for an outside review.", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .905, "Share the patient won, California, 2023 to early 2026. Black line: 2018 to 2022", fontsize=9.8, color=SOFT); fig.text(.03, .015, "Source: California Department of Managed Health Care. 27 to 1,689 cases per bar.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.29, right=.98, top=.88, bottom=.05); fig.savefig(R / out); print(out, min(A[k]["now"][0] for k in L), max(A[k]["now"][0] for k in L), len(L))


if __name__ == "__main__": draw()
