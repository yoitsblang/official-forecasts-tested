"""F422: what Connecticut's yearly water reports say about the PFAS limit; picture of the mixed-up names in one of them.
python -m augur.ctwaterreports chart <out.png>"""
import sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
# printed name, state action level printed beside it, highest result printed | the substance with that level and EPA's highest result
ROWS = [("PFPeA", 1800, "5", "PFBA", "5.0"), ("PFHpA", 240, "5.8", "PFHxA", "5.8"), ("PFNA", 16, "6.1", "PFOA", "6.1"),
        ("PFHxS", 760, "3.7", "PFBS", "3.7"), ("PFHpS", 49, "4", "PFHxS", "4.0"), ("PFPeS", 10, "9.5", "PFOS", "9.5")]

def chart(out):
    plt.rcParams["font.family"] = "Segoe UI"; f, a = plt.subplots(figsize=(10, 5.6), dpi=150); a.axis("off"); a.set_xlim(0, 10); a.set_ylim(0, 8.6)
    a.text(0, 8.2, "Meriden's 2025 water report: six PFAS results, six wrong names", fontsize=18, weight="bold")
    for x, t in ((0.2, "Name in the report"), (3.0, "Highest result\nin the report"), (5.4, "Highest result\nin EPA's file"), (7.6, "Name in EPA's file")): a.text(x, 7.0, t, fontsize=11.5, color="#555", va="bottom")
    for i, (n, al, r, e, v) in enumerate(ROWS):
        y = 6.2 - i * 1.02; hot = e in ("PFOA", "PFOS")
        if hot: a.axhspan(y - .45, y + .5, color="#fbe6dc", lw=0)
        c = "#c2410c" if hot else "#222"
        a.text(.2, y, n, fontsize=16, va="center", color=c); a.text(3.6, y, r, fontsize=16, va="center", ha="center", color=c); a.text(6.0, y, v, fontsize=16, va="center", ha="center", color=c); a.text(7.6, y, e, fontsize=16, va="center", weight="bold", color=c)
    a.text(0, .1, "Parts per trillion. Marked: the two with a federal limit of 4.0. Their names appear nowhere in the report's table.\nSources: City of Meriden, 2025 water quality report; EPA, UCMR 5.", fontsize=10, color="#777", va="center")
    f.savefig(out, bbox_inches="tight", facecolor="white")

if __name__ == "__main__" and sys.argv[1:2] == ["chart"]: chart(sys.argv[2])
