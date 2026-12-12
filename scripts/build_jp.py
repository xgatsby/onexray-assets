#!/usr/bin/env python3
"""Build transparent Japan-only text intermediates from GeoLite2 Country CSV."""
from __future__ import annotations

import csv
import hashlib
import ipaddress
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/geoip/source"
OUTPUT = ROOT / "releases/source"
FILES = ("GeoLite2-Country-Blocks-IPv4.csv", "GeoLite2-Country-Blocks-IPv6.csv")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_jp_networks(path: Path) -> list[str]:
    networks: set[str] = set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or "network" not in reader.fieldnames:
            raise ValueError(f"{path.name}: missing required 'network' column")
        if "country_iso_code" not in reader.fieldnames:
            raise ValueError(f"{path.name}: missing required 'country_iso_code' column")
        for row in reader:
            if row.get("country_iso_code", "").upper() != "JP":
                continue
            raw = (row.get("network") or "").strip()
            if not raw:
                continue
            network = ipaddress.ip_network(raw, strict=False)
            networks.add(str(network))
    return sorted(networks, key=lambda item: (ipaddress.ip_network(item).version,
                                               int(ipaddress.ip_network(item).network_address),
                                               ipaddress.ip_network(item).prefixlen))


def main() -> None:
    missing = [name for name in FILES if not (INPUT / name).is_file()]
    if missing:
        raise SystemExit("Missing GeoLite2 Country CSV input(s): " + ", ".join(missing))

    OUTPUT.mkdir(parents=True, exist_ok=True)
    all_networks: list[str] = []
    source_info = []
    for name in FILES:
        path = INPUT / name
        all_networks.extend(load_jp_networks(path))
        source_info.append({"file": name, "sha256": sha256(path)})

    # Deduplicate and sort deterministically; do not aggregate adjacent ranges,
    # preserving the provider's original network granularity.
    unique = sorted(set(all_networks), key=lambda item: (
        ipaddress.ip_network(item).version,
        int(ipaddress.ip_network(item).network_address),
        ipaddress.ip_network(item).prefixlen,
    ))
    (OUTPUT / "geoip-jp-cidrs.txt").write_text(
        "# Generated from GeoLite2 Country CSV; country_iso_code=JP\n"
        + "".join(f"{network}\n" for network in unique),
        encoding="utf-8",
    )

    domains_path = ROOT / "data/geosite/source/jp-domains.txt"
    domains = []
    if domains_path.exists():
        domains = [
            line.strip().lower().rstrip(".")
            for line in domains_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
    (OUTPUT / "geosite-jp-domains.txt").write_text(
        "# Curated JP domain source; not a compiled geosite.dat\n"
        + "".join(f"{domain}\n" for domain in sorted(set(domains))),
        encoding="utf-8",
    )

    manifest = {
        "target_country": "JP",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "geoip_provider": "MaxMind GeoLite2 Country CSV",
        "source_files": source_info,
        "geoip_network_count": len(unique),
        "geosite_domain_count": len(set(domains)),
        "outputs_are_intermediate_text": True,
        "compiled_xray_dat": False,
        "compiled_singbox_srs": False,
    }
    (OUTPUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
