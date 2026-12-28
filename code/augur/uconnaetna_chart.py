"""Picture for F401 part E, drawn from the list only. python -m augur.uconnaetna_chart <out.png>"""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from pathlib import Path

t = pd.read_csv(Path(__file__).resolve().parent.parent / "research/ctprice/uconn_list.csv", dtype={"code": str})
S = [("71046", "Chest X-ray"), ("77067", "Mammogram"), ("76700", "Belly ultrasound"), ("70450", "Head CT"), ("70551", "Brain MRI"), ("73721", "Knee MRI"), ("78815", "PET scan")]
f, a = plt.subplots(figsize=(10, 5.8), dpi=160); y = list(range(len(S)))[::-1]
for k, (c, n) in zip(y, S):
    q = t[t.code == c].sort_values("hospital_list_price").iloc[0]; z, h = q.aetna_file_price, q.hospital_posts_for_aetna; assert z == z, c
    a.barh(k + .19, h, .34, color="#d9d9d9"); a.barh(k - .19, z, .34, color="#c8102e"); a.text(h + 40, k + .19, f"${h:,.0f}", va="center", fontsize=11, color="#555"); a.text(z + 40, k - .19, f"${z:,.0f}", va="center", fontsize=11, color="#c8102e", weight="bold")
a.set_yticks(y); a.set_yticklabels([n for _, n in S], fontsize=12); a.set_xlim(0, 4050); a.set_xticks([]); a.tick_params(length=0)
for s in a.spines.values(): s.set_visible(False)
a.set_title("The same hospital, the same insurer, two price files", loc="left", fontsize=17, weight="bold", pad=34)
a.text(0, 1.035, "Grey: the Aetna price in the UConn hospital's file.  Red: the price in Aetna's own file.", transform=a.transAxes, fontsize=11, color="#333")
f.text(.012, .012, "X-ray, mammogram, ultrasound, CT: Aetna's file says 65.9% of the bill, worked out here from the list price. MRI and PET: dollar prices in Aetna's file.", fontsize=8.5, color="#555")
f.tight_layout(rect=(0, .03, 1, 1)); f.savefig(sys.argv[1])
