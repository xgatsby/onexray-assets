# onexray-assets

Japan-focused GeoIP and GeoSite assets for Xray/V2RayNG, with a planned sing-box output path.

## Project status

The repository contains legacy binary assets for JP/MM/PH. The pipeline foundation is being introduced for **Japan (JP) only**. Existing binary assets are retained unchanged until their provenance, format compatibility, and reproducible build process have been audited.

## Pipeline principles

- Keep GeoIP, GeoSite, DNS observations, and routing policy as separate datasets.
- Treat IP registration country and geolocation as different facts.
- Do not infer city-level location from ASN/RIR registration.
- Do not pin CDN addresses based only on a single DNS answer or IP geolocation.
- Publish generated assets only after validation and format-specific tests.
- Do not claim Xray `.dat` or sing-box `.srs` compatibility until built and tested with the corresponding official toolchain.

## Repository layout

- `config/`: source and country configuration.
- `data/geoip/source/`: licensed provider CSV input (not committed by default).
- `data/geosite/source/`: curated Japan domain source list.
- `data/observations/`: optional DNS observation records; not used as GeoIP truth.
- `releases/`: generated, validated outputs.
- `scripts/`: deterministic parsing and validation tools.
- `tests/`: automated tests.

## GeoIP input

The initial importer accepts MaxMind GeoLite2 Country CSV block files:

- `GeoLite2-Country-Blocks-IPv4.csv`
- `GeoLite2-Country-Blocks-IPv6.csv`

Place them in `data/geoip/source/`. Obtain the source under its applicable license/terms. Do not commit licensed source archives or credentials.

Run:

```bash
python scripts/build_jp.py
python scripts/validate.py
```

Generated interim outputs:

- `releases/source/geoip-jp-cidrs.txt`
- `releases/source/geosite-jp-domains.txt`
- `releases/source/manifest.json`

These are transparent text intermediates, **not** Xray `.dat` or sing-box `.srs` binaries.

## GeoSite input

Add one normalized domain per line to `data/geosite/source/jp-domains.txt`. Blank lines and lines beginning with `#` are ignored. Entries must be curated and have a documented reason/source before production use.

## Development

```bash
python -m unittest discover -s tests -v
python scripts/validate.py
```

GitHub Actions runs validation for pull requests and pushes. Scheduled jobs currently perform repository validation only; source-data acquisition and binary compilation are deliberately not automated until provider licensing and compatible compiler versions are selected.

## Compatibility roadmap

1. Audit existing `.dat` files: identify schema, embedded attributes, provenance, and consumer compatibility.
2. Stabilize source normalization and validation.
3. Add reproducible Xray GeoIP/GeoSite compilation using a pinned compatible builder.
4. Add sing-box JSON rule-set generation and compile to SRS with a pinned sing-box version.
5. Publish versioned releases with checksums and source manifests.

## Data quality caveat

Country-level GeoIP is an estimate. VPN exits, cloud networks, CDNs, anycast, and mobile networks can be mapped inconsistently. City-level precision requires a suitable licensed city dataset and must retain provider uncertainty; it is not inferred from this country-only importer.
