"""Picture for F408, drawn from EPA's rows only. python -m augur.dmrcopy_chart <permit> <year> <out.png> <title place>"""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from .dmrcopy import D
from .dmrraw import K

NAME = {"50050": "Flow", "00530": "Solids", "80082": "BOD", "00310": "BOD", "00610": "Ammonia", "51040": "E. coli", "00300": "Oxygen", "00400": "pH", "00600": "Nitrogen", "00665": "Phosphorus", "81010": "BOD removed", "81011": "Solids removed", "00545": "Settling solids", "50060": "Chlorine"}


def rows(p, y):
    R = pd.read_pickle(D + "raw_all.pkl"); x = R[(R.EXTERNAL_PERMIT_NMBR == p) & (R.year == y)]; e = sorted(x.MONITORING_PERIOD_END_DATE.unique(), key=lambda s: (s[6:], s)); return x.drop_duplicates(K + ["MONITORING_PERIOD_END_DATE"]).pivot_table(index=K, columns="MONITORING_PERIOD_END_DATE", values="DMR_VALUE_NMBR", aggfunc="first")[e]


if __name__ == "__main__":
    m = rows(sys.argv[1], int(sys.argv[2])); c = pd.read_csv(D + "copies2.csv"); r = c[(c.permit == sys.argv[1]) & (c.year == int(sys.argv[2]))].iloc[0]
    if len(sys.argv) < 4: print(m.reset_index(level=[0, 3]).to_string()); raise SystemExit
    cols = list(m.columns); i = cols.index(r.a); cols = cols[max(0, i - 2):i + 4]; m = m[cols].dropna(); pick = [int(v) for v in sys.argv[5].split(",")]; lab = sys.argv[6].split("|"); m = m.iloc[pick]; assert len(lab) == len(m) and (m[r.a] == m[r.b]).all()
    f, a = plt.subplots(figsize=(10, 5.8), dpi=160); a.axis("off"); a.set_xlim(0, 10); n = len(m); a.set_ylim(-.6, n + .75); xs = [4.25 + 5.4 * j / (len(cols) - 1) for j in range(len(cols))]; j = cols.index(r.a); a.axvspan(xs[j] - .5, xs[j + 1] + .5, color="#fbe3e6", lw=0, ymin=.0, ymax=1)
    for x, d in zip(xs, cols): a.text(x, n + .2, pd.Timestamp(d).strftime("%B"), ha="center", fontsize=13, weight="bold", color="#c8102e" if d in (r.a, r.b) else "#333")
    for k, (l, v) in enumerate(zip(lab, m.values)):
        yy = n - 1 - k + .3; a.text(0, yy, l, fontsize=12, va="center", color="#333")
        for x, d, q in zip(xs, cols, v): a.text(x, yy, f"{float(q):,.10g}", ha="center", va="center", fontsize=12, color="#c8102e" if d in (r.a, r.b) else "#666", weight="bold" if d in (r.a, r.b) else "normal")
    f.suptitle("One sewage plant, six monthly pollution reports", x=.03, ha="left", fontsize=17, weight="bold"); f.text(.03, .885, sys.argv[4], fontsize=11, color="#333")
    f.text(.03, .02, f"EPA discharge monitoring file, fiscal year {sys.argv[2]}, permit {sys.argv[1]}. All {r['all']} numbers of the two months are the same; {n} are shown.", fontsize=8.5, color="#555"); f.subplots_adjust(left=.03, right=.98, top=.86, bottom=.06); f.savefig(sys.argv[3])
