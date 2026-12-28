"""Turns the raw ISU-ILCC files into one small table per battery: check-up curves against full charges used.

python real/prepare.py      (needs data/raw/isu, see real/download.py; 3 workers; about 1.5 GB of memory)

The cycling files are 200 MB of text each, so only the four short lists that are needed are cut out of them.
"""
import io, json, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data/raw/isu", ROOT / "data/real_cells.npz"
RATED = 0.25     # A.h
V = np.linspace(3.0, 4.18, 119)


def cut(text, key):
    """The list of numbers that follows "key": in a JSON text stored as an escaped string. A lost cycle is an empty list."""
    a = text.index(b"[", text.index(b'\\"' + key + b'\\": ['))
    part = text[a:text.index(b'\\"', a)].decode().replace("NaN", "null")
    return json.JSONDecoder().raw_decode(part)[0]


def blocks(text):
    at = text.index(b'\\"start_stop_time\\"')
    a, b = text.index(b"{", at), text.index(b"}", at)
    d = json.loads(text[a:b + 1].replace(b'\\"', b'"'))
    return d["start"], d["stop"]


def discharge_starts(text):
    at = text.index(b'\\"time_series_discharge\\"')
    a, b = text.index(b"{", at), text.index(b"}", at)
    return json.loads(text[a:b + 1].replace(b'\\"', b'"'))["start"]


def one(name):
    with zipfile.ZipFile(RAW / "Cycling_json.zip") as z:
        text = z.read(name)
    amounts = cut(text, b"capacity_discharge")
    amounts = np.array([a if isinstance(a, (int, float)) else np.nan for a in amounts], float)
    start, stop = blocks(text)
    when = np.array([np.datetime64(s) if isinstance(s, str) and s != "[]" else np.datetime64("NaT") for s in discharge_starts(text)])
    del text
    used, count, first = [], [], None
    for s, e in zip(start, stop):
        if not isinstance(s, str) or s == "[]":
            used.append(np.nan); count.append(np.nan); continue
        inside = (when >= np.datetime64(s)) & (when <= np.datetime64(e))
        used.append(np.nansum(amounts[inside]) / RATED); count.append(inside.sum())
        if first is None:
            first = np.nanmedian(amounts[inside]) / RATED
    return Path(name).stem, np.array(used), np.array(count, float), first, len(amounts), np.nansum(amounts) / RATED


def main():
    with zipfile.ZipFile(RAW / "Cycling_json.zip") as z:
        names = sorted(n for n in z.namelist() if n.endswith(".json"))
    with ProcessPoolExecutor(3) as pool:
        cyc = {r[0]: r[1:] for r in pool.map(one, names)}
    out, notes = {}, []
    with zipfile.ZipFile(RAW / "Q_interpolated.zip") as z:
        for n in sorted(n for n in z.namelist() if n.endswith(".csv")):
            cell = Path(n).stem
            q = pd.read_csv(io.BytesIO(z.read(n)), header=None).values.T / RATED      # check-up x voltage
            q = np.array([np.interp(V, np.linspace(3.0, 4.18, 1000), row) for row in q])
            used, count, depth, total_n, total = cyc[cell]
            gaps = np.isnan(used).sum()
            used = pd.Series(used).interpolate(limit_direction="both").values
            count = pd.Series(count).interpolate(limit_direction="both").values
            k = min(len(q), len(used) + 1)
            efc, cycles = np.r_[0, np.cumsum(used)][:k], np.r_[0, np.cumsum(count)][:k]
            good = ~np.isnan(q[:k]).any(axis=1)
            notes.append(dict(cell=cell, checkups=len(q), blocks=len(used), lost_blocks=int(gaps), kept=int(good.sum()),
                              cycles=int(total_n), in_blocks=round(float(count.sum()), 1), efc_total=round(float(total), 1)))
            out[cell + "/curves"] = q[:k][good].astype(np.float32)
            out[cell + "/efc"], out[cell + "/cycles"], out[cell + "/depth"] = efc[good], cycles[good], np.array(depth)
    np.savez_compressed(OUT, **out)
    pd.DataFrame(notes).to_csv(ROOT / "data/real_notes.csv", index=False)
    print(len(notes), "batteries,", OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
