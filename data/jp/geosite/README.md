# GeoSite Data Directory

This directory contains GeoSite domain rule configuration and intermediate data files.

## Contents

### Committed Files

- **allowlist.txt**: Approved V2Fly domain-list-community categories for the `jp` category
  - Each line contains one approved category name
  - New categories require review and approval via Pull Request

### Generated Files (Not Committed)

During pipeline execution, this directory may contain:

- **Domain rule files**: Downloaded from V2Fly and Team CloudChaser sources
- **Normalized domain lists**: Processed and deduplicated domain rules
- **Category data**: Intermediate files for `jp` and `geo-jp` categories

## Categories

### `jp` - Japanese Service Domains

Japanese services and infrastructure domains, sourced from:
- V2Fly domain-list-community (allowlisted categories)
- Manual curated additions (via PR review)

**NOT** an automatic inclusion of all `.jp` TLDs.

### `geo-jp` - Geo-Restricted Japanese Services

Services with Japan geographic restrictions, sourced from:
- Team CloudChaser `source/geo-jp`

## Domain Rule Format

Domain rules preserve their original semantics:
- `domain:example.jp` - Matches domain and all subdomains
- `full:example.jp` - Exact match only
- `keyword:example` - Keyword match anywhere in domain
- `regexp:^.*\.example\.jp$` - Regular expression match

See `docs/DOMAIN_RULES.md` for detailed format documentation.

## Sources

- **V2Fly domain-list-community**: https://github.com/v2fly/domain-list-community
- **Team CloudChaser domain-db**: https://github.com/team-cloudchaser/domain-db

See `docs/SOURCES.md` for complete source documentation.
