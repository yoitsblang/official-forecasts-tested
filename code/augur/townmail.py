"""F468: which Connecticut towns tell the world to refuse fake mail in their name (DMARC). Plan: research/townmail/PLAN.md. python -m augur.townmail count
Reads the answers of two public resolvers saved in AUGUR_DATA/townmail (December 29, 2026). Prints totals only: open towns are not named."""
import collections as C, json, re, sys

W = "AUGUR_DATA/townmail/"


def group(answer):
    x = answer["dm"] or [y for y in (answer["par"] or []) if y.lower().startswith("v=dmarc1")]
    if not x: return "missing"
    p = re.search(r"[;\s]p\s*=\s*(\w+)", x[0].lower()); q = re.search(r"pct\s*=\s*(\d+)", x[0].lower()); p = p[1] if p else "bad"
    return "watch" if p == "none" else p if not q or int(q[1]) == 100 else "part" if int(q[1]) else "watch"


def count():
    d, r = json.load(open(W + "domains.json")), json.load(open(W + "answers.json")); t = {k: group(r[v]["g"]) for k, v in d.items()}; assert t == {k: group(r[v]["c"]) for k, v in d.items()}
    b = json.load(open(W + "banks.json")); k = C.Counter(group(b["r"][v]["g"]) for v in b["B"].values() if b["r"][v]["g"]["mx"]); o = dict(towns=len(t), all=C.Counter(t.values()), banks=k)
    for n, f in (("gov", True), ("other", False)): x = [a for a in t if d[a].endswith(".gov") == f]; o[n] = dict(towns=len(x), full=sum(t[a] in ("quarantine", "reject") for a in x), **C.Counter(t[a] for a in x))
    s = {a: r[d[a]]["g"]["spf"] for a in t}; o["no_sender_list"] = sum(not v for v in s.values()); print(json.dumps(o, indent=1)); json.dump(o, open("research/townmail/audit.json", "w"), indent=1)


if __name__ == "__main__" and sys.argv[1] == "count": count()
