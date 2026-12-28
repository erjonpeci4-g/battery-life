"""Fetches the ISU-ILCC battery ageing data set (CC BY 4.0) and checks every file. python real/download.py

Li, Thelen, Liu, Tischer, Hu (2023), https://doi.org/10.25380/iastate.22582234.v2 . 10.3 GB, resumable.
"""
import hashlib, urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data/raw/isu"
FILES = {"README.pdf": (43754898, "c03da9a1a3499989d2cdb655b41d4d0b"),
         "Q_interpolated.zip": (43755588, "e4402a8a8537956880c2349f2531b358"),
         "Cycling_json.zip": (43777470, "27ac156b31f7c35d4f27a78267c0dd56")}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def fetch(name, number, want):
    path = RAW / name
    if path.exists() and md5(path) == want:
        return print(name, "already here, checksum right")
    have = path.stat().st_size if path.exists() else 0
    req = urllib.request.Request(f"https://ndownloader.figshare.com/files/{number}", headers={"Range": f"bytes={have}-"})
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "ab" if r.status == 206 else "wb") as f:
        while b := r.read(1 << 20):
            f.write(b)
    if md5(path) != want:
        raise SystemExit(f"{name}: checksum is wrong, delete it and run this again")
    print(name, "downloaded, checksum right")


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name, (number, want) in FILES.items():
        fetch(name, number, want)
