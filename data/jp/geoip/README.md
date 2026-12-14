# GeoIP Data Directory

This directory contains intermediate GeoIP data files generated during the pipeline execution.

## Contents

During pipeline execution, this directory may contain:

- **Normalized CIDR lists**: Text files with normalized IPv4 CIDR blocks for Japan
- **Validation data**: Extracted IP ranges from validator sources (IP66, GeoLite2)
- **Comparison reports**: Validation reports comparing production data against validators

## Important Notes

- Files in this directory are **generated artifacts**, not source data
- Large source files (CSV, MMDB) are downloaded during CI workflow and not committed to git
- All files in this directory are excluded by `.gitignore` to keep the repository lightweight
- Production artifacts are compiled to `.dat` format and released via GitHub Releases

## Source Data

The primary source for GeoIP data is **DB-IP Lite Country IPv4**, downloaded from:
- https://download.db-ip.com/free/

Validator sources:
- **IP66**: https://ip66.dev/
- **GeoLite2-Country**: https://github.com/wp-statistics/GeoLite2-City/

See `docs/SOURCES.md` for detailed source documentation.
