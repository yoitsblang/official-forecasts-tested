"""Downloads for crossings.py: every old and current record of every public rail crossing (US DOT open data, by state, four at a time) and the crash reports (Form 57).   python -m augur.crossingsget"""
import subprocess, time
from concurrent.futures import ThreadPoolExecutor as T
from pathlib import Path
from .paths import DATA

RAW, F57 = DATA / "rail/raw", DATA / "failures/raw"; B = "https://data.transportation.gov/resource"
C = "crossingid,crossingclosed,revisiondate,lastupdated,reasonid,reportstatus,railroad,statecd,cntycd,citycd,nearest,posxing,develtypid,whistban,latitude,longitude,passcnt,daythru,nghtthru,totalswt,lt1mov,weektrnmov,maxttspd,maintrk,sidingtrk,yardtrk,industrytrk,sgnleqp,low_grndsigns,gates,flashpost,flashov,awdidate,hwynrsig,intrprmp,wdcode,traficln,hwypved,downst,illumina,xsurfaceids,hwynear,hwyndist,xangle,hwysys,hwyclasscd,hwyclassrdtpid,hwyspeed,aadt,aadtyear,pcttruk,schlbscnt,milepost,rrmain"
S = [48, 17, 18, 39, 13, 1, 6, 20, 29, 19, 27, 55, 47, 37, 45, 28, 22, 5, 40, 36, 42, 26, 38, 46, 31, 21, 12, 53, 8, 41, 51, 54, 24, 30, 16, 49, 35, 4, 34, 25, 9, 23, 33, 50, 56, 32, 2, 10, 11, 44, 15]


def one(a):
    n, ds, where, p = a
    if p.exists(): return
    t = time.time(); q = p.with_suffix(".part"); r = subprocess.run(["curl", "-sS", "--compressed", "-m", "1500", "--retry", "2", "-o", str(q), "-w", "%{http_code}", "--get", f"{B}/{ds}.csv", *where, "--data-urlencode", "$limit=3000000"], capture_output=True, text=True)
    if r.stdout.strip() == "200" and r.returncode == 0: q.rename(p); print(p.name, round(p.stat().st_size / 1e6, 1), "MB", round(time.time() - t), "s", flush=True)
    else: print("FAILED", p.name, r.stdout, r.stderr[:200], flush=True)


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True); F57.mkdir(parents=True, exist_ok=True); J = [(n, d, ["--data-urlencode", f"$select={C}", "--data-urlencode", f"$where=typexing='3' and statecd='{s:02d}'"], RAW / f"{n}_{s:02d}.csv") for s in S for n, d in (("hist", "8uv2-y4is"), ("cur", "xp92-5xme"))] + [("crashes", "7wn6-i5b9", [], F57 / "rail_form57.csv")]
    with T(4) as ex: list(ex.map(one, J))
