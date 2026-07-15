"""
Core LAN discovery logic: ping-sweeps the local /24 subnet to populate the
Windows ARP cache, then reads that cache for IP/MAC pairs and tries reverse
DNS for a friendly hostname.
"""

import re
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor

PING_TIMEOUT_MS = 800
MAX_WORKERS = 32
ARP_LINE = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F-]{17})\s+(\w+)")


def get_local_ip_and_prefix() -> tuple[str, str]:
    # Doesn't actually send a packet - just asks the OS which local
    # interface it would use to reach an external address.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    prefix = ".".join(local_ip.split(".")[:3])
    return local_ip, prefix


def _ping(ip: str) -> bool:
    result = subprocess.run(
        ["ping", "-n", "1", "-w", str(PING_TIMEOUT_MS), ip],
        capture_output=True, text=True,
    )
    return result.returncode == 0


def _ping_sweep(prefix: str):
    ips = [f"{prefix}.{i}" for i in range(1, 255)]
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        list(pool.map(_ping, ips))


def _read_arp_table() -> dict[str, str]:
    out = subprocess.run(["arp", "-a"], capture_output=True, text=True).stdout
    devices = {}
    for match in ARP_LINE.finditer(out):
        ip, mac, kind = match.groups()
        if kind == "dynamic":
            devices[ip] = mac.upper()
    return devices


def _resolve_hostname(ip: str) -> str:
    try:
        socket.setdefaulttimeout(0.4)
        return socket.gethostbyaddr(ip)[0]
    except (socket.herror, socket.gaierror, socket.timeout, OSError):
        return ""


def scan() -> list[dict]:
    local_ip, prefix = get_local_ip_and_prefix()
    _ping_sweep(prefix)
    # arp -a returns entries from every network adapter (VPNs, VMware, etc.),
    # so only keep entries on the subnet we actually scanned.
    arp_table = {ip: mac for ip, mac in _read_arp_table().items() if ip.startswith(prefix + ".")}
    gateway_ip = f"{prefix}.1"

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        hostnames = dict(zip(arp_table.keys(), pool.map(_resolve_hostname, arp_table.keys())))

    devices = [{
        "ip": local_ip,
        "mac": "(this machine)",
        "hostname": socket.gethostname(),
        "label": "This PC",
    }]
    for ip, mac in arp_table.items():
        label = "Router" if ip == gateway_ip else ""
        devices.append({
            "ip": ip,
            "mac": mac,
            "hostname": hostnames.get(ip, "") or "unknown",
            "label": label,
        })

    devices.sort(key=lambda d: tuple(int(p) for p in d["ip"].split(".")))
    return devices
