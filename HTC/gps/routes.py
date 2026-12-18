"""
QuickGPS / gpsOneXTRA assistance data for the HD2 (Qualcomm QSD8250).

Qualcomm still publishes xtra.bin over plain HTTP. If the phone's QuickGPS
points at this PC (hosts entries or its own server registry values), any
request for *.bin is answered with fresh data from Qualcomm.
"""
import os
import time

import requests
from flask import Response, abort

from config import app

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "gps")
os.makedirs(CACHE, exist_ok=True)

UPSTREAM = ["http://xtrapath1.izatcloud.net/", "http://xtrapath2.izatcloud.net/",
            "http://xtra1.gpsonextra.net/", "http://xtra2.gpsonextra.net/"]
ALLOWED = {"xtra.bin", "xtra2.bin", "xtra3grc.bin", "xtra3gr.bin", "xtra3grcej.bin"}


def fetch(name):
    path = os.path.join(CACHE, name)
    if os.path.isfile(path) and time.time() - os.path.getmtime(path) < 3600:
        with open(path, "rb") as f:
            return f.read()
    for base in UPSTREAM:
        try:
            r = requests.get(base + name, timeout=20)
            if r.ok and len(r.content) > 1000:
                with open(path + ".part", "wb") as f:
                    f.write(r.content)
                os.replace(path + ".part", path)
                return r.content
        except Exception:
            continue
    if os.path.isfile(path):
        with open(path, "rb") as f:
            return f.read()
    return None


@app.route("/<name>.bin")
@app.route("/<path:folder>/<name>.bin")
def gps_xtra(name, folder=None):
    fname = name.lower() + ".bin"
    if fname not in ALLOWED:
        fname = "xtra.bin"
    data = fetch(fname)
    if not data:
        abort(503)
    print(f"[gps] served {fname} ({len(data)} bytes)")
    return Response(data, mimetype="application/octet-stream")
