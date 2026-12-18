"""
SenseRevive — headless mode (no console menu). Just runs the server.
Most people should run `python start.py` instead.
"""
from bootstrap import ensure_deps
ensure_deps()

import config
from config import app, HOSTPORT, PORT
from loader import load_enabled
from runtime import make_port80


def main():
    enabled = load_enabled()
    bar = "=" * 56
    print(bar)
    print("  SenseRevive - HTC Sense Weather/Stocks/YouTube server (headless)")
    print(bar)
    print(f"  Serving on : http://{HOSTPORT}")
    print(f"  Enabled    : {', '.join(enabled)}")
    p80 = make_port80(app, config)
    if p80 is not None:
        print("  Port 80    : " + ("listening (YouTube)" if p80.running
                                   else f"FAILED - {p80.last_error}"))
    print(bar)
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
