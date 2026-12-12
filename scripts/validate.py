#!/usr/bin/env python3
"""Validate JP text intermediates and curated source inputs."""
from __future__ import annotations

import ipaddress
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")


def read_entries(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]


def main() -> None:
    source_domains = read_entries(ROOT / "data/geosite/source/jp-domains.txt")
    for domain in source_domains:
        normalized = domain.lower().rstrip(".")
        if not DOMAIN_RE.fullmatch(normalized):
            raise SystemExit(f"Invalid domain entry: {domain!r}")
        if "://" in domain or "/" in domain or "*" in domain:
            raise SystemExit(f"Domain must be a hostname, not URL/wildcard: {domain!r}")

    cidr_file = ROOT / "releases/source/geoip-jp-cidrs.txt"
    if cidr_file.exists():
        cidrs = read_entries(cidr_file)
        for value in cidrs:
            network = ipaddress.ip_network(value, strict=True)
            if not network:
                raise SystemExit(f"Invalid network: {value}")
        if len(cidrs) != len(set(cidrs)):
            raise SystemExit("Duplicate GeoIP networks detected")

    generated_domains = ROOT / "releases/source/geosite-jp-domains.txt"
    if generated_domains.exists():
        for domain in read_entries(generated_domains):
            if not DOMAIN_RE.fullmatch(domain.lower().rstrip(".")):
                raise SystemExit(f"Invalid generated domain: {domain!r}")

    print(f"Validation passed: {len(source_domains)} curated domains.")
    

if __name__ == "__main__":
    main()
