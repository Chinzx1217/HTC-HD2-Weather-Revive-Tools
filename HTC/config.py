"""
SenseRevive configuration — edit this file, then run `python start.py`.

A small server that revives the HTC Sense **Weather** and **Stocks** widgets on
Windows Mobile HTC phones (HD2 and friends) using only your PC.
"""
from flask import Flask
import os

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Language for the console dashboard: "en" or "zh"
# (you can also switch it live with the [L] key)
# ---------------------------------------------------------------------------
LANGUAGE = "en"

# ---------------------------------------------------------------------------
# Network
# ---------------------------------------------------------------------------
# Your PC's LAN IP. "auto" tries to detect it. The phone uses this to reach you.
HOST = "auto"

# Port the server listens on.
#  - 5000 (default) works on any OS without admin rights; just include it in the
#    phone's registry URLs (e.g. http://192.168.1.20:5000/...).
#  - 80 lets the URLs omit the port, but on Windows it is often already taken.
# Whatever you set here is shown on the dashboard; the registry URLs MUST match
# it. You can also change it live with the [p] key.
PORT = 5000

# Environment overrides (handy for quick tests):
#   LEOTUBE_HOST=192.168.1.20  LEOTUBE_PORT=8080  python start.py
HOST = os.environ.get("SR_HOST", os.environ.get("LEOTUBE_HOST", HOST))
try:
    PORT = int(os.environ.get("SR_PORT", os.environ.get("LEOTUBE_PORT", PORT)))
except ValueError:
    pass

# ---------------------------------------------------------------------------
# Which widgets to serve (both confirmed working on stock-ROM HTC WM devices)
# ---------------------------------------------------------------------------
WEATHER_ENABLED = True
STOCKS_ENABLED = True

# ---------------------------------------------------------------------------
# Derived values — leave alone
# ---------------------------------------------------------------------------
def _detect_lan_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


if HOST == "auto":
    HOST = _detect_lan_ip()

HOSTPORT = HOST if PORT == 80 else f"{HOST}:{PORT}"


def set_port(new_port):
    """Change the port at runtime (used by the [p] menu). Returns new HOSTPORT."""
    global PORT, HOSTPORT
    PORT = int(new_port)
    HOSTPORT = HOST if PORT == 80 else f"{HOST}:{PORT}"
    return HOSTPORT
