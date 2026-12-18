"""
SenseRevive console dashboard (the in-cmd GUI), bilingual (EN/ZH).

Renders to the real terminal (sys.__stdout__) while server logs go to the
in-memory buffer, so the menu never gets scribbled over.
"""
import os
import sys
import platform

import i18n
from i18n import t

_NO_COLOR = os.environ.get("NO_COLOR") is not None


def _enable_windows_ansi():
    if platform.system() == "Windows":
        try:
            import ctypes
            k = ctypes.windll.kernel32
            k.SetConsoleMode(k.GetStdHandle(-11), 7)
        except Exception:
            pass


def c(code, s):
    return s if _NO_COLOR else f"\033[{code}m{s}\033[0m"


GREEN = lambda s: c("32", s)
RED = lambda s: c("31", s)
GREY = lambda s: c("90", s)
CYAN = lambda s: c("36", s)
YELLOW = lambda s: c("33", s)
BOLD = lambda s: c("1", s)


def out(s=""):
    sys.__stdout__.write(s + "\n")
    sys.__stdout__.flush()


def ask(prompt):
    sys.__stdout__.write(prompt)
    sys.__stdout__.flush()
    try:
        return input().strip()
    except (EOFError, KeyboardInterrupt):
        return "q"


def clear():
    os.system("cls" if platform.system() == "Windows" else "clear")


_DOT = {"ready": GREEN("●"), "off": GREY("○"), "error": RED("●")}
_WORD = {"ready": GREEN("ready"), "off": GREY("off  "), "error": RED("ERROR")}


def _banner():
    out(BOLD(CYAN("   ___                  ___          _         ")))
    out(BOLD(CYAN("  / __| ___ _ _  ___ ___| _ \\___ __ _(_)_ _____ ")))
    out(BOLD(CYAN("  \\__ \\/ -_) ' \\(_-</ -_)   / -_) V / |\\ V / -_)")))
    out(BOLD(CYAN("  |___/\\___|_||_/__/\\___|_|_\\___|\\_/|_| \\_/\\___|")))
    out(GREY(t("subtitle")))
    out()


def render_home(controller, statuses, hostport):
    clear()
    _banner()
    if controller.running:
        out("  Server : " + GREEN("● " + t("running")) + "   "
            + BOLD(f"http://{hostport}"))
    else:
        err = f"  ({controller.last_error})" if controller.last_error else ""
        out("  Server : " + RED("● " + t("stopped")) + GREY(err))
    out()

    out(BOLD("  " + t("addr_title")))
    out("  " + YELLOW(hostport) + GREY("   " + t("addr_exact")))
    out(GREY("  " + t("addr_press_g")))
    out()

    out(BOLD("  " + t("services")))
    for name, state, note in statuses:
        label = t(name)
        notetxt = t(note) if note in ("needs_net", "disabled", "yt_api",
                                      "yt_nokey") else note
        line = f"   {_DOT[state]} {label:<8} {_WORD[state]}"
        if notetxt:
            line += GREY(f"   {notetxt}")
        out(line)
    out()

    out(BOLD("  " + t("next_steps")))
    if not controller.running:
        out("   " + t("ns_start"))
    else:
        out("   " + t("ns_wifi"))
        out("   " + t("ns_reg"))
        out("   " + t("ns_add"))
    out()
    out(GREY("  " + "─" * 56))
    out("  " + CYAN(t("menu")))


def render_logs(buffer):
    clear()
    _banner()
    out(BOLD("  " + t("logs_title")) + GREY("  " + t("logs_sub")))
    out(GREY("  " + "─" * 56))
    lines = buffer.get_lines()
    if not lines:
        out(GREY("  " + t("logs_empty")))
    else:
        for ln in lines[-25:]:
            out("  " + ln)
    out(GREY("  " + "─" * 56))
    out("  " + CYAN(t("logs_menu")))


def render_guide(hostport, config):
    clear()
    _banner()
    out(BOLD("  " + t("guide_title")))
    out(GREY("  " + "─" * 56))
    ip = config.HOST
    ipb = " ".join(f"{int(x):02X}" for x in ip.split(".")) if ip.count(".") == 3 else "?"
    lines = list(t("guide"))
    import hosts as _hosts
    if getattr(config, "YOUTUBE_ENABLED", False):
        lines += t("guide_yt")
    if getattr(config, "TWITTER_ENABLED", False):
        lines += t("guide_peep")
    if getattr(config, "MAIL_BRIDGE_ENABLED", False):
        lines += t("guide_mail")
    for ln in lines:
        line = ln.format(hp=hostport, ip=ip, ipb=ipb,
                         hosts=", ".join(_hosts.hosts_for("youtube")),
                         phosts=", ".join(_hosts.hosts_for("peep")))
        if "ServerURLOverride" in line or "http://" in line or ipb in line:
            out("  " + YELLOW(line))
        else:
            out("  " + line)
    out(GREY("  " + "─" * 56))
    out("  " + CYAN(t("guide_menu")))


def _sync_port80(controller, config, port80, app):
    """Keep the extra YouTube listener on :80 only while the main port isn't 80."""
    from runtime import make_port80
    if port80[0] and (config.PORT == 80 or not controller.running):
        port80[0].stop()
        port80[0] = None
    if port80[0] is None and controller.running:
        port80[0] = make_port80(app, config)


def _change_port(controller, config, port80=None, app=None):
    out(t("port_current") + BOLD(str(config.PORT)))
    val = ask(t("port_ask"))
    if not val:
        return
    try:
        p = int(val)
        if not (1 <= p <= 65535):
            raise ValueError
    except ValueError:
        out(RED(t("port_bad")))
        ask(t("enter"))
        return
    was = controller.running
    if was:
        controller.stop()
    if port80 is not None and port80[0] and p == 80:
        port80[0].stop()
        port80[0] = None
    config.set_port(p)
    controller.port = p
    if was:
        if controller.start():
            out(GREEN(t("port_ok").format(p=p, hp=config.HOSTPORT)))
        else:
            out(RED(t("port_fail").format(p=p, err=controller.last_error)))
            out(GREY(t("port_inuse")))
    if port80 is not None:
        _sync_port80(controller, config, port80, app)
    out(YELLOW(t("port_remind")))
    ask(t("enter"))


def run_dashboard(controller, buffer, app, config, port80=None):
    _enable_windows_ansi()
    from runtime import service_status
    if port80 is None:
        port80 = [None]
    screen = "home"
    while True:
        hostport = config.HOSTPORT
        if screen == "home":
            render_home(controller, service_status(app, config, port80[0]), hostport)
            raw = ask(t("prompt"))
            if raw == "L":                       # capital L = switch language
                i18n.toggle_lang()
                continue
            ch = raw.lower()
            if ch in ("q", "quit", "exit", "0"):
                break
            elif ch == "s":
                controller.stop() if controller.running else controller.start()
                _sync_port80(controller, config, port80, app)
            elif ch == "r":
                continue
            elif ch == "l":
                screen = "logs"
            elif ch == "g":
                screen = "guide"
            elif ch == "p":
                _change_port(controller, config, port80, app)
        elif screen == "logs":
            render_logs(buffer)
            ch = ask(t("prompt")).lower()
            if ch in ("b", "back", "h", "home", "q"):
                screen = "home"
            elif ch == "c":
                buffer.clear()
        elif screen == "guide":
            render_guide(hostport, config)
            ch = ask(t("prompt")).lower()
            if ch in ("b", "back", "h", "home", "q"):
                screen = "home"

    clear()
    out(t("bye_stop"))
    controller.stop()
    if port80[0]:
        port80[0].stop()
        port80[0] = None
    out(t("bye"))
