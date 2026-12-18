"""
SenseRevive configuration — edit this file, then run `python start.py`.

A small server that revives the HTC Sense **Weather** and **Stocks** widgets
and the HTC **YouTube** app on Windows Mobile HTC phones (HD2 and friends)
using only your PC.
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
# YouTube (HTC YouTube app on HD2 & friends) — see README "YouTube"
# ---------------------------------------------------------------------------
# The HTC YouTube app has no registry override: it always calls
# http://gdata.youtube.com/... on port 80. We point that name at this PC with
# the phone's hosts registry, so the server ALSO listens on port 80.
YOUTUBE_ENABLED = True

# Optional YouTube Data API v3 key (free, from console.cloud.google.com).
#   With a key   : "Most viewed" = the real trending chart, better search.
#   Without a key: everything goes through yt-dlp (no account needed); the
#                  "Most viewed" tab shows search results for YT_HOME_QUERY.
# Never commit your key — you can also pass it as SR_YT_KEY=... instead.
YOUTUBE_API_KEY = ""
YT_REGION = "US"                 # trending chart region (API key mode)
YT_HOME_QUERY = "music"          # "Most viewed" content in no-key mode

# Videos are downloaded with yt-dlp and re-encoded by ffmpeg into what the
# HD2 can play: H.264 Baseline + AAC in MP4 (and a small 3GP).
FFMPEG = "ffmpeg"                # or a full path, e.g. r"C:\ffmpeg\bin\ffmpeg.exe"
VIDEO_MAX_HEIGHT = 360           # 360 = 640x360, plays smoothly on the HD2
VIDEO_MAX_MINUTES = 30           # longer videos are refused (transcode time)
VIDEO_KEEP_DAYS = 3              # delete cached videos after this many days
YT_PREFETCH = 2                  # pre-convert the first N videos of each list

YOUTUBE_API_KEY = os.environ.get("SR_YT_KEY", YOUTUBE_API_KEY)

# ---------------------------------------------------------------------------
# Mail bridge (Outlook Mobile -> Gmail) — see README "Email"
# ---------------------------------------------------------------------------
# The phone's TLS 1.0 is too old for Gmail; it connects to this PC without SSL
# and the PC talks modern TLS to Gmail. (local port, server, server port, name)
# ---------------------------------------------------------------------------
# Peep (HTC's Twitter app) -> Bluesky. Sign in to Peep with your Bluesky
# handle + a Bluesky App password. See README "Peep".
# ---------------------------------------------------------------------------
TWITTER_ENABLED = True
BSKY_SERVICE = "https://bsky.social"

# QuickGPS: serve fresh gpsOneXTRA data (xtra.bin) from Qualcomm
GPS_ENABLED = True

# Log which hostnames the phone tries over HTTPS (port 443). Helps find out
# what else can be revived. Nothing is answered on 443.
HTTPS_SNIFF = True

# Names the phone's hosts table should point at this PC, per feature
# (the /hd2 page offers one install .cab per group, plus "all").
HOSTS_GROUPS = {
    "youtube": ["gdata.youtube.com", "www.google.com"],
    "peep": ["twitter.com", "api.twitter.com", "search.twitter.com"],
}

MAIL_BRIDGE_ENABLED = True
MAIL_BRIDGES = [
    (1143, "imap.gmail.com", 993, "IMAP"),
    (1025, "smtp.gmail.com", 465, "SMTP"),
]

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
