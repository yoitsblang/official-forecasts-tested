"""What does Aetna's own published price file say for our hospitals? (F401 part E) Streams the .json.gz, keeps little in memory.
python -m augur.aetnafile <file.json.gz> <out.json> [codes.json]"""
import gzip, json, re, sys, csv
from pathlib import Path
CODES = set("71045 71046 73100 73110 73030 73560 73630 72040 72100 76700 76705 76830 76536 76856 77065 77066 77067 77080 70450 70486 71250 71260 74176 74177 70551 70553 72148 73721 73221 93306 80053 85025 99283 99284 45378 43239".split())


def npis():
    """hospital NPIs out of the hospitals' own file headers"""
    from . import ctprice as P
    out = {"1669466561": "uconn"}
    for h, f in P.FILES.items():
        try:
            t = P.stream(P.D / f); s = t.read(6000)
            if s.lstrip()[:1] == "{": m = re.search(r'"type_2_npi"\s*:\s*\[([^\]]*)\]', s); v = re.findall(r"\d{10}", m.group(1)) if m else []
            else: r = csv.reader(s.splitlines()); a, b = next(r), next(r); v = re.findall(r"\d{10}", dict(zip(a, b)).get("type_2_npi", ""))
            for x in v: out[x] = h
        except Exception as e: print(h, repr(e)[:80])
    return out


def run(path, codes=CODES, log=print):
    N = npis(); log(N); pat = re.compile("|".join(N).encode()); gid, out, items = {}, [], 0; f = gzip.open(path, "rb"); buf = b""; key = b'{"provider_group_id":'; phase = 1
    while True:
        b = f.read(1 << 23); buf += b
        if phase == 1:
            e = buf.find(b'"in_network"'); part, rest = (buf[:e], buf[e:]) if e >= 0 else (buf, b"")
            L = part.split(key)
            for i, p in enumerate(L if e >= 0 else L[:-1]):
                m = set(pat.findall(p))
                if m and p[:1].isdigit():
                    t = p.decode("utf8", "replace"); g = int(re.match(r"\d+", t).group()); gid[g] = dict(h=sorted({N[x.decode()] for x in m}), npi=[x.decode() for x in m], net=re.findall(r'"network_name":(\[[^\]]*\])', t)[:1], groups=[q[:400] for q in t.split('{"npi":') if any(x.decode() in q for x in m)][:3], size=len(p))
            if e >= 0: phase = 2; buf = rest; log("groups", len(gid), {k: v["h"] for k, v in list(gid.items())[:60]}); want = set(gid)
            else: buf = key + L[-1] if len(L) > 1 else buf
        if phase == 2:
            L = buf.split(b'{"negotiation_arrangement"'); done = L[1:] if not b else L[1:-1]
            for p in done:
                items += 1; m = re.search(rb'"billing_code":\s*"([^"]+)"', p[:3000]); c = m and m.group(1).decode()
                if codes and c not in codes: continue
                s = b'{"negotiation_arrangement"' + p; o, _ = json.JSONDecoder().raw_decode(s.decode("utf8"))
                for r in o["negotiated_rates"]:
                    w = want & set(r.get("provider_references") or [])
                    if w:
                        for q in r["negotiated_prices"]: out.append(dict(code=c, type=o.get("billing_code_type"), arr=o["negotiation_arrangement"], name=o.get("name"), g=sorted(w), h=sorted({x for k in w for x in gid[k]["h"]}), **q))
            buf = b'{"negotiation_arrangement"' + L[-1] if len(L) > 1 else buf
        if not b: break
    log("items", items, "rows", len(out)); return dict(gid=gid, rows=out, items=items)


if __name__ == "__main__": json.dump(run(sys.argv[1], set(json.load(open(sys.argv[3]))) if sys.argv[3:] else CODES), open(sys.argv[2], "w"))
