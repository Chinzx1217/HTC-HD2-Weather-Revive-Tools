"""
SenseRevive — headless mode (no console menu). Just runs the server.
Most people should run `python start.py` instead.
"""
from bootstrap import ensure_deps
ensure_deps()

from config import app, HOSTPORT, PORT
from loader import load_enabled


def main():
    enabled = load_enabled()
    bar = "=" * 56
    print(bar)
    print("  SenseRevive - HTC Sense Weather/Stocks server (headless)")
    print(bar)
    print(f"  Serving on : http://{HOSTPORT}")
    print(f"  Enabled    : {', '.join(enabled)}")
    print(bar)
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
