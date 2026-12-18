"""
Bluesky (AT Protocol) client + conversion to 2010 Twitter v1 objects, so the
HTC Peep app (Twitter, plain HTTP) can show a real, live timeline again.

Log in to Peep with your Bluesky handle (e.g. name.bsky.social) and a
Bluesky *App password* (Settings -> Privacy and security -> App passwords).
"""
import hashlib
import json
import os
import threading
import time
from datetime import datetime, timezone

import requests

import config

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache", "twitter")
IMG_DIR = os.path.join(CACHE, "img")
os.makedirs(IMG_DIR, exist_ok=True)
IDS_FILE = os.path.join(CACHE, "ids.json")
SESS_FILE = os.path.join(CACHE, "sessions.json")

PDS = getattr(config, "BSKY_SERVICE", "https://bsky.social").rstrip("/")


class BskyError(Exception):
    def __init__(self, status, msg):
        super().__init__(msg)
        self.status = status


# ---------------------------------------------------------------------------
# numeric ids <-> AT URIs.  Status ids are time-ordered (since_id/max_id work)
# ---------------------------------------------------------------------------
_lock = threading.Lock()
_ids = {}       # "s:<id>" -> [uri, cid]   "u:<id>" -> did


def _load():
    global _ids
    try:
        with open(IDS_FILE, encoding="utf-8") as f:
            _ids = json.load(f)
    except Exception:
        _ids = {}


_load()
_dirty = [0]


def _save_soon():
    _dirty[0] += 1
    if _dirty[0] % 20:
        return
    _flush()


def _flush():
    with _lock:
        if len(_ids) > 50000:          # keep the file small
            for k in list(_ids)[:len(_ids) - 40000]:
                del _ids[k]
        data = json.dumps(_ids)
    tmp = IDS_FILE + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(data)
    os.replace(tmp, IDS_FILE)


def _parse_time(s):
    try:
        return datetime.fromisoformat((s or "").replace("Z", "+00:00"))
    except Exception:
        return datetime.now(timezone.utc)


def status_id(uri, cid, when):
    """ms timestamp * 1000 + 3 hash digits  (< 2^53, sorts by time)"""
    ms = int(_parse_time(when).timestamp() * 1000)
    sid = ms * 1000 + int(hashlib.sha1(uri.encode()).hexdigest()[:6], 16) % 1000
    k = f"s:{sid}"
    if k not in _ids:
        with _lock:
            _ids[k] = [uri, cid]
        _save_soon()
    return sid


def lookup_status(sid):
    v = _ids.get(f"s:{sid}")
    return (v[0], v[1]) if v else (None, None)


def user_id(did):
    uid = int(hashlib.sha1(did.encode()).hexdigest()[:12], 16)
    k = f"u:{uid}"
    if k not in _ids:
        with _lock:
            _ids[k] = did
        _save_soon()
    return uid


def lookup_user(uid):
    return _ids.get(f"u:{uid}")


# ---------------------------------------------------------------------------
# sessions
# ---------------------------------------------------------------------------
class Session:
    def __init__(self, did, handle, access, refresh):
        self.did, self.handle, self.access, self.refresh = did, handle, access, refresh
        self.cursors = {}            # (endpoint, page) -> cursor

    def _call(self, method, nsid, params=None, body=None, retry=True):
        url = f"{PDS}/xrpc/{nsid}"
        h = {"Authorization": "Bearer " + self.access}
        if method == "GET":
            r = requests.get(url, params=params, headers=h, timeout=20)
        else:
            r = requests.post(url, json=body or {}, headers=h, timeout=20)
        if r.status_code in (400, 401) and retry and "xpired" in r.text:
            self._refresh()
            return self._call(method, nsid, params, body, retry=False)
        if r.status_code >= 400:
            raise BskyError(r.status_code, r.text[:200])
        return r.json() if r.content else {}

    def get(self, nsid, **params):
        return self._call("GET", nsid, params=params)

    def post(self, nsid, body):
        return self._call("POST", nsid, body=body)

    def _refresh(self):
        r = requests.post(f"{PDS}/xrpc/com.atproto.server.refreshSession",
                          headers={"Authorization": "Bearer " + self.refresh},
                          timeout=20)
        if r.status_code >= 400:
            raise BskyError(401, "session expired - log in again")
        j = r.json()
        self.access, self.refresh = j["accessJwt"], j["refreshJwt"]
        save_sessions()


_sessions = {}      # token or "basic:<user>:<passhash>" -> Session


def login(identifier, password):
    r = requests.post(f"{PDS}/xrpc/com.atproto.server.createSession",
                      json={"identifier": identifier.strip().lstrip("@"),
                            "password": password}, timeout=20)
    if r.status_code >= 400:
        raise BskyError(401, "Invalid user name or password")
    j = r.json()
    return Session(j["did"], j["handle"], j["accessJwt"], j["refreshJwt"])


def put_session(key, s):
    _sessions[key] = s
    save_sessions()


def get_session(key):
    return _sessions.get(key)


def basic_session(user, password):
    key = "basic:" + user + ":" + hashlib.sha256(password.encode()).hexdigest()[:16]
    s = _sessions.get(key)
    if not s:
        s = login(user, password)
        _sessions[key] = s          # not persisted: Basic re-sends the password
    return s


def save_sessions():
    data = {k: [s.did, s.handle, s.access, s.refresh]
            for k, s in _sessions.items() if not k.startswith("basic:")}
    tmp = SESS_FILE + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, SESS_FILE)


def _load_sessions():
    try:
        with open(SESS_FILE, encoding="utf-8") as f:
            for k, v in json.load(f).items():
                _sessions[k] = Session(*v)
    except Exception:
        pass


_load_sessions()


# ---------------------------------------------------------------------------
# conversion to Twitter v1 (2010) objects
# ---------------------------------------------------------------------------
def tw_time(s):
    return _parse_time(s).astimezone(timezone.utc).strftime("%a %b %d %H:%M:%S +0000 %Y")


def as_jpeg(url):
    """cdn.bsky.app sends WebP unless asked; the HD2 needs JPEG."""
    if "@" not in url.rsplit("/", 1)[-1]:
        url += "@jpeg"
    return url.replace("@webp", "@jpeg")


def img_url(url, hp):
    if not url:
        return f"http://{hp}/tw/default_avatar.png"
    url = as_jpeg(url.replace("/img/avatar/", "/img/avatar_thumbnail/"))
    return f"http://{hp}/tw/img?u=" + requests.utils.quote(url, safe="")


def user_obj(p, hp, following=None):
    did = p.get("did", "")
    return {
        "id": user_id(did), "id_str": str(user_id(did)),
        "name": p.get("displayName") or p.get("handle", ""),
        "screen_name": p.get("handle", ""),
        "location": "", "description": (p.get("description") or "")[:160],
        "url": None, "protected": False,
        "profile_image_url": img_url(p.get("avatar"), hp),
        "followers_count": p.get("followersCount", 0),
        "friends_count": p.get("followsCount", 0),
        "statuses_count": p.get("postsCount", 0),
        "favourites_count": 0,
        "created_at": tw_time(p.get("createdAt") or p.get("indexedAt")),
        "utc_offset": 0, "time_zone": "UTC", "verified": False,
        "following": bool((p.get("viewer") or {}).get("following"))
        if following is None else following,
        "notifications": False, "geo_enabled": False, "lang": "en",
        "profile_background_color": "C0DEED", "profile_text_color": "333333",
        "profile_link_color": "0084B4", "profile_sidebar_fill_color": "DDEEF6",
        "profile_sidebar_border_color": "C0DEED",
        "profile_background_image_url": "", "profile_background_tile": False,
        "profile_use_background_image": False, "contributors_enabled": False,
    }


def _post_text(post, hp, sid):
    rec = post.get("record") or {}
    text = rec.get("text", "")
    emb = post.get("embed") or {}
    t = emb.get("$type", "")
    if "images" in t or (emb.get("media") or {}).get("images"):
        imgs = emb.get("images") or (emb.get("media") or {}).get("images") or []
        if imgs:
            text += f" [pic: http://{hp}/tw/pic/{sid}]"
    if "external" in t and emb.get("external"):
        text += " " + emb["external"].get("uri", "")
    if "record" in t:
        q = emb.get("record") or {}
        q = q.get("record", q)
        qa = (q.get("author") or {}).get("handle")
        qt = (q.get("value") or {}).get("text")
        if qa and qt:
            text += f" [QT @{qa}: {qt}]"
    return text


def status_obj(post, hp, reason=None):
    """post = a Bluesky PostView; reason = feed item reason (repost)."""
    rec = post.get("record") or {}
    author = post.get("author") or {}
    sid = status_id(post["uri"], post["cid"], rec.get("createdAt") or post.get("indexedAt"))
    viewer = post.get("viewer") or {}
    st = {
        "id": sid, "id_str": str(sid),
        "created_at": tw_time(rec.get("createdAt") or post.get("indexedAt")),
        "text": _post_text(post, hp, sid),
        "source": "Bluesky", "truncated": False,
        "in_reply_to_status_id": None, "in_reply_to_user_id": None,
        "in_reply_to_screen_name": None,
        "favorited": bool(viewer.get("like")),
        "retweeted": bool(viewer.get("repost")),
        "retweet_count": post.get("repostCount", 0),
        "geo": None, "coordinates": None, "place": None, "contributors": None,
        "user": user_obj(author, hp),
    }
    if reason and "reasonRepost" in reason.get("$type", ""):
        by = reason.get("by") or {}
        rid = status_id(post["uri"] + "#rp" + by.get("did", ""), post["cid"],
                        reason.get("indexedAt"))
        inner = dict(st)
        st = dict(st)
        st.update({"id": rid, "id_str": str(rid),
                   "created_at": tw_time(reason.get("indexedAt")),
                   "text": f"RT @{author.get('handle')}: {inner['text']}",
                   "user": user_obj(by, hp), "retweeted_status": inner})
        with _lock:
            _ids[f"s:{rid}"] = [post["uri"], post["cid"]]
    return st


def feed_items(items, hp):
    out = []
    for it in items:
        try:
            out.append(status_obj(it["post"], hp, it.get("reason")))
        except Exception as e:
            print(f"[twitter] skip item: {e}")
    return out


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def flush():
    try:
        _flush()
    except Exception:
        pass
