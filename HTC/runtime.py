"""
Runtime support for the console UI:
  - LogBuffer:        captures stdout/stderr + werkzeug logs in memory
  - ServerController: starts/stops the Flask app cleanly in a thread
  - service_status:   fast, offline-safe status of each widget
"""
import sys
import threading
import logging
import collections

from werkzeug.serving import make_server


# ---------------------------------------------------------------------------
class LogBuffer:
    def __init__(self, maxlines=800):
        self._lines = collections.deque(maxlen=maxlines)
        self._lock = threading.Lock()
        self._partial = ""

    def write(self, s):
        if not s:
            return 0
        with self._lock:
            self._partial += s
            while "\n" in self._partial:
                line, self._partial = self._partial.split("\n", 1)
                self._lines.append(line)
        return len(s)

    def flush(self):
        pass

    def get_lines(self):
        with self._lock:
            return list(self._lines)

    def clear(self):
        with self._lock:
            self._lines.clear()
            self._partial = ""


def install_log_capture(buffer):
    """Send module prints + werkzeug logs into `buffer` (keeps the menu clean)."""
    sys.stdout = buffer
    sys.stderr = buffer
    handler = logging.StreamHandler(stream=buffer)
    handler.setFormatter(logging.Formatter("%(asctime)s %(name)s: %(message)s",
                                            "%H:%M:%S"))
    lg = logging.getLogger("werkzeug")
    lg.handlers = [handler]
    lg.propagate = False
    lg.setLevel(logging.INFO)


# ---------------------------------------------------------------------------
class ServerController:
    def __init__(self, app, host, port):
        self.app = app
        self.host = host
        self.port = port
        self._srv = None
        self._thread = None
        self.last_error = ""

    @property
    def running(self):
        return self._srv is not None

    def start(self):
        if self._srv:
            return True
        try:
            self._srv = make_server("0.0.0.0", self.port, self.app, threaded=True)
            self._thread = threading.Thread(target=self._srv.serve_forever,
                                            daemon=True)
            self._thread.start()
            self.last_error = ""
            return True
        except Exception as e:
            self.last_error = str(e)
            self._srv = None
            return False

    def stop(self):
        if not self._srv:
            return
        try:
            self._srv.shutdown()
            if self._thread:
                self._thread.join(timeout=3)
        finally:
            self._srv = None
            self._thread = None


# ---------------------------------------------------------------------------
def _rule_exists(app, prefix):
    return any(str(r).startswith(prefix) for r in app.url_map.iter_rules())


def service_status(app, config, port80=None):
    """Return [(name, state, note)]; state in ready|off|error."""
    out = []
    if config.WEATHER_ENABLED:
        ok = _rule_exists(app, "/getweather")
        out.append(("Weather", "ready" if ok else "error", "needs_net"))
    else:
        out.append(("Weather", "off", "disabled"))
    if config.STOCKS_ENABLED:
        ok = _rule_exists(app, "/getstocks")
        out.append(("Stocks", "ready" if ok else "error", "needs_net"))
    else:
        out.append(("Stocks", "off", "disabled"))
    if getattr(config, "YOUTUBE_ENABLED", False):
        import youtube.helpers as yt
        missing = []
        if not yt.ytdlp_ok():
            missing.append("yt-dlp")
        if not yt.ffmpeg_path():
            missing.append("ffmpeg")
        if missing:
            out.append(("YouTube", "error", "missing: " + ", ".join(missing)))
        elif config.PORT != 80 and not (port80 and port80.running):
            err = port80.last_error if port80 else ""
            out.append(("YouTube", "error", "port 80 busy " + err[:40]))
        else:
            out.append(("YouTube", "ready",
                        "yt_api" if yt.using_api() else "yt_nokey"))
    p80_ok = config.PORT == 80 or bool(port80 and port80.running)
    if getattr(config, "TWITTER_ENABLED", False):
        if p80_ok:
            import twitter.bsky as B
            out.append(("Peep", "ready", f"-> Bluesky ({len(B._sessions)} signed in)"))
        else:
            out.append(("Peep", "error", "port 80 busy"))
    if getattr(config, "GPS_ENABLED", False):
        out.append(("GPS", "ready", "xtra.bin from Qualcomm"))
    if getattr(config, "HTTPS_SNIFF", False):
        import sniff443
        if sniff443.STATE["ok"]:
            seen = ", ".join(list(sniff443.STATE["seen"])[-3:])
            out.append(("HTTPS", "ready", "443 sniffer" + (f": {seen}" if seen else "")))
        else:
            out.append(("HTTPS", "off", "443 busy (optional) " + sniff443.STATE["err"][:30]))
    if getattr(config, "MAIL_BRIDGE_ENABLED", False):
        import mailbridge
        for label, st in mailbridge.STATE.items():
            note = f":{st['port']} -> {st['remote']}"
            if st["err"]:
                note += "  " + st["err"]
            out.append((label, "ready" if st["ok"] else "error", note))
    return out


def make_port80(app, config):
    """The HTC YouTube app always talks to port 80. When the main port isn't
    80, run a second listener there (same Flask app)."""
    wants80 = (getattr(config, "YOUTUBE_ENABLED", False)
               or getattr(config, "TWITTER_ENABLED", False))
    if not wants80 or config.PORT == 80:
        return None
    c = ServerController(app, config.HOST, 80)
    c.start()
    return c
