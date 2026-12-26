"""Picture for the finding on complaints and money back (F330).   python -m augur.moneyback_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/moneyback/exam.json"
NAME = {"BANK OF AMERICA, NATIONAL ASSOCIATION": "Bank of America", "CITIBANK, N.A.": "Citibank", "CITIZENS FINANCIAL GROUP, INC.": "Citizens", "TD BANK US HOLDING COMPANY": "TD Bank", "HUNTINGTON NATIONAL BANK, THE": "Huntington", "Paypal Holdings, Inc": "PayPal", "NAVY FEDERAL CREDIT UNION": "Navy Federal", "PNC Bank N.A.": "PNC", "JPMORGAN CHASE & CO.": "Chase", "UNITED SERVICES AUTOMOBILE ASSOCIATION": "USAA", "WELLS FARGO & COMPANY": "Wells Fargo", "ALLY FINANCIAL INC.": "Ally",
        "SOFI TECHNOLOGIES, INC.": "SoFi", "Chime Financial Inc": "Chime", "TRUIST FINANCIAL CORPORATION": "Truist", "U.S. BANCORP": "U.S. Bank", "CAPITAL ONE FINANCIAL CORPORATION": "Capital One", "Block, Inc.": "Block (Cash App)", "GOLDMAN SACHS BANK USA": "Goldman Sachs"}


def draw(out="public_repo/findings/img/moneyback.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    A = json.loads(F.read_text(encoding="utf8"))["alike"]["Bank account"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); L = sorted((k for k in A if k in NAME), key=lambda k: -A[k]["y2026"][2]); fig, ax = plt.subplots(figsize=(8.4, .36 * len(L) + 1.7), dpi=200); top = 42
    for i, k in enumerate(L):
        v, o = 100 * A[k]["y2026"][2], 100 * A[k]["y2025"][2]; ax.barh(-i, v, height=.62, color="#c0392b" if i < 3 else "#d9a39c"); ax.plot([o, o], [-i - .4, -i + .4], color=INK, lw=2); ax.text(max(v, o) + .6, -i, f"{v:.0f}%" if v >= 1 else "under 1%", va="center", fontsize=11, color=INK); ax.text(-.6, -i, NAME[k], ha="right", va="center", fontsize=11, color=INK)
    ax.set_xlim(0, top); ax.set_ylim(-len(L) + .4, .6); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("You complain about your bank account. Do you get money?", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .905, "Complaints closed with money, January to August 2026, as if every company had the same mix of problems. Black line: 2025", fontsize=9.8, color=SOFT); fig.text(.03, .015, "Source: Consumer Financial Protection Bureau. Companies with 600 or more complaints about bank accounts. As reported by the company.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.2, right=.98, top=.88, bottom=.05); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
