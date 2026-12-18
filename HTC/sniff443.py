"""
HTTPS sniffer on port 443: when a redirected name is reached over HTTPS, we
can't answer it (no valid certificate), but we can read the TLS ClientHello's
server name and log it. That tells you which phone features still need HTTPS
and which hostnames they use — the first step to reviving anything else.
"""
import socket
import threading

STATE = {"ok": False, "err": "", "seen": {}}


def _sni(data):
    """Server name from a TLS ClientHello, or None."""
    try:
        if data[0] != 0x16:
            return None
        p = 5 + 4 + 2 + 32                      # record hdr, hs hdr, version, random
        p += 1 + data[p]                        # session id
        p += 2 + int.from_bytes(data[p:p + 2], "big")   # cipher suites
        p += 1 + data[p]                        # compression
        end = p + 2 + int.from_bytes(data[p:p + 2], "big")
        p += 2
        while p + 4 <= end:
            etype = int.from_bytes(data[p:p + 2], "big")
            elen = int.from_bytes(data[p + 2:p + 4], "big")
            if etype == 0:
                q = p + 4 + 2
                nlen = int.from_bytes(data[q + 1:q + 3], "big")
                return data[q + 3:q + 3 + nlen].decode("ascii", "replace")
            p += 4 + elen
    except Exception:
        return None
    return None


def _handle(c, addr):
    try:
        c.settimeout(5)
        data = c.recv(4096)
        name = _sni(data) or "(no server name - old SSL client)"
        n = STATE["seen"].get(name, 0) + 1
        STATE["seen"][name] = n
        if n <= 3:
            print(f"[https] {addr[0]} tried HTTPS to {name} - not answered")
    except Exception:
        pass
    finally:
        c.close()


def _serve():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("0.0.0.0", 443))
        s.listen(8)
        STATE["ok"] = True
    except OSError as e:
        STATE["err"] = str(e)[:60]
        return
    while True:
        c, a = s.accept()
        threading.Thread(target=_handle, args=(c, a), daemon=True).start()


_started = [False]


def start():
    if not _started[0]:
        _started[0] = True
        threading.Thread(target=_serve, daemon=True).start()
