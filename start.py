"""Opens Battery Life in your browser. python start.py      (Python 3.9 or newer, nothing to install or download)"""
import subprocess, sys, threading, time, urllib.request, webbrowser
from pathlib import Path

URL = "http://127.0.0.1:8044"


def up():
    try:
        return b"Battery Life" in urllib.request.urlopen(URL, timeout=2).read()
    except OSError:
        return False


def open_page():
    for _ in range(40):
        if up():
            print(f"Ready: {URL}  (press Ctrl+C here to stop)")
            return webbrowser.open(URL)
        time.sleep(.25)


if __name__ == "__main__":
    if up():
        print(f"Already running: {URL}"); webbrowser.open(URL); sys.exit()
    threading.Thread(target=open_page, daemon=True).start()
    try:
        subprocess.run([sys.executable, Path(__file__).with_name("app.py")])
    except KeyboardInterrupt:
        pass
