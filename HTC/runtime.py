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


def service_status(app, config):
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
    return out
