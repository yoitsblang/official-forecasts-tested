"""The airports and where they are (station list from the ACIS service)."""
import json, urllib.request as U
from .paths import DATA

D = DATA / "misses/cpc"; D.mkdir(parents=True, exist_ok=True); H = {"User-Agent": "ResearchClient/1.0"}
ALL = """SEA PDX BOI GEG BIL GTF RAP BIS FAR MSP DLH GRB MKE ORD DTW GRR CLE PIT BUF SYR ALB BTV PWM BOS JFK PHL BWI ORF RDU CLT CHS SAV JAX MIA TPA TLH MOB MSY JAN MEM BNA SDF IND STL MCI DSM OMA ICT TUL OKC DFW SAT IAH AMA ABQ ELP DEN SLC LAS PHX LAX SFO SAC FAT EUG MFR YKM MSO HLN CPR CYS GJT PUB RNO EKO PIH BFL SBA SAN TUS FLG AUS CRP BRO LBB MAF ABI SHV LCH BTR LIT FSM SGF COU LNK GRI DDC FSD SUX ABR GFK RST EAU MSN MLI PIA EVV LEX TYS CHA CRW CMH FWA TVC ERI AVP ACY BDL BGR BHM MGM CAE ILM RIC DAB RSW PBI AGS""".split()


def places():
    p = D / "places.json"
    if not p.exists():
        P = {}
        for a in ALL:
            x = json.loads(U.urlopen(U.Request("https://data.rcc-acis.org/StnMeta?sids=K" + a + "&meta=name,ll,sids,state", headers=H), timeout=60).read())["meta"][0]; P[a] = [x["ll"][1], x["ll"][0], x["name"], x["state"]]
        p.write_text(json.dumps(P))
    return json.loads(p.read_text())
