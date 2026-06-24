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
