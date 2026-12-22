"""Every US birth, one row each, from the CDC's public birth files (NCHS natality, 2016 on), and forecasts made from them (Claude, 2026-12-22; plan: research/patterns/PLAN.md).

python -m augur.births load 2016 2017 ...     zip files in AUGUR_DATA/births/zip -> one parquet a year. Population statistics; nothing here is advice about a pregnancy."""
from __future__ import annotations
import subprocess, sys, zipfile
import os
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "births"
# name: first column (counted from 1, as in the user guide), width. Numbers are kept as numbers (blank = -1); letters as their code.
NUM = dict(yr=(9, 4), mm=(13, 2), tt=(19, 4), wk=(23, 1), bfac=(32, 1), mage=(75, 2), mbst=(84, 1), resid=(104, 1), mrace=(107, 1), mhisp=(115, 1), mar=(120, 1), meduc=(124, 1), fage=(147, 2), frace=(153, 1), fhisp=(160, 1), feduc=(163, 1), plive=(171, 2), pdead=(173, 2), pterm=(175, 2),
           lbo=(179, 1), tbo=(182, 1), illb=(198, 3), ilop=(206, 3), ilp=(214, 3), precare=(224, 2), previs=(238, 2), cig0=(253, 2), cig1=(255, 2), cig2=(257, 2), cig3=(259, 2), ht=(280, 2), pwt=(292, 3), dwt=(299, 3), wtg=(304, 2), cesarn=(332, 2), pres=(401, 1), rout=(402, 1), meth=(407, 1),
           attend=(433, 1), pay=(435, 1), ap5=(444, 2), ap10=(448, 2), plur=(454, 1), lmpm=(477, 2), lmpy=(481, 4), comb=(490, 2), oe=(499, 2), bw=(504, 4))
LET = dict(marp=119, wic=251, pdiab=313, gdiab=314, phyp=315, ghyp=316, eclam=317, ppterm=318, inftr=325, drug=326, art=327, cesar=331, gon=343, syph=344, chlam=345, hepb=346, hepc=347, ecvs=360, ecvf=361, indl=383, augm=384, ster=385, antb=386, chor=387, anes=388, trial=403, transf=415, lacer=416, rupt=417, hyst=418, icu=419, mtran=434,
           sex=475, vent=517, vent6=518, nicu=519, surf=520, abanti=521, seiz=522, anen=537, spina=538, heart=539, cdh=540, omph=541, gast=542, limb=549, cleft=550, clpal=551, down=552, chrom=553, hypo=554, itran=567, ilive=568, bfed=569)


def number(a):
    """Columns of digits (rows x width, bytes) to integers; anything else in the field gives -1."""
    d = a.astype(np.int32) - 48; bad = ((d < 0) | (d > 9)).any(1); v = d @ (10 ** np.arange(a.shape[1] - 1, -1, -1)); v[bad] = -1; return v.astype(np.int16)


def load(*years):
    import pyarrow as pa, pyarrow.parquet as pq
    for y in map(int, years):
        out = D / f"b{y}.parquet"; z = next(p for p in (D / "zip").glob("*.zip") if p.name.lower() == f"nat{y}us.zip")
        if out.exists(): print(y, "is there"); continue
        with zipfile.ZipFile(z) as Z:      # packed with a method Python cannot open, so 7-Zip unpacks it into a pipe
            m = max((i for i in Z.infolist() if not i.is_dir()), key=lambda i: i.file_size); run = subprocess.Popen([os.environ.get("SEVENZIP", "7z"), "e", "-so", str(z), m.filename], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=1 << 22); f = run.stdout; head = f.readline(); n = len(head); left = head; W = None; tmp = out.with_suffix(".part"); k = 0
            print(y, m.filename, round(m.file_size / 1e9, 2), "GB, line", n, "bytes, method", m.compress_type, flush=True)
            while True:
                b = left + f.read(n * 60000 - len(left)); cut = len(b) // n * n; left = b[cut:]
                if not cut: break
                A = np.frombuffer(b[:cut], np.uint8).reshape(-1, n); assert (A[:, -1] == 10).all(), "lines are not all the same length"
                T = {c: number(A[:, s - 1:s - 1 + w]) for c, (s, w) in NUM.items()}; T["bmi"] = np.where(A[:, 284] == 46, number(A[:, [282, 283, 285]]), -1).astype(np.int16); T |= {c: A[:, s - 1].copy() for c, s in LET.items()}
                t = pa.table(T); W = W or pq.ParquetWriter(tmp, t.schema, compression="zstd"); W.write_table(t); k += len(A)
            W.close(); assert run.wait() == 0 and k * n == m.file_size, (run.returncode, k * n, m.file_size); tmp.replace(out); print(y, "births", k, "MB", round(out.stat().st_size / 1e6), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
