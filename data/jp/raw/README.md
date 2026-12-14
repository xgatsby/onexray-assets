# Raw Data Directory

This directory contains downloaded raw data files from upstream sources.

## Contents

- **DB-IP Country CSV files** - Downloaded from DB-IP Lite Country IPv4
  - Format: `dbip-country-lite-YYYY-MM.csv.gz`
  - Source: https://db-ip.com/
  - License: CC BY 4.0

## Important Notes

- Files in this directory are **not committed to git** (see `.gitignore`)
- Files are downloaded automatically during pipeline execution
- Checksums are verified before processing
- Files are stored compressed (.gz) to save space

## Manual Download

If you need to manually download files for testing:

```bash
python scripts/jp/fetch_geoip.py
```

This will download the latest DB-IP Country CSV to this directory.
