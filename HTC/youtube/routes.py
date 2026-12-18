"""
GData v2 endpoints the HTC YouTube app calls (on gdata.youtube.com /
www.google.com, redirected to this PC by the phone's hosts entries), plus the
video/thumbnail files and the /hd2 helper page.
"""
import random
import string
from datetime import datetime, timezone
from urllib.parse import urlencode

from flask import Response, abort, render_template, request, send_file

import config
from config import app
import youtube.helpers as yt

yt.start_background()

ATOM = "application/atom+xml; charset=UTF-8"


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _paging(default_n=10):
    try:
        start = max(1, int(request.args.get("start-index", "1")))
    except ValueError:
        start = 1
    try:
        n = int(request.args.get("max-results", str(default_n)))
    except ValueError:
        n = default_n
    return start, max(1, min(n, 25))


def _feed(title, videos, start, per):
    """Render a video feed; `next` link only when the page came back full."""
    args = request.args.to_dict()
    self_qs = request.path + ("?" + urlencode(args) if args else "")
    next_qs = None
    if len(videos) >= per and start + per <= 50:
        args.update({"start-index": start + per, "max-results": per})
        next_qs = request.path + "?" + urlencode(args)
    yt.prefetch(videos)
    xml = render_template("ytfeed.xml", hp=config.HOSTPORT, path=request.path,
                          self_qs=self_qs, next_qs=next_qs, updated=_now(),
                          title=title, videos=videos, start=start, per=per,
                          total=start - 1 + len(videos) + (per if next_qs else 0))
    return Response(xml, mimetype=ATOM)


def _safe(fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        print(f"[youtube] {fn.__name__} failed: {e}")
        return []


# --- device registration --------------------------------------------------
@app.route("/youtube/accounts/registerDevice", methods=["GET", "POST"])
@app.route("/registerDevice", methods=["GET", "POST"])
def yt_register():
    dev = "".join(random.choices(string.ascii_lowercase + string.digits, k=7))
    body = f"DeviceId={dev}\nDeviceKey=ULxlVAAVMhZ2GeqZA/X1GgqEEIP1ibcd3S+42pkWfmk=\n"
    return Response(body, mimetype="text/plain")


@app.route("/schemas/2007/categories.cat")
def yt_categories():
    return Response(render_template("ytcategories.cat"), mimetype=ATOM)


# --- feeds -------------------------------------------------------------------
@app.route("/feeds/api/standardfeeds/<a>")
@app.route("/feeds/api/standardfeeds/<a>/<b>")
def yt_standard(a, b=None):
    start, n = _paging()
    feed = b or a
    title = {"most_viewed": "Most Viewed", "top_rated": "Top Rated",
             "most_recent": "Most Recent", "recently_featured": "Featured",
             "top_favorites": "Top Favorites",
             "most_popular": "Most Popular"}.get(feed, "Most Viewed")
    return _feed(title, _safe(yt.trending, start, n), start, n)


@app.route("/feeds/api/videos")
def yt_search():
    start, n = _paging()
    q = (request.args.get("vq") or request.args.get("q") or "").strip()
    if not q:
        return _feed("Search", [], start, n)
    order = request.args.get("orderby", "relevance")
    return _feed(f"Videos matching: {q}", _safe(yt.search, q, start, n, order),
                 start, n)


@app.route("/feeds/api/videos/<vid>")
def yt_single(vid):
    if not yt.valid_id(vid):
        abort(404)
    v = None
    try:
        v = yt.single(vid)
    except Exception as e:
        print(f"[youtube] single {vid} failed: {e}")
    if not v:
        abort(404)
    return Response(render_template("ytentry.xml", v=v, hp=config.HOSTPORT),
                    mimetype=ATOM)


@app.route("/feeds/api/videos/<vid>/related")
@app.route("/feeds/api/videos/<vid>/responses")
def yt_related(vid):
    start, n = _paging(8)
    if not yt.valid_id(vid):
        return _feed("Related", [], start, n)
    return _feed("Related videos", _safe(yt.related, vid, start, n), start, n)


@app.route("/feeds/api/users/<user>")
def yt_user(user):
    ch = None
    try:
        ch = yt.channel(user)
    except Exception as e:
        print(f"[youtube] channel {user} failed: {e}")
    if not ch:
        abort(404)
    return Response(render_template("ytuser.xml", ch=ch, user=user, updated=_now(),
                                    hp=config.HOSTPORT), mimetype=ATOM)


@app.route("/feeds/api/users/<user>/uploads")
def yt_uploads(user):
    start, n = _paging()
    return _feed(f"Uploads by {user}", _safe(yt.uploads, user, start, n), start, n)


# --- files -------------------------------------------------------------------
@app.route("/yt/thumb/<vid>.jpg")
def yt_thumb(vid):
    if not yt.valid_id(vid):
        abort(404)
    try:
        return send_file(yt.thumb(vid), mimetype="image/jpeg", max_age=86400)
    except Exception as e:
        print(f"[youtube] thumb {vid} failed: {e}")
        abort(404)


@app.route("/yt/video/<vid>.<fmt>")
def yt_video(vid, fmt):
    if not yt.valid_id(vid) or fmt not in ("mp4", "3gp"):
        abort(404)
    try:
        path = yt.get_video(vid, fmt)
    except Exception as e:
        print(f"[youtube] video {vid}.{fmt} failed: {e}")
        return Response(f"Video unavailable: {e}", status=404, mimetype="text/plain")
    mime = "video/mp4" if fmt == "mp4" else "video/3gpp"
    return send_file(path, mimetype=mime, conditional=True)


# --- phone helper page (works in IE Mobile 6 / Opera Mobile) ----------------
@app.route("/hd2")
def hd2_page():
    ip = config.HOST
    rows = "".join(f"<li>{h}</li>" for h in config.YT_HOSTS)
    html = f"""<html><head><meta name="viewport" content="width=device-width">
<title>SenseRevive HD2</title></head><body style="font-family:Tahoma">
<h3>SenseRevive - YouTube</h3>
<p>Server: <b>{ip}</b></p>
<p><a href="/hd2/youtube-on.cab">1. Install youtube-on.cab</a><br>
(points these names at this PC:)</p><ul>{rows}</ul>
<p>2. Soft-reset the phone, then open YouTube.</p>
<p><a href="/hd2/youtube-off.cab">Undo: youtube-off.cab</a></p>
<p>Test: <a href="/feeds/api/standardfeeds/US/most_viewed?max-results=3">feed</a></p>
</body></html>"""
    return Response(html, mimetype="text/html")


@app.route("/hd2/youtube-<mode>.cab")
def hd2_cab(mode):
    if mode not in ("on", "off"):
        abort(404)
    data = yt.hosts_cab(config.HOST, enable=(mode == "on"))
    if data is None:
        return Response("makecab is not available on this PC - "
                        "set the hosts entries by hand (see README).",
                        status=501, mimetype="text/plain")
    return Response(data, mimetype="application/vnd.ms-cab-compressed",
                    headers={"Content-Disposition":
                             f"attachment; filename=youtube-{mode}.cab"})
