"""
Logs the Host + method + path + User-Agent of every request, so you can see
exactly what your phone asks for in the dashboard Logs page (very handy for
debugging which widget is hitting the server).
"""
from config import app


@app.before_request
def _log_request():
    from flask import request
    host = request.headers.get("Host", "-")
    ua = request.headers.get("User-Agent", "-")
    print(f"[req] {host}  {request.method} {request.path}  UA={ua[:50]}")


@app.errorhandler(404)
def _log_unknown(e):
    """Anything the phone asks for that we don't serve yet goes to
    cache/unknown.log in full - send that file to add the next feature."""
    import os
    import time
    from flask import request
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "cache"), exist_ok=True)
    body = request.get_data()[:2000]
    line = (f"{time.strftime('%Y-%m-%d %H:%M:%S')} {request.method} "
            f"http://{request.headers.get('Host', '-')}{request.full_path}\n"
            + "".join(f"  {k}: {v}\n" for k, v in request.headers.items()
                      if k.lower() != "authorization")
            + (f"  BODY: {body!r}\n" if body else "") + "\n")
    try:
        with open(os.path.join(here, "cache", "unknown.log"), "a",
                  encoding="utf-8") as f:
            f.write(line)
    except OSError:
        pass
    print(f"[404] {request.headers.get('Host', '-')} {request.method} "
          f"{request.full_path} -> saved to cache/unknown.log")
    return "Not found", 404
