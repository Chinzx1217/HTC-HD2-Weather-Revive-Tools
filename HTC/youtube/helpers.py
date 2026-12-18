"""
YouTube backend for the HTC YouTube app (old GData v2 API, 2009 era).

  metadata : YouTube Data API v3 if config.YOUTUBE_API_KEY is set,
             otherwise yt-dlp (no key, no account)
  thumbs   : i.ytimg.com JPEGs, re-served over plain http (the phone has no
             modern TLS)
  videos   : yt-dlp download -> ffmpeg -> H.264 Baseline + AAC (.mp4) and a
             small .3gp, cached on disk for VIDEO_KEEP_DAYS
"""
import base64
import importlib.util
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone

import requests

import config

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "youtube")
VID_DIR = os.path.join(CACHE, "videos")
THUMB_DIR = os.path.join(CACHE, "thumbs")
for _d in (VID_DIR, THUMB_DIR):
    os.makedirs(_d, exist_ok=True)

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_CHAN_RE = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_BELOW_NORMAL = 0x00004000  # Windows: keep the PC responsive while encoding


def valid_id(vid):
    return bool(vid and _ID_RE.match(vid))


# ---------------------------------------------------------------------------
# tool checks (used by the dashboard)
# ---------------------------------------------------------------------------
def ffmpeg_path():
    ff = config.FFMPEG
    if os.path.isfile(ff):
        return ff
    return shutil.which(ff)


def ytdlp_ok():
    return importlib.util.find_spec("yt_dlp") is not None


def using_api():
    return bool(config.YOUTUBE_API_KEY)


# ---------------------------------------------------------------------------
# normalised video record (what the templates use)
# ---------------------------------------------------------------------------
def _clean(s, limit=None):
    s = _CTRL_RE.sub("", s or "")
    return s[:limit] if limit else s


def _iso(ts=None):
    dt = datetime.fromtimestamp(ts, timezone.utc) if ts else datetime.now(timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _video(vid, title, channel="", channel_id="", desc="", published=None,
           seconds=0, views=0):
    return {
        "id": vid,
        "title": _clean(title) or vid,
        "channel": _clean(channel) or "YouTube",
        "channel_id": channel_id or "",
        "description": _clean(desc, 1000),
        "published": published or _iso(),
        "seconds": int(seconds or 0),
        "views": int(views or 0),
    }


# ---------------------------------------------------------------------------
# Data API v3 (key mode) — plain requests, no google client library needed
# ---------------------------------------------------------------------------
def _api(path, **params):
    params["key"] = config.YOUTUBE_API_KEY
    r = requests.get("https://www.googleapis.com/youtube/v3/" + path,
                     params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def _iso_dur(d):
    m = re.match(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", d or "")
    if not m:
        return 0
    dd, hh, mm, ss = (int(x or 0) for x in m.groups())
    return ((dd * 24 + hh) * 60 + mm) * 60 + ss


def _api_items(items):
    out = []
    for it in items:
        sn = it.get("snippet", {})
        out.append(_video(
            it["id"], sn.get("title"), sn.get("channelTitle"), sn.get("channelId"),
            sn.get("description"),
            (sn.get("publishedAt") or "").replace("Z", ".000Z") or None,
            _iso_dur(it.get("contentDetails", {}).get("duration")),
            it.get("statistics", {}).get("viewCount", 0)))
    return out


def _api_videos(ids):
    if not ids:
        return []
    items = _api("videos", part="snippet,contentDetails,statistics",
                 id=",".join(ids[:50])).get("items", [])
    order = {v: i for i, v in enumerate(ids)}
    items.sort(key=lambda it: order.get(it["id"], 999))
    return _api_items(items)


def _api_search(q, n, order="relevance"):
    res = _api("search", part="snippet", q=q, type="video", maxResults=min(n, 50),
               order=order, safeSearch="none")
    return _api_videos([i["id"]["videoId"] for i in res.get("items", [])])


# ---------------------------------------------------------------------------
# yt-dlp (no-key mode)
# ---------------------------------------------------------------------------
def _ydl_opts(**extra):
    o = {"quiet": True, "no_warnings": True, "noprogress": True}
    ff = ffmpeg_path()
    if ff:
        o["ffmpeg_location"] = ff
    o.update(extra)
    return o


def _ydl_list(url, n):
    import yt_dlp
    with yt_dlp.YoutubeDL(_ydl_opts(extract_flat="in_playlist",
                                    playlistend=n)) as y:
        info = y.extract_info(url, download=False) or {}
    out = []
    for e in info.get("entries") or []:
        if not e or not valid_id(e.get("id")):
            continue
        out.append(_video(
            e["id"], e.get("title"),
            e.get("channel") or e.get("uploader") or info.get("channel"),
            e.get("channel_id") or info.get("channel_id"),
            e.get("description"),
            _iso(e["timestamp"]) if e.get("timestamp") else None,
            e.get("duration") or 0, e.get("view_count") or 0))
    return out, info


def _ydl_one(vid):
    import yt_dlp
    with yt_dlp.YoutubeDL(_ydl_opts(skip_download=True)) as y:
        return y.extract_info("https://www.youtube.com/watch?v=" + vid,
                              download=False, process=False) or {}


# ---------------------------------------------------------------------------
# public metadata functions — each returns (videos, total) or similar
# ---------------------------------------------------------------------------
def search(q, start, n, order="relevance"):
    want = start - 1 + n
    if using_api():
        api_order = {"published": "date", "viewCount": "viewCount",
                     "rating": "rating"}.get(order, "relevance")
        vids = _api_search(q, want, api_order)
    else:
        vids, _ = _ydl_list(f"ytsearch{want}:{q}", want)
    return vids[start - 1:start - 1 + n]


def trending(start, n):
    want = start - 1 + n
    if using_api():
        res = _api("videos", part="snippet,contentDetails,statistics",
                   chart="mostPopular", regionCode=config.YT_REGION,
                   maxResults=min(want, 50))
        vids = _api_items(res.get("items", []))
    else:
        vids, _ = _ydl_list(f"ytsearch{want}:{config.YT_HOME_QUERY}", want)
    return vids[start - 1:start - 1 + n]


def single(vid):
    if using_api():
        v = _api_videos([vid])
        return v[0] if v else None
    e = _ydl_one(vid)
    if not e.get("id"):
        return None
    return _video(vid, e.get("title"), e.get("channel") or e.get("uploader"),
                  e.get("channel_id"), e.get("description"),
                  _iso(e["timestamp"]) if e.get("timestamp") else None,
                  e.get("duration"), e.get("view_count"))


def related(vid, start, n):
    # Neither API offers "related" any more: search for the video's title.
    v = single(vid)
    if not v:
        return []
    vids = search(v["title"], 1, start - 1 + n + 1)
    vids = [x for x in vids if x["id"] != vid]
    return vids[start - 1:start - 1 + n]


def _channel_url(user):
    if _CHAN_RE.match(user):
        return "https://www.youtube.com/channel/" + user
    return "https://www.youtube.com/@" + user.replace(" ", "")


def channel(user):
    """-> dict(title, description, id, subscribers, views, published) or None"""
    if using_api():
        cid = user if _CHAN_RE.match(user) else None
        if not cid:
            res = _api("search", part="snippet", q=user, type="channel", maxResults=1)
            items = res.get("items", [])
            if not items:
                return None
            cid = items[0]["snippet"]["channelId"]
        items = _api("channels", part="snippet,statistics", id=cid).get("items", [])
        if not items:
            return None
        sn, st = items[0]["snippet"], items[0].get("statistics", {})
        return {"id": cid, "title": _clean(sn.get("title")),
                "description": _clean(sn.get("description"), 1000),
                "country": sn.get("country", ""),
                "published": sn.get("publishedAt", _iso()),
                "subscribers": st.get("subscriberCount", 0),
                "views": st.get("viewCount", 0)}
    try:
        _, info = _ydl_list(_channel_url(user) + "/videos", 1)
    except Exception:
        return None
    if not info:
        return None
    return {"id": info.get("channel_id", ""),
            "title": _clean(info.get("channel") or info.get("title") or user),
            "description": _clean(info.get("description"), 1000),
            "country": "", "published": _iso(),
            "subscribers": info.get("channel_follower_count") or 0, "views": 0}


def uploads(user, start, n):
    want = start - 1 + n
    if using_api():
        ch = channel(user)
        if not ch:
            return []
        upl = "UU" + ch["id"][2:]
        res = _api("playlistItems", part="snippet", playlistId=upl,
                   maxResults=min(want, 50))
        ids = [i["snippet"]["resourceId"]["videoId"] for i in res.get("items", [])]
        vids = _api_videos(ids)
    else:
        vids, _ = _ydl_list(_channel_url(user) + "/videos", want)
    return vids[start - 1:start - 1 + n]


# ---------------------------------------------------------------------------
# thumbnails
# ---------------------------------------------------------------------------
def thumb(vid):
    path = os.path.join(THUMB_DIR, vid + ".jpg")
    if os.path.isfile(path) and os.path.getsize(path) > 0:
        return path
    r = requests.get(f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", timeout=15)
    r.raise_for_status()
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(r.content)
    os.replace(tmp, path)
    return path


# ---------------------------------------------------------------------------
# videos: download + transcode
# ---------------------------------------------------------------------------
_locks = {}
_locks_guard = threading.Lock()


def _lock(vid):
    with _locks_guard:
        return _locks.setdefault(vid, threading.Lock())


def video_file(vid, fmt):
    return os.path.join(VID_DIR, f"{vid}.{fmt}")


def ready(vid):
    return all(os.path.isfile(video_file(vid, f)) for f in ("mp4", "3gp"))


class VideoError(Exception):
    pass


def _download(vid, workdir):
    import yt_dlp
    h = config.VIDEO_MAX_HEIGHT
    limit = config.VIDEO_MAX_MINUTES * 60
    reason = []

    def _filter(info, *, incomplete=False):
        if info.get("is_live"):
            reason.append("live streams are not supported")
        elif limit and (info.get("duration") or 0) > limit:
            reason.append(f"longer than {config.VIDEO_MAX_MINUTES} min")
        return reason[-1] if reason else None

    opts = _ydl_opts(
        format=f"18/b[height<={max(h, 360)}][ext=mp4]/bv*[height<={max(h, 360)}]+ba/b",
        outtmpl=os.path.join(workdir, "src.%(ext)s"),
        noplaylist=True, match_filter=_filter)
    with yt_dlp.YoutubeDL(opts) as y:
        y.extract_info("https://www.youtube.com/watch?v=" + vid, download=True)
    if reason:
        raise VideoError(reason[-1])
    for f in os.listdir(workdir):
        if f.startswith("src.") and not f.endswith(".part"):
            return os.path.join(workdir, f)
    raise VideoError("yt-dlp produced no file")


def _even_scale(w, h):
    return (f"scale=w={w}:h={h}:force_original_aspect_ratio=decrease,"
            "scale=trunc(iw/2)*2:trunc(ih/2)*2")


def _transcode(src, workdir):
    ff = ffmpeg_path()
    if not ff:
        raise VideoError("ffmpeg not found (set FFMPEG in config.py)")
    h = config.VIDEO_MAX_HEIGHT
    w = h * 16 // 9
    mp4 = os.path.join(workdir, "out.mp4")
    gp3 = os.path.join(workdir, "out.3gp")
    common = ["-map", "0:v:0", "-map", "0:a:0?", "-c:v", "libx264",
              "-profile:v", "baseline", "-pix_fmt", "yuv420p", "-preset", "veryfast",
              "-c:a", "aac", "-movflags", "+faststart"]
    cmd = [ff, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
           # HD2-friendly MP4: <=640x360, Baseline 3.0, ~700 kbps, AAC stereo
           *common, "-vf", _even_scale(w, h), "-level", "3.0",
           "-b:v", "700k", "-maxrate", "900k", "-bufsize", "1800k", "-fpsmax", "30",
           "-b:a", "96k", "-ar", "44100", "-ac", "2", mp4,
           # small 3GP for weak connections: 320x240 Baseline 1.3, AAC mono
           *common, "-vf", _even_scale(320, 240), "-level", "1.3",
           "-b:v", "256k", "-maxrate", "300k", "-bufsize", "600k", "-fpsmax", "15",
           "-b:a", "48k", "-ar", "22050", "-ac", "1", "-f", "3gp", gp3]
    kw = {"capture_output": True, "text": True}
    if sys.platform == "win32":
        kw["creationflags"] = _BELOW_NORMAL
    p = subprocess.run(cmd, **kw)
    if p.returncode != 0:
        raise VideoError("ffmpeg failed: " + (p.stderr or "").strip()[-300:])
    return mp4, gp3


def get_video(vid, fmt):
    """Return the path of a ready-to-play file; converts on first request."""
    if fmt not in ("mp4", "3gp"):
        raise VideoError("unknown format")
    target = video_file(vid, fmt)
    if os.path.isfile(target):
        return target
    with _lock(vid):
        if os.path.isfile(target):
            return target
        t0 = time.time()
        print(f"[youtube] converting {vid} ...")
        with tempfile.TemporaryDirectory(dir=CACHE, prefix="work_") as wd:
            src = _download(vid, wd)
            mp4, gp3 = _transcode(src, wd)
            os.replace(mp4, video_file(vid, "mp4"))
            os.replace(gp3, video_file(vid, "3gp"))
        print(f"[youtube] {vid} ready in {time.time() - t0:.0f}s")
    return target


# background pre-conversion of the first videos of each list ---------------
_pre_q = queue.Queue()
_pre_seen = set()


def _pre_worker():
    while True:
        vid = _pre_q.get()
        try:
            if not ready(vid):
                get_video(vid, "mp4")
        except Exception as e:
            print(f"[youtube] prefetch {vid} skipped: {e}")
        finally:
            _pre_q.task_done()


def prefetch(videos):
    if config.YT_PREFETCH <= 0 or not ffmpeg_path():
        return
    for v in videos[:config.YT_PREFETCH]:
        if v["id"] not in _pre_seen and not ready(v["id"]):
            _pre_seen.add(v["id"])
            _pre_q.put(v["id"])


def _cleanup_loop():
    while True:
        cutoff = time.time() - config.VIDEO_KEEP_DAYS * 86400
        for d in (VID_DIR, THUMB_DIR):
            for f in os.listdir(d):
                p = os.path.join(d, f)
                try:
                    if os.path.isfile(p) and os.path.getmtime(p) < cutoff:
                        os.remove(p)
                except OSError:
                    pass
        _pre_seen.clear()
        time.sleep(3600)


def start_background():
    threading.Thread(target=_pre_worker, daemon=True).start()
    threading.Thread(target=_cleanup_loop, daemon=True).start()


# ---------------------------------------------------------------------------
# phone hosts entries (HKLM\Comm\Tcpip\Hosts) as a WM provisioning document
# ---------------------------------------------------------------------------
def hosts_setup_xml(ip, enable=True):
    ip_b64 = base64.b64encode(bytes(int(x) for x in ip.split("."))).decode()
    never = base64.b64encode(b"\x99" * 8).decode()
    parts = []
    for h in config.YT_HOSTS:
        key = "HKLM\\Comm\\Tcpip\\Hosts\\" + h
        if enable:
            parts.append(
                f'<characteristic type="{key}">'
                f'<parm name="ipaddr" value="{ip_b64}" datatype="binary"/>'
                f'<parm name="ExpireTime" value="{never}" datatype="binary"/>'
                "</characteristic>")
        else:
            parts.append(f'<nocharacteristic type="{key}"/>')
    return ('<wap-provisioningdoc><characteristic type="Registry">'
            + "".join(parts) + "</characteristic></wap-provisioningdoc>")


def hosts_cab(ip, enable=True):
    """Build an installable .cab (only _setup.xml inside) with makecab.
    Returns the bytes, or None when makecab isn't available (non-Windows)."""
    mk = shutil.which("makecab")
    if not mk:
        return None
    with tempfile.TemporaryDirectory(dir=CACHE, prefix="cab_") as wd:
        xml = os.path.join(wd, "_setup.xml")
        with open(xml, "w", encoding="utf-8") as f:
            f.write(hosts_setup_xml(ip, enable))
        out = os.path.join(wd, "out.cab")
        p = subprocess.run([mk, xml, out], cwd=wd, capture_output=True)
        if p.returncode != 0 or not os.path.isfile(out):
            return None
        with open(out, "rb") as f:
            return f.read()


def hosts_reg_bytes(ip):
    """'C0 A8 01 14' — what to type in TRE for a manual setup."""
    return " ".join(f"{int(x):02X}" for x in ip.split("."))
