"""Builds dist/battery-life.zip with only what someone needs to open the app. python make_zip.py"""
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
FILES = ["start.py", "app.py", "README.md", "app/page.html", "app/data.json", "app/rubik.woff", "app/Rubik-OFL.txt"]
out = HERE / "dist/battery-life.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(HERE / f, f"battery-life/{f}")
print(out, f"{out.stat().st_size / 1024:.0f} KB")
