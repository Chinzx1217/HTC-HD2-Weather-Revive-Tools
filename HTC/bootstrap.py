"""
First-run dependency check. If Flask/requests/yfinance aren't installed yet,
this installs them from requirements.txt automatically, so a fresh
`py start.py` works without a confusing traceback. Call ensure_deps() before
importing config/flask.
"""
import importlib
import os
import subprocess
import sys

_REQUIRED = {"flask": "Flask", "requests": "requests", "yfinance": "yfinance",
             "yt_dlp": "yt-dlp"}


def _missing():
    miss = []
    for mod in _REQUIRED:
        try:
            importlib.import_module(mod)
        except Exception:
            miss.append(mod)
    return miss


def ensure_deps():
    miss = _missing()
    if not miss:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    req = os.path.join(here, "requirements.txt")
    print("=" * 60)
    print("  First run: installing required packages: " + ", ".join(miss))
    print("=" * 60)
    for cmd in ([sys.executable, "-m", "pip", "install", "-r", req],
                [sys.executable, "-m", "pip", "install", "--user", "-r", req]):
        try:
            subprocess.check_call(cmd)
            break
        except Exception:
            continue
    importlib.invalidate_caches()
    if _missing():
        print("\n  Couldn't auto-install. Please run once:")
        print(f"    {os.path.basename(sys.executable)} -m pip install -r requirements.txt")
        print("  (Windows: double-click install.bat)")
        sys.exit(1)
    print("\n  Dependencies installed. Starting up...\n")
