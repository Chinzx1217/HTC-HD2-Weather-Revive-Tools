"""
Mail bridge: lets the phone's Outlook Mobile read/send Gmail again.

Windows Mobile 6.5 only speaks SSL 3.0 / TLS 1.0, which Gmail refused long
ago. The phone connects to this PC *without* SSL on the LAN; this PC opens a
modern TLS connection to Gmail and passes the bytes through unchanged.

    phone --plain IMAP--> PC:1143 ==TLS 1.2+==> imap.gmail.com:993
    phone --plain SMTP--> PC:1025 ==TLS 1.2+==> smtp.gmail.com:465

Only clients on a private LAN address are accepted (the password travels
unencrypted between the phone and the PC).
"""
import ipaddress
import socket
import ssl
import threading

import config

# label -> {"port", "remote", "ok", "err", "conns"}
STATE = {}


def _pump(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        for s in (src, dst):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def _handle(client, addr, host, rport, label):
    try:
        if not ipaddress.ip_address(addr[0]).is_private:
            print(f"[mail] {label}: refused non-LAN client {addr[0]}")
            client.close()
            return
        ctx = ssl.create_default_context()
        raw = socket.create_connection((host, rport), timeout=20)
        upstream = ctx.wrap_socket(raw, server_hostname=host)
        upstream.settimeout(None)
        client.settimeout(None)
    except Exception as e:
        print(f"[mail] {label}: cannot reach {host}:{rport}: {e}")
        STATE[label]["err"] = str(e)[:60]
        client.close()
        return
    STATE[label]["conns"] += 1
    print(f"[mail] {label}: {addr[0]} connected -> {host}:{rport}")
    t = threading.Thread(target=_pump, args=(upstream, client), daemon=True)
    t.start()
    _pump(client, upstream)
    t.join(timeout=5)
    client.close()
    upstream.close()


def _serve(lport, host, rport, label):
    st = STATE[label]
    try:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("0.0.0.0", lport))
        srv.listen(8)
        st["ok"] = True
    except OSError as e:
        st["err"] = str(e)[:60]
        print(f"[mail] {label}: cannot listen on {lport}: {e}")
        return
    while True:
        c, a = srv.accept()
        threading.Thread(target=_handle, args=(c, a, host, rport, label),
                         daemon=True).start()


def start():
    if not getattr(config, "MAIL_BRIDGE_ENABLED", False) or STATE:
        return
    for lport, host, rport, label in config.MAIL_BRIDGES:
        STATE[label] = {"port": lport, "remote": f"{host}:{rport}",
                        "ok": False, "err": "", "conns": 0}
        threading.Thread(target=_serve, args=(lport, host, rport, label),
                         daemon=True).start()
