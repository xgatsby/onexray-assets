# OneXray Japan GeoData Pipeline Scripts

This directory contains Python scripts for the OneXray Japan GeoData Pipeline.

## Modules

### `fetch_geoip.py`

Downloads DB-IP Country IPv4 CSV files from configured sources with integrity verification.

**Features:**
- Downloads DB-IP Country Lite IPv4 dataset from configured URL
- Verifies file integrity using SHA256 checksums
- Extracts snapshot date from filename
- Records comprehensive fetch metadata
- Implements exponential backoff retry logic (3 attempts)
- Handles network errors gracefully

**Usage:**

```python
from scripts.jp.fetch_geoip import fetch_dbip_geoip

# Fetch with default configuration
result = fetch_dbip_geoip()

print(f"Downloaded: {result.file_path}")
print(f"Size: {result.file_size} bytes")
print(f"Snapshot: {result.snapshot_date}")
print(f"Checksum: {result.checksum}")
```

**Standalone execution:**

```bash
python scripts/jp/fetch_geoip.py
```

**Configuration:**

The module reads configuration from `config/jp/sources.yml`:
- `geoip.primary.url` - URL to DB-IP CSV.gz file
- `geoip.primary.checksum_url` - URL to SHA256 checksum file

**Output:**

Files are saved to `data/jp/raw/` by default.

## Development

### Running Tests

```bash
# Run unit tests
pytest tests/jp/test_fetch_geoip.py -v

# Run with coverage
pytest tests/jp/test_fetch_geoip.py --cov=scripts.jp.fetch_geoip

# Run integration tests (requires network)
pytest tests/jp/test_fetch_geoip_integration.py -m integration
```

### Code Quality

All modules follow these standards:
- Type hints for all function parameters and return values
- Comprehensive docstrings for all public functions
- Unit test coverage > 80%
- PEP 8 compliant code style

## Upcoming Modules

- `normalize_geoip.py` - Convert DB-IP ranges to CIDR format
- `validate_geoip.py` - Cross-validate against IP66 and GeoLite2
- `compile_geoip.py` - Compile to Xray .dat format
- `fetch_geosite.py` - Fetch GeoSite domain sources
- `compile_geosite.py` - Compile GeoSite .dat files
- `generate_manifest.py` - Generate release manifest

## License

See project LICENSE file for details.
