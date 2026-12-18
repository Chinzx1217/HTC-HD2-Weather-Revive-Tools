"""
2010 Twitter API (as used by HTC Peep over plain HTTP on twitter.com /
api.twitter.com) served from a live Bluesky account.

Known Peep traffic (Taddong advisory TAD-2011-001, HD2 / WM 6.5):
  GET  /oauth/request_token
  GET  /oauth/authorize?oauth_token=...          (HTML login form, scraped)
  POST /oauth/authorize  authenticity_token, oauth_token,
                         session[username_or_email], session[password]
  GET  /statuses/friends_timeline.json?count=50&page=1   (Basic and/or OAuth)
  GET  /statuses/mentions.json  /favorites.json  /direct_messages.json
"""
import base64
import html
import os
import re
import secrets
import time
from urllib.parse import unquote, urlencode
from xml.sax.saxutils import escape

import requests
from flask import Response, abort, redirect, request, send_file

import config
from config import app
import twitter.bsky as B

# --------------------------------------------------------------------------
# output helpers
# --------------------------------------------------------------------------
_SINGULAR = {"statuses": "status", "users": "user", "ids": "id",
             "direct-messages": "direct_message", "results": "result"}


def _xml(tag, v):
    if isinstance(v, dict):
        return f"<{tag}>" + "".join(_xml(k, x) for k, x in v.items()) + f"</{tag}>"
    if isinstance(v, list):
        item = _SINGULAR.get(tag, "item")
        return f'<{tag} type="array">' + "".join(_xml(item, x) for x in v) + f"</{tag}>"
    if v is None:
        return f"<{tag}/>"
    if isinstance(v, bool):
        v = "true" if v else "false"
    return f"<{tag}>{escape(str(v))}</{tag}>"


def out(obj, fmt, root):
    if fmt == "xml":
        body = '<?xml version="1.0" encoding="UTF-8"?>\n' + _xml(root, obj)
        return Response(body, mimetype="application/xml")
    import json
    return Response(json.dumps(obj, ensure_ascii=False), mimetype="application/json")


def err(code, msg, fmt="json"):
    if fmt == "xml":
        body = ('<?xml version="1.0" encoding="UTF-8"?>\n<hash><request>'
                f'{escape(request.path)}</request><error>{escape(msg)}</error></hash>')
        return Response(body, status=code, mimetype="application/xml")
    import json
    return Response(json.dumps({"error": msg, "request": request.path}),
                    status=code, mimetype="application/json")


def tw_route(path, methods=("GET",)):
    """Register /path.<fmt> and /1/path.<fmt> (api.twitter.com/1/...)."""
    def deco(fn):
        for p in (path, "/1" + path):
            app.add_url_rule(p + ".<fmt>", "tw" + p.replace("/", "_") + p[:2],
                             fn, methods=list(methods))
        return fn
    return deco


def hp():
    return config.HOSTPORT


# --------------------------------------------------------------------------
# auth
# --------------------------------------------------------------------------
def _oauth_params():
    a = request.headers.get("Authorization", "")
    p = {}
    if a.startswith("OAuth "):
        for k, v in re.findall(r'(\w+)="([^"]*)"', a):
            p[k] = unquote(v)
    for src in (request.args, request.form):
        for k, v in src.items():
            if k.startswith("oauth_") or k.startswith("x_auth_"):
                p.setdefault(k, v)
    return p


def session():
    a = request.headers.get("Authorization", "")
    tok = _oauth_params().get("oauth_token")
    if tok and B.get_session(tok):
        return B.get_session(tok)
    if a.startswith("Basic "):
        try:
            user, pw = base64.b64decode(a[6:]).decode("utf-8").split(":", 1)
            return B.basic_session(user, pw)
        except Exception as e:
            print(f"[twitter] basic login failed: {e}")
    return None


def need_session(fmt):
    s = session()
    if not s:
        return None, err(401, "Could not authenticate you.", fmt)
    return s, None


def _num(name, default, lo=1, hi=200):
    try:
        return max(lo, min(hi, int(request.values.get(name, default))))
    except ValueError:
        return default


# --------------------------------------------------------------------------
# OAuth 1.0a — enough of it for Peep. The "password" is a Bluesky App password
# --------------------------------------------------------------------------
_pending = {}   # request token -> {"callback", "verifier", "session", "t"}


@app.route("/oauth/request_token", methods=["GET", "POST"])
def tw_request_token():
    p = _oauth_params()
    tok = "rt" + secrets.token_hex(12)
    _pending[tok] = {"callback": p.get("oauth_callback", "oob"), "t": time.time()}
    return Response(urlencode({"oauth_token": tok,
                               "oauth_token_secret": secrets.token_hex(16),
                               "oauth_callback_confirmed": "true"}),
                    mimetype="text/plain")


def _login_page(tok, error=""):
    at = secrets.token_hex(20)
    e = f'<div class="error notice"><p>{html.escape(error)}</p></div>' if error else ""
    page = f"""<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Strict//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd">
<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"/>
<meta name="viewport" content="width=device-width"/><title>Twitter / Authorize an application</title></head>
<body><div id="bd"><h2>An application would like to connect to your account</h2>
<p>Sign in with your <b>Bluesky</b> handle and an <b>App password</b>.</p>{e}
<form action="http://{hp()}/oauth/authorize" id="login_form" method="post">
<div style="margin:0;padding:0"><input name="authenticity_token" type="hidden" value="{at}" /></div>
<input id="oauth_token" name="oauth_token" type="hidden" value="{html.escape(tok)}" />
<fieldset class="sign-in"><label for="username_or_email">Username or Email:</label>
<input id="username_or_email" name="session[username_or_email]" type="text" />
<label for="session[password]">Password:</label>
<input id="session[password]" name="session[password]" type="password" />
<input class="submit button selected" id="allow" type="submit" value="Allow" />
<input class="submit button" id="deny" name="deny" type="submit" value="Deny" />
</fieldset></form></div></body></html>"""
    return Response(page, mimetype="text/html")


@app.route("/oauth/authorize", methods=["GET"])
@app.route("/oauth/authenticate", methods=["GET"])
def tw_authorize_form():
    tok = request.args.get("oauth_token", "")
    if tok not in _pending:
        _pending[tok] = {"callback": "oob", "t": time.time()}
    return _login_page(tok)


@app.route("/oauth/authorize", methods=["POST"])
@app.route("/oauth/authenticate", methods=["POST"])
def tw_authorize_post():
    tok = request.form.get("oauth_token", "")
    user = request.form.get("session[username_or_email]", "")
    pw = request.form.get("session[password]", "")
    pend = _pending.setdefault(tok, {"callback": "oob", "t": time.time()})
    try:
        s = B.login(user, pw)
    except Exception as e:
        print(f"[twitter] login failed for {user}: {e}")
        return _login_page(tok, "Invalid user name or password")
    verifier = str(secrets.randbelow(9000000) + 1000000)
    pend.update({"verifier": verifier, "session": s})
    print(f"[twitter] {s.handle} signed in")
    cb = pend.get("callback") or "oob"
    q = urlencode({"oauth_token": tok, "oauth_verifier": verifier})
    if cb != "oob":
        return redirect(cb + ("&" if "?" in cb else "?") + q, code=302)
    page = f"""<html><head><title>Twitter / Authorize an application</title></head>
<body><div id="bd"><h2>You've successfully granted access</h2>
<p>Next, return to the application and enter this PIN to complete the process.</p>
<div id="oauth_pin"><p><span id="code-desc">PIN:</span> <code>{verifier}</code></p></div>
<p><a href="oauth:?{q}">continue</a></p></div></body></html>"""
    return Response(page, mimetype="text/html")


@app.route("/oauth/access_token", methods=["GET", "POST"])
def tw_access_token():
    p = _oauth_params()
    s = None
    if p.get("x_auth_mode") == "client_auth":           # xAuth
        try:
            s = B.login(p.get("x_auth_username", ""), p.get("x_auth_password", ""))
        except Exception:
            return Response("Invalid user name or password", status=401)
    else:
        pend = _pending.pop(p.get("oauth_token", ""), None)
        if pend and pend.get("session"):
            s = pend["session"]
        elif len(_pending) and not p.get("oauth_token"):
            # some clients drop the token here: take the newest signed-in one
            done = [k for k, v in _pending.items() if v.get("session")]
            if done:
                s = _pending.pop(done[-1])["session"]
    if not s:
        return Response("Invalid / expired Token", status=401, mimetype="text/plain")
    tok = "at" + secrets.token_hex(16)
    B.put_session(tok, s)
    return Response(urlencode({"oauth_token": tok,
                               "oauth_token_secret": secrets.token_hex(16),
                               "user_id": B.user_id(s.did),
                               "screen_name": s.handle}), mimetype="text/plain")


# --------------------------------------------------------------------------
# timelines
# --------------------------------------------------------------------------
def _page(s, key, nsid, list_key, **params):
    """One page of a cursor-based Bluesky list, with Twitter page= paging."""
    page = _num("page", 1, 1, 50)
    count = _num("count", 20, 1, 100)
    cursor = None
    if page > 1:
        cursor = s.cursors.get((key, page))
        if cursor is None:
            # walk forward from page 1
            for pg in range(1, page):
                c = s.cursors.get((key, pg))
                j = s.get(nsid, limit=count, **({"cursor": c} if c else {}), **params)
                s.cursors[(key, pg + 1)] = j.get("cursor")
                if not j.get("cursor"):
                    return []
            cursor = s.cursors.get((key, page))
    j = s.get(nsid, limit=count, **({"cursor": cursor} if cursor else {}), **params)
    s.cursors[(key, page + 1)] = j.get("cursor")
    return j.get(list_key, [])


def _id_filter(statuses):
    since = request.values.get("since_id")
    maxid = request.values.get("max_id")
    if since and since.isdigit():
        statuses = [x for x in statuses if x["id"] > int(since)]
    if maxid and maxid.isdigit():
        statuses = [x for x in statuses if x["id"] <= int(maxid)]
    return statuses


def _timeline(fmt, fn):
    s, e = need_session(fmt)
    if e:
        return e
    try:
        return out(_id_filter(fn(s)), fmt, "statuses")
    except B.BskyError as x:
        return err(x.status if x.status < 500 else 502, str(x), fmt)
    except Exception as x:
        print(f"[twitter] {request.path} failed: {x}")
        return err(502, "Bluesky unreachable", fmt)


@tw_route("/statuses/friends_timeline")
@tw_route("/statuses/home_timeline")
def tw_home(fmt):
    return _timeline(fmt, lambda s: B.feed_items(
        _page(s, "home", "app.bsky.feed.getTimeline", "feed"), hp()))


@tw_route("/statuses/user_timeline")
def tw_user_tl(fmt):
    def f(s):
        actor = (request.values.get("screen_name") or request.values.get("id")
                 or B.lookup_user(_num("user_id", 0, 0, 2**62)) or s.did)
        return B.feed_items(_page(s, "u:" + actor, "app.bsky.feed.getAuthorFeed",
                                  "feed", actor=actor), hp())
    return _timeline(fmt, f)


@tw_route("/statuses/user_timeline/<sn>")
def tw_user_tl2(sn, fmt):
    return _timeline(fmt, lambda s: B.feed_items(
        _page(s, "u:" + sn, "app.bsky.feed.getAuthorFeed", "feed", actor=sn), hp()))


def _posts(s, uris):
    out_ = []
    for i in range(0, len(uris), 25):
        out_ += s.get("app.bsky.feed.getPosts", uris=uris[i:i + 25]).get("posts", [])
    return out_


@tw_route("/statuses/mentions")
@tw_route("/statuses/replies")
def tw_mentions(fmt):
    def f(s):
        notes = _page(s, "mentions", "app.bsky.notification.listNotifications",
                      "notifications")
        uris = [n["uri"] for n in notes if n.get("reason") in ("mention", "reply", "quote")]
        return [B.status_obj(p, hp()) for p in _posts(s, uris)] if uris else []
    return _timeline(fmt, f)


@tw_route("/statuses/public_timeline")
def tw_public(fmt):
    return _timeline(fmt, lambda s: B.feed_items(
        _page(s, "pub", "app.bsky.feed.getFeed", "feed",
              feed="at://did:plc:z72i7hdynmk6r22z27h6tvur/app.bsky.feed.generator/whats-hot"),
        hp()))


@tw_route("/favorites")
@tw_route("/favorites/<sn>")
def tw_favorites(fmt, sn=None):
    def f(s):
        actor = sn or request.values.get("id") or s.did
        return B.feed_items(_page(s, "fav:" + actor, "app.bsky.feed.getActorLikes",
                                  "feed", actor=actor), hp())
    return _timeline(fmt, f)


@tw_route("/statuses/show/<int:sid>")
@tw_route("/statuses/show")
def tw_show(fmt, sid=None):
    s, e = need_session(fmt)
    if e:
        return e
    sid = sid or _num("id", 0, 0, 2**62)
    uri, _ = B.lookup_status(sid)
    if not uri:
        return err(404, "No status found with that ID.", fmt)
    posts = _posts(s, [uri])
    if not posts:
        return err(404, "No status found with that ID.", fmt)
    return out(B.status_obj(posts[0], hp()), fmt, "status")


# --------------------------------------------------------------------------
# writing
# --------------------------------------------------------------------------
def _rkey(uri):
    return uri.rsplit("/", 1)[-1]


@tw_route("/statuses/update", methods=("POST",))
def tw_update(fmt):
    s, e = need_session(fmt)
    if e:
        return e
    text = (request.form.get("status") or request.values.get("status") or "").strip()
    if not text:
        return err(403, "Status is empty.", fmt)
    rec = {"$type": "app.bsky.feed.post", "text": text[:300], "createdAt": B.now_iso()}
    rid = request.values.get("in_reply_to_status_id", "")
    if rid.isdigit():
        puri, pcid = B.lookup_status(int(rid))
        if puri:
            try:
                parent = _posts(s, [puri])[0]
                root = (parent.get("record") or {}).get("reply", {}).get("root") \
                    or {"uri": parent["uri"], "cid": parent["cid"]}
                rec["reply"] = {"root": root,
                                "parent": {"uri": parent["uri"], "cid": parent["cid"]}}
            except Exception as x:
                print(f"[twitter] reply parent lookup failed: {x}")
    try:
        r = s.post("com.atproto.repo.createRecord",
                   {"repo": s.did, "collection": "app.bsky.feed.post", "record": rec})
        post = _posts(s, [r["uri"]])[0]
    except Exception as x:
        print(f"[twitter] post failed: {x}")
        return err(502, "Could not post to Bluesky", fmt)
    print(f"[twitter] {s.handle} posted")
    return out(B.status_obj(post, hp()), fmt, "status")


def _act(fmt, sid, fn):
    s, e = need_session(fmt)
    if e:
        return e
    uri, _ = B.lookup_status(sid)
    if not uri:
        return err(404, "No status found with that ID.", fmt)
    try:
        post = _posts(s, [uri])[0]
        fn(s, post)
        post = _posts(s, [uri])[0]
        return out(B.status_obj(post, hp()), fmt, "status")
    except Exception as x:
        print(f"[twitter] action on {sid} failed: {x}")
        return err(502, "Bluesky refused the action", fmt)


def _create(s, coll, post):
    s.post("com.atproto.repo.createRecord", {
        "repo": s.did, "collection": coll,
        "record": {"$type": coll, "createdAt": B.now_iso(),
                   "subject": {"uri": post["uri"], "cid": post["cid"]}}})


def _delete(s, coll, uri):
    if uri:
        s.post("com.atproto.repo.deleteRecord",
               {"repo": s.did, "collection": coll, "rkey": _rkey(uri)})


@tw_route("/favorites/create/<int:sid>", methods=("POST", "GET"))
def tw_fav(sid, fmt):
    return _act(fmt, sid, lambda s, p: _create(s, "app.bsky.feed.like", p))


@tw_route("/favorites/destroy/<int:sid>", methods=("POST", "GET", "DELETE"))
def tw_unfav(sid, fmt):
    return _act(fmt, sid, lambda s, p: _delete(
        s, "app.bsky.feed.like", (p.get("viewer") or {}).get("like")))


@tw_route("/statuses/retweet/<int:sid>", methods=("POST",))
def tw_retweet(sid, fmt):
    return _act(fmt, sid, lambda s, p: _create(s, "app.bsky.feed.repost", p))


@tw_route("/statuses/destroy/<int:sid>", methods=("POST", "DELETE"))
def tw_destroy(sid, fmt):
    s, e = need_session(fmt)
    if e:
        return e
    uri, _ = B.lookup_status(sid)
    if not uri or s.did not in uri:
        return err(403, "You may not delete another user's status.", fmt)
    post = _posts(s, [uri])
    try:
        _delete(s, "app.bsky.feed.post", uri)
    except Exception as x:
        return err(502, str(x), fmt)
    return out(B.status_obj(post[0], hp()) if post else {"id": sid}, fmt, "status")


# --------------------------------------------------------------------------
# users
# --------------------------------------------------------------------------
def _actor(s, sn=None):
    return (sn or request.values.get("screen_name") or request.values.get("id")
            or B.lookup_user(_num("user_id", 0, 0, 2**62)) or s.did)


@tw_route("/account/verify_credentials")
def tw_verify(fmt):
    s, e = need_session(fmt)
    if e:
        return e
    p = s.get("app.bsky.actor.getProfile", actor=s.did)
    return out(B.user_obj(p, hp(), following=False), fmt, "user")


@tw_route("/users/show")
@tw_route("/users/show/<sn>")
def tw_user_show(fmt, sn=None):
    s, e = need_session(fmt)
    if e:
        return e
    try:
        p = s.get("app.bsky.actor.getProfile", actor=_actor(s, sn))
    except Exception:
        return err(404, "Not found", fmt)
    return out(B.user_obj(p, hp()), fmt, "user")


def _people(fmt, nsid, key, sn=None, ids_only=False):
    s, e = need_session(fmt)
    if e:
        return e
    try:
        users = _page(s, f"{key}:{_actor(s, sn)}", nsid, key, actor=_actor(s, sn))
    except Exception as x:
        return err(502, str(x), fmt)
    if ids_only:
        return out([B.user_id(u["did"]) for u in users], fmt, "ids")
    return out([B.user_obj(u, hp()) for u in users], fmt, "users")


@tw_route("/statuses/friends")
@tw_route("/statuses/friends/<sn>")
def tw_friends(fmt, sn=None):
    return _people(fmt, "app.bsky.graph.getFollows", "follows", sn)


@tw_route("/statuses/followers")
@tw_route("/statuses/followers/<sn>")
def tw_followers(fmt, sn=None):
    return _people(fmt, "app.bsky.graph.getFollowers", "followers", sn)


@tw_route("/friends/ids")
def tw_friend_ids(fmt):
    return _people(fmt, "app.bsky.graph.getFollows", "follows", ids_only=True)


@tw_route("/followers/ids")
def tw_follower_ids(fmt):
    return _people(fmt, "app.bsky.graph.getFollowers", "followers", ids_only=True)


@tw_route("/friendships/create/<sn>", methods=("POST",))
@tw_route("/friendships/create", methods=("POST",))
def tw_follow(fmt, sn=None):
    s, e = need_session(fmt)
    if e:
        return e
    p = s.get("app.bsky.actor.getProfile", actor=_actor(s, sn))
    s.post("com.atproto.repo.createRecord", {
        "repo": s.did, "collection": "app.bsky.graph.follow",
        "record": {"$type": "app.bsky.graph.follow", "subject": p["did"],
                   "createdAt": B.now_iso()}})
    return out(B.user_obj(p, hp(), following=True), fmt, "user")


@tw_route("/friendships/destroy/<sn>", methods=("POST", "DELETE"))
@tw_route("/friendships/destroy", methods=("POST", "DELETE"))
def tw_unfollow(fmt, sn=None):
    s, e = need_session(fmt)
    if e:
        return e
    p = s.get("app.bsky.actor.getProfile", actor=_actor(s, sn))
    _delete(s, "app.bsky.graph.follow", (p.get("viewer") or {}).get("following"))
    return out(B.user_obj(p, hp(), following=False), fmt, "user")


# --------------------------------------------------------------------------
# direct messages (Bluesky chat isn't reachable with app passwords by default)
# --------------------------------------------------------------------------
@tw_route("/direct_messages")
@tw_route("/direct_messages/sent")
def tw_dms(fmt):
    s, e = need_session(fmt)
    if e:
        return e
    return out([], fmt, "direct-messages")


@tw_route("/direct_messages/new", methods=("POST",))
def tw_dm_new(fmt):
    return err(403, "Direct messages are not supported on this server.", fmt)


# --------------------------------------------------------------------------
# misc
# --------------------------------------------------------------------------
@tw_route("/account/rate_limit_status")
def tw_rate(fmt):
    reset = int(time.time()) + 3600
    return out({"remaining_hits": 150, "hourly_limit": 150,
                "reset_time_in_seconds": reset,
                "reset_time": time.strftime("%a %b %d %H:%M:%S +0000 %Y",
                                            time.gmtime(reset))}, fmt, "hash")


@tw_route("/help/test")
def tw_test(fmt):
    return out("ok", fmt, "ok")


@tw_route("/account/end_session", methods=("POST", "GET"))
def tw_end(fmt):
    return out({"error": "Logged out."}, fmt, "hash")


@tw_route("/search")
def tw_search(fmt):
    q = request.values.get("q", "").strip()
    s = session()
    res = []
    if q:
        try:
            params = {"q": q, "limit": _num("rpp", 15, 1, 100)}
            if s:
                posts = s.get("app.bsky.feed.searchPosts", **params).get("posts", [])
            else:
                r = requests.get("https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts",
                                 params=params, timeout=20)
                posts = r.json().get("posts", []) if r.ok else []
            for p in posts:
                st = B.status_obj(p, hp())
                res.append({"text": st["text"], "id": st["id"],
                            "from_user": st["user"]["screen_name"],
                            "from_user_id": st["user"]["id"],
                            "to_user_id": None, "iso_language_code": "en",
                            "source": "Bluesky",
                            "profile_image_url": st["user"]["profile_image_url"],
                            "created_at": st["created_at"].replace(" +0000", "")})
        except Exception as x:
            print(f"[twitter] search failed: {x}")
    return out({"results": res, "query": q, "max_id": res[0]["id"] if res else 0,
                "page": 1, "results_per_page": len(res)}, fmt, "hash")


# --------------------------------------------------------------------------
# pictures (re-served over plain http, only from Bluesky's CDN)
# --------------------------------------------------------------------------
def _fetch_img(url):
    import hashlib
    path = os.path.join(B.IMG_DIR, hashlib.sha1(url.encode()).hexdigest() + ".jpg")
    if not os.path.isfile(path):
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        with open(path + ".part", "wb") as f:
            f.write(r.content)
        os.replace(path + ".part", path)
    return path


@app.route("/tw/img")
def tw_img():
    u = request.args.get("u", "")
    if not u.startswith("https://cdn.bsky.app/"):
        abort(404)
    try:
        return send_file(_fetch_img(u), mimetype="image/jpeg", max_age=86400)
    except Exception:
        abort(404)


@app.route("/tw/default_avatar.png")
def tw_default_avatar():
    # 1x1 grey PNG
    png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGO4BwAA"
                           "0gDQkJq8bQAAAABJRU5ErkJggg==")
    return Response(png, mimetype="image/png")


@app.route("/tw/pic/<int:sid>")
def tw_pic(sid):
    """Open a post's first picture in the phone's browser."""
    uri, _ = B.lookup_status(sid)
    if not uri:
        abort(404)
    r = requests.get("https://public.api.bsky.app/xrpc/app.bsky.feed.getPosts",
                     params={"uris": uri}, timeout=20)
    posts = r.json().get("posts", []) if r.ok else []
    if not posts:
        abort(404)
    emb = posts[0].get("embed") or {}
    imgs = emb.get("images") or (emb.get("media") or {}).get("images") or []
    if not imgs:
        abort(404)
    url = B.as_jpeg(imgs[0].get("fullsize") or imgs[0].get("thumb"))
    try:
        return send_file(_fetch_img(url), mimetype="image/jpeg", max_age=86400)
    except Exception:
        abort(404)
