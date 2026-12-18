"""Friendly status landing page at / and the phone install page at /hd2."""
import config
from config import app
from flask import Response, abort, render_template

import hosts

_LABEL = {"youtube": "YouTube", "peep": "Peep (Twitter -> Bluesky)", "all": "Everything"}


@app.route("/")
def index():
    return render_template("index.html", hostport=config.HOSTPORT)


@app.route("/hd2")
def hd2_page():
    """Plain HTML that IE Mobile 6 / Opera Mobile 9.5 can show."""
    groups = hosts.enabled_groups()
    rows = ""
    for g in list(groups) + (["all"] if len(groups) > 1 else []):
        names = ", ".join(hosts.hosts_for(g))
        rows += (f"<p><b>{_LABEL.get(g, g)}</b><br>"
                 f'<a href="/hd2/{g}-on.cab">install {g}-on.cab</a> | '
                 f'<a href="/hd2/{g}-off.cab">undo</a><br>'
                 f"<small>{names}</small></p>")
    mail = ""
    if getattr(config, "MAIL_BRIDGE_ENABLED", False):
        mail = (f"<p><b>Gmail</b><br>IMAP: {config.HOST}:1143 (SSL off)<br>"
                f"SMTP: {config.HOST}:1025 (SSL off, auth on)<br>"
                "Password: a Gmail App password</p>")
    page = f"""<html><head><meta name="viewport" content="width=device-width">
<title>SenseRevive</title></head><body style="font-family:Tahoma">
<h3>SenseRevive</h3><p>PC: <b>{config.HOSTPORT}</b></p>
<p>Install a .cab, then soft-reset the phone.</p>{rows}{mail}
<p><small>Tests: <a href="/feeds/api/standardfeeds/US/most_viewed?max-results=3">YouTube feed</a>
| <a href="/xtra.bin">GPS data</a></small></p></body></html>"""
    return Response(page, mimetype="text/html")


@app.route("/hd2/<group>-<mode>.cab")
def hd2_cab(group, mode):
    names = hosts.hosts_for(group)
    if mode not in ("on", "off") or not names:
        abort(404)
    data = hosts.hosts_cab(config.HOST, enable=(mode == "on"), hosts=names)
    if data is None:
        return Response("makecab is not available on this PC - "
                        "set the hosts entries by hand (see README).",
                        status=501, mimetype="text/plain")
    return Response(data, mimetype="application/vnd.ms-cab-compressed",
                    headers={"Content-Disposition":
                             f"attachment; filename={group}-{mode}.cab"})
