"""F710: what Connecticut's law says a state office must put on its website every year, and whether the newest edition is there.

python -m augur.mustpost list    take the yearly posting duties out of the law book, with their full sections
"""
import re, sys, json
import pandas as pd
D = "AUGUR_DATA/mustpost/"
# taken by hand from the 66 raw sentences: a state office, a thing that comes out anew at least every two years,
# and the next edition was due by January 1, 2027. Left out: firms, towns, school boards, colleges, hospitals,
# rules and notices that only come up when something happens, sentences that only mention a web page.
KEEP = """4-9b 4-31d 4-68ee 4a-60g 7-121f 7-334a 7-464c 9-368l 9-368m 10-223k 10-223n 10-227 10-233n 10a-173 12-7c 16-330b 16a-48
17b-340f 19a-7f 19a-127k 19a-754g 19a-754h 19a-755b 19a-490o 19a-490w 20-87a 20-691 21a-70i 22a-1j 22a-424a 22a-903c 22a-905a
22a-905h 22a-905i 28-25b 29-452 54-1t 54-125j 54-301 4-124yy 10-265u 12-7e 19a-59o""".split()


def book():
    d, _ = pd.read_pickle("AUGUR_DATA/lawdates.pkl")
    return d


def text(d, s):
    v = d["sec_" + s]
    t = re.sub(r"\s+", " ", max((x for x in v if isinstance(x, str)), key=len))
    return v[0], re.split(r"\((?:P\.A\.|\d{4}, P\.A\.|1949 Rev)", t)[0].strip()


def main():
    d = book(); raw = pd.read_csv("AUGUR_DATA/lawdates/web_yearly.csv"); out = []
    for s in KEEP:
        ti, t = text(d, s)
        for k, m in enumerate(raw[raw.sec == "sec_" + s].sent):
            out.append({"id": f"{s}{'abc'[k]}" if (raw.sec == "sec_" + s).sum() > 1 else s, "sec": s, "title": str(ti)[:200], "duty": m.strip(), "section": t[:9000]})
    json.dump(out, open(D + "duties.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(out), "duties in", len(KEEP), "sections")
    for x in out: print("-", x["id"], "|", x["title"][:110], "|", len(x["section"]))


if __name__ == "__main__": main()
