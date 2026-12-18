"""
SenseRevive — START HERE.

Run this file to launch the server WITH the console dashboard:

    py start.py          (Windows)
    python3 start.py     (macOS / Linux)

It opens an interactive menu showing the IP/port to put in your phone's
registry, the live status of Weather, Stocks and YouTube, a logs viewer, a setup guide,
a port switcher, and an EN/ZH language toggle. For a no-menu headless server,
run:  python app.py
"""
from bootstrap import ensure_deps
ensure_deps()

import config
import i18n
i18n.set_lang(getattr(config, "LANGUAGE", "en"))

from config import app, HOST, PORT
from loader import load_enabled
from runtime import LogBuffer, ServerController, install_log_capture, make_port80
from dashboard import run_dashboard


def main():
    load_enabled()
    buffer = LogBuffer()
    install_log_capture(buffer)
    controller = ServerController(app, HOST, PORT)
    controller.start()
    port80 = [make_port80(app, config)]   # YouTube needs port 80 too
    try:
        run_dashboard(controller, buffer, app, config, port80)
    finally:
        controller.stop()
        if port80[0]:
            port80[0].stop()


if __name__ == "__main__":
    main()
