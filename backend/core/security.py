# backend/core/security.py
import ipaddress
import socket
from urllib.parse import urlparse
from backend.core.config import settings
from backend.core.logging import logger

BLOCKED_IP_NETWORKS = [
    ipaddress.ip_network("169.254.0.0/16"),  # Link-local / Cloud Metadata (AWS/GCP/Azure)
    ipaddress.ip_network("10.0.0.0/8"),       # RFC 1918 Class A
    ipaddress.ip_network("172.16.0.0/12"),    # RFC 1918 Class B
    ipaddress.ip_network("192.168.0.0/16"),   # RFC 1918 Class C
    ipaddress.ip_network("fe80::/10"),        # IPv6 Link-Local
]


def is_ip_allowed(ip_str: str, hostname: str = "") -> bool:
    """Verifies that an IP does not resolve to dangerous or internal subnets."""
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return False

    # Explicitly allow loopback/localhost when testing locally
    allowed_domains = [d.lower() for d in settings.ALLOWED_TARGET_DOMAINS]
    if (ip.is_loopback or ip_str in ["127.0.0.1", "::1"]) and (
        hostname.lower() in allowed_domains or settings.ENVIRONMENT.lower() == "development"
    ):
        return True

    # Reject cloud metadata and non-whitelisted link-locals unconditionally
    for blocked_net in BLOCKED_IP_NETWORKS:
        if ip in blocked_net:
            return False

    # Block general loopback if not explicitly whitelisted above
    if ip.is_loopback:
        return False

    return True


def validate_target_url(target_url: str):
    """
    Strictly validates scheme, hostname, and DNS resolution against SSRF rules.
    """
    parsed = urlparse(target_url)

    if parsed.scheme not in ["http", "https"]:
        raise ValueError(f"Prohibited URL scheme '{parsed.scheme}'. Only http/https are allowed.")

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise ValueError(f"Invalid target URL '{target_url}': missing hostname.")

    # 1. Allowed domain whitelist check
    allowed = [d.lower() for d in settings.ALLOWED_TARGET_DOMAINS]
    if hostname not in allowed:
        raise PermissionError(
            f"Security Boundary Violation: Host '{hostname}' is not in ALLOWED_TARGET_DOMAINS ({allowed})."
        )

    # 2. DNS resolution and SSRF IP check
    try:
        resolved_ips = socket.getaddrinfo(hostname, None)
    except socket.gaierror as e:
        raise ValueError(f"Could not resolve host '{hostname}': {e}")

    for addr in resolved_ips:
        ip_candidate = addr[4][0]
        if not is_ip_allowed(ip_candidate, hostname=hostname):
            raise PermissionError(
                f"SSRF Violation: Target host '{hostname}' resolved to prohibited address '{ip_candidate}'."
            )