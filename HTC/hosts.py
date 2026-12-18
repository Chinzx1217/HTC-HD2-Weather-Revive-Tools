"""
Phone hosts entries (HKLM\\Comm\\Tcpip\\Hosts) as an installable Windows
Mobile provisioning .cab, so redirected names (gdata.youtube.com,
twitter.com, ...) reach this PC without flashing a ROM.
"""
import base64
import os
import shutil
import subprocess
import tempfile

import config

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
os.makedirs(CACHE, exist_ok=True)


def enabled_groups():
    flags = {"youtube": getattr(config, "YOUTUBE_ENABLED", False),
             "peep": getattr(config, "TWITTER_ENABLED", False)}
    return {g: h for g, h in config.HOSTS_GROUPS.items() if flags.get(g, True)}


def hosts_for(group):
    groups = enabled_groups()
    if group == "all":
        return [h for g in groups.values() for h in g]
    return list(groups.get(group, []))


def hosts_setup_xml(ip, enable=True, hosts=None):
    ip_b64 = base64.b64encode(bytes(int(x) for x in ip.split("."))).decode()
    never = base64.b64encode(b"\x99" * 8).decode()
    parts = []
    for h in (hosts if hosts is not None else hosts_for("all")):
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


def hosts_cab(ip, enable=True, hosts=None):
    """Build an installable .cab (only _setup.xml inside) with makecab.
    Returns the bytes, or None when makecab isn't available (non-Windows)."""
    mk = shutil.which("makecab")
    if not mk:
        return None
    with tempfile.TemporaryDirectory(dir=CACHE, prefix="cab_") as wd:
        xml = os.path.join(wd, "_setup.xml")
        with open(xml, "w", encoding="utf-8") as f:
            f.write(hosts_setup_xml(ip, enable, hosts))
        out = os.path.join(wd, "out.cab")
        p = subprocess.run([mk, xml, out], cwd=wd, capture_output=True)
        if p.returncode != 0 or not os.path.isfile(out):
            return None
        with open(out, "rb") as f:
            return f.read()


def hosts_reg_bytes(ip):
    """'C0 A8 01 14' — what to type in TRE for a manual setup."""
    return " ".join(f"{int(x):02X}" for x in ip.split("."))
