"""F420: Connecticut lemon law decisions. Redo the refund arithmetic printed in each one.
python -m augur.lemonlaw parse | sum      (texts of the scans in AUGUR_DATA/lemon/txt, private: they name people)"""
import re, sys, json
from pathlib import Path
from .paths import DATA
import pandas as pd
D = DATA / "lemon"
NUM = r"\d{1,3}(?:[.,]\d{3})*(?:\.\d{2})?|\d+(?:\.\d{2})?"

def tidy(t):
    t = re.sub(r"\$\s+", "$", t)
    t = re.sub(r"(\$\d{1,3})\s*,\s*(\d{3})", r"\1,\2", t); t = re.sub(r"(\$\d{1,3}) (\d{3}\.\d{2})", r"\1,\2", t)
    return re.sub(r"(\$[\d,]+)\s*\.\s*(\d{2})\b", r"\1.\2", t)

def money(s):
    s = s.replace("$", "").strip(" .,")
    m = re.fullmatch(r"(\d{1,3}(?:[.,]\d{3})+|\d+)(?:[.,](\d{2}))?", s)
    return float(re.sub(r"[.,]", "", m[1]) + "." + (m[2] or "00")) if m else None

def dollars(t): return [money(x) for x in re.findall(r"\$[\d.,]+", t) if money(x) is not None]
def miles(s):
    v = money(s); return None if v is None else v

def one(t):
    t = tidy(t); r = {}; low = t.lower()
    r["lease"] = bool(re.search(r"leased vehicle|all lease payments", low)); r["negeq"] = "negative equity" in low[low.rfind("total refund award"):] if "total refund award" in low else False
    r["ineligible"] = bool(re.search(r"do not find the vehicle eligible|sustain the manufacturer's objection|vehicle is ineligible", low)); r["not_serious"] = bool(re.search(r"did not present\s+(?:sufficiently\s+)?(?:substantial|sufficient)\s+evidence", low))
    r["lawyer_fee"] = [money(q) for q in re.findall(r"(?is)attorney'?s?'?\s+fees?[^$]{0,25}(\$[\d.,]+)", t)]
    r["kind"] = ("replacement" if re.search(r"replacement award", low) else "") + ("refund" if re.search(r"refund award", low) else "")
    r["denied"] = bool(re.search(r"hold for the manufacturer|no award|no action|find(?:s)? (?:in favor of|for) the manufacturer|decision is for the manufacturer", low))
    r["for_buyer"] = bool(re.search(r"hold for the consumer|find(?:s)? (?:in favor of|for) the consumer", low))
    i = max(low.rfind("refund award", 0, low.rfind("allowance for use")) if "allowance for use" in low else -1, 0); a = t[i:]
    m = re.search(r"(?is)as\s+delivered,?\s+(?:\([^)]{0,90}\)\s*|not including[^$]{0,60}?,\s*)?(?:was|is)\s*:?\s*(\$?\d[\d.,]*(?: \d{3}\.\d{2})?)", a); r["price"] = money(m[1].replace(" ", ",")) if m else None
    m = re.search(r"(?is)shall be\s*:?\s*(\$[\d.,]+)", a); r["allow"] = money(m[1]) if m else None
    if r["allow"] is None and re.search(r"(?is)shall be\s*:?\s*\$?\s*(?:finance|$)", a[a.lower().find("allowance (red"):][:260]): r["allow"] = 0.0      # box "not reduced" ticked, amount left blank
    k = re.search(r"(?is)calculated(.*?)120[.,]\s?000", a); r["milestext"] = re.sub(r"\s+", " ", k[1])[:600] if k else None
    r["miles"] = [v for v in (money(x) for x in re.findall(r"(?<![\d$.,])(\d{1,3}[.,]\d{3}|\d{1,3})(?=\s*(?:-|miles|mile|\)))", r["milestext"] or "")) if v] 
    x = re.search(r"(?is)additional expenses(.*?)total refund award", a); r["extras"] = dollars(re.sub(r"(?is)\(?[\d.]+\s*(?:hrs?|hours?)\.?\s*[x×@]?\s*(?:at\s*)?\$[\d.,]+|[x×]\s*\$[\d.,]+|\$[\d.,]+\s*(?:/|per )\s*h(?:r|our)\w*", " ", x[1])) if x else []; r["extratext"] = re.sub(r"\s+", " ", x[1])[:900] if x else None
    m = re.search(r"(?is)total\s+refund\s+amount\s+is\s*:?\s*(\$[\d.,]+)", a); r["total"] = money(m[1]) if m else None
    if r["price"] and r["allow"] is not None:
        r["implied"] = round(r["allow"] * 120000 / r["price"], 1)
        best = [v for v in r["miles"] + [abs(p - q) for p in r["miles"] for q in r["miles"]] if v]
        r["gap_allow"] = round(min((r["allow"] - r["price"] * v / 120000 for v in best), key=abs), 2) if best else None
    if r["price"] and r["total"]: r["gap_total"] = round(r["total"] - (r["price"] - (r["allow"] or 0) + sum(r["extras"])), 2)
    return r

def story(t):
    """What the text says about the hearing itself."""
    t = re.sub(r"\s+", " ", re.sub(r"=== page \d+", "", t)); r = {}; first = t[:9000]
    r["no_contest"] = bool(re.search(r"(?i)(?:not contest\w*|not disput\w*|uncontested|conced\w+|admit\w+|agreed to|stipulat\w+|consent\w+)[^.]{0,130}?liability|liability[^.]{0,60}(?:not (?:being )?contested|uncontested|was conceded)", first))
    r["buyer_lawyer"] = bool(re.search(r"(?i)consumers?,? (?:was|were|appeared|is|are)[^.]{0,60}(?:represented by|with|through|by) (?:legal counsel|counsel|attorney)|attorney [A-Z][\w.]+(?: [A-Z][\w.]*){0,3},? (?:appeared|represented|who represented)[^.]{0,30} consumer|counsel for the consumer|consumers?'?s?'? (?:attorney|counsel|legal counsel)", t))
    r["drive_ordered"] = bool(re.search(r"(?i)test drive (?:was|is|of the vehicle was|and (?:vehicle )?inspection (?:was|were)) (?:therefore |then |also )?(?:ordered|performed by the state|conducted by the state)|ordered (?:a|that a) test drive", t)) 
    m = re.search(r"(?i)repair date miles defect(.*?)(?:the above defect|\bB\.? The Vehicle|out of service)", t); r["visits"] = len(re.findall(r"\d{1,2}\s?[-/]\s?\d{1,2}\s?[-/]\s?\d{2,4}", m[1])) if m else None
    return r

def parse():
    R = []
    for f in sorted((D / "txt").glob("*.txt")): t = f.read_text(encoding="utf8"); R.append(dict(case=f.stem, **one(t), **story(t)))
    d = pd.DataFrame(R).set_index("case"); h = json.loads((D / "settled.json").read_text(encoding="utf8"))      # read by hand after the second count differed (private: case numbers)
    d.loc[h["no_contest"], "no_contest"] = True; d.loc[h["buyer_lawyer"], "buyer_lawyer"] = True; d.loc[h["bought"], "lease"] = False
    for k, v in h["kind"].items(): d.loc[k, "kind"] = v
    for k, v in h["price"].items(): d.loc[k, "price"] = v
    d = d.reset_index(); d.to_pickle(D / "parsed.pkl"); return d

# read by hand where the wording has no "first", "second" and so on: which repair visit the miles stop at
BY_HAND = json.loads((D / "by_hand.json").read_text(encoding="utf8")) if (D / "by_hand.json").exists() else {}

def upto(t):
    """The point up to which the award counts the miles."""
    t = (t or "").lower()
    if re.search(r"divided by|dividing|one-half|date of purchase \([\d,. ]+miles\), yielding", t): return "something else"
    if re.search(r"request for arbitration|hearing|present mileage|surrender", t): return "the claim or the hearing"
    m = [{"initial": "first"}.get(x, x) for x in re.findall(r"(first|initial|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|last|final)[^.]{0,45}?(?:repair|visit|service|attempt)", t)]
    if len(set(m)) > 1: return "something else"
    return "the first repair visit" if m and m[0] == "first" else "a later repair visit" if m else "?"

def sums():
    d = parse(); every = len(d); letter = d.case.map(lambda c: bool(re.search(r"(?i)addendum to arbitration|amendment to decision", (D / "txt" / f"{c}.txt").read_text(encoding="utf8")[:900]))) & (d.kind == ""); d = d[~letter]      # two files hold only a later correction
    d["won"] = d.kind != ""; y = d.case.str[:4].astype(int); r = d[d.kind.str.contains("refund")]; b = r[~r.lease]; q = b[b.price.notna() & b.allow.notna()].copy()
    q["upto"] = ["nothing taken off" if a == 0 else BY_HAND.get(c) or upto(t) for c, a, t in zip(q.case, q.allow, q.milestext)]
    x = d[~d.no_contest]; n = lambda v: int(v.sum())
    o = dict(files=every, correction_letters=every - len(d), decisions=len(d), won=n(d.won), lost=n(~d.won), lost_not_eligible=n(~d.won & d.ineligible), maker_didnt_contest=n(d.no_contest), of_those_won=n(d.no_contest & d.won), contested=len(x), contested_won=n(x.won),
             since_2024=dict(decisions=n(y >= 2024), maker_didnt_contest=n((y >= 2024) & d.no_contest), won=n((y >= 2024) & d.won)), contested_with_lawyer=n(x.buyer_lawyer), of_those_won_=n(x.buyer_lawyer & x.won), contested_without_lawyer=n(~x.buyer_lawyer), of_those_won__=n(~x.buyer_lawyer & x.won),
             bought_refunds=len(b), read=len(q), miles_counted_up_to=q.upto.value_counts().to_dict(), median_deduction=float(q[q.allow > 0].allow.median()), leased_refunds=n(r.lease), replacements=n(d.kind == "replacement"))
    return o, q

def chart(out="public_repo/findings/img/lemon-law.png"):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    o = json.loads(Path("research/lemonlaw/audit.json").read_text(encoding="utf8")); c = o["miles_counted_up_to"]
    k = ["nothing taken off", "the first repair visit", "a later repair visit", "something else", "the claim or the hearing"]; v = [c.get(x, 0) for x in k]; N = sum(v)
    lab = ["Nothing taken off, full price back", "Miles up to the first repair visit", "Miles up to a later repair visit", "Another way of counting", "Miles up to the claim or the hearing"]
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 13}); fig, a = plt.subplots(figsize=(11, 4.9)); i = list(range(len(k)))[::-1]
    a.barh(i, v, color=["#D9541E"] + ["#3E6A93"] * 4, height=.62)
    for j, w in zip(i, v): a.text(w + .8, j, f"{w}", va="center", fontweight="bold", color="#222")
    a.set_yticks(i); a.set_yticklabels(lab); a.set_xticks([]); a.tick_params(length=0); a.set_xlim(0, max(v) * 1.1)
    for s in a.spines.values(): s.set_visible(False)
    fig.text(.012, .93, "What lemon law buyers in Connecticut paid for the miles they drove", fontweight="bold", fontsize=16)
    fig.text(.012, .025, f"{N} refunds for bought cars, state arbitration decisions 2018 to 2026. Source: Connecticut Department of Consumer Protection.", color="#777", fontsize=10)
    fig.subplots_adjust(left=.33, right=.98, top=.88, bottom=.09); fig.savefig(out, dpi=138)

if __name__ == "__main__":
    if sys.argv[1:] == ["chart"]: chart(); sys.exit()
    o, q = sums(); Path("research/lemonlaw/audit.json").write_text(json.dumps(o, indent=1), encoding="utf8"); print(json.dumps(o, indent=1)); print(q[q.upto == "?"].case.tolist())
