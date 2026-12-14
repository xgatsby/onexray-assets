# OneXray Japan GeoData Pipeline - Usage Guide

## Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment activated

### Installation
```bash
cd d:\GeoIP&GeoSites_db\onexray-assets
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Pipeline

### Generate Japan CIDRs from DB-IP Database

```bash
cd scripts/jp

# Basic usage (uses default paths)
python normalize_geoip.py \
  --input "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv" \
  --output "..\..\build\jp\normalized\dbip-jp.txt"

# With verbose logging
python normalize_geoip.py \
  --input "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv" \
  --output "..\..\build\jp\normalized\dbip-jp.txt" \
  --verbose

# Specify snapshot date
python normalize_geoip.py \
  --input "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv" \
  --output "..\..\build\jp\normalized\dbip-jp.txt" \
  --snapshot-date 2024-01
```

### Output

The script generates `build/jp/normalized/dbip-jp.txt` with:
- 9,604 Japan CIDR blocks
- Sorted by network address
- Header with metadata

**Sample output:**
```
# JP IP Ranges in CIDR Notation
# Total CIDRs: 9604
# Generated: 2024-12-14T13:19:29.839329+00:00
#
1.0.16.0/20
1.0.64.0/18
1.1.64.0/18
...
```

## Pipeline Statistics

**Real Data Processing:**
- Input: 4,844,623 entries
- JP Filtered: 8,910 (0.18%)
- CIDRs Generated: 9,604
- Duplicates Removed: 22
- Processing Time: ~60 seconds
- Validation: ✅ PASSED

## Using the Output

### Option 1: Manual Compilation to .dat Format

**Using v2ray-geodata tools:**

1. Download v2ray-geodata:
   ```bash
   # From https://github.com/v2fly/geoip
   wget https://github.com/v2fly/geoip/releases/latest/download/geoip.dat
   ```

2. Convert to .dat format:
   ```bash
   # Install v2ray-geodata tools
   go install github.com/v2fly/geoip@latest
   
   # Convert
   geoip convert \
     --inputdir build/jp/normalized \
     --outputdir build/jp/compiled \
     --outputname geoip-jp.dat
   ```

### Option 2: Use CIDRs Directly in Xray Config

**Xray routing config:**
```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "ip": [
          "ext:dbip-jp.txt"
        ],
        "outboundTag": "direct"
      }
    ]
  }
}
```

**Copy the CIDR file:**
```bash
copy build\jp\normalized\dbip-jp.txt "C:\Program Files\Xray\geoip\"
```

### Option 3: Use in V2RayNG (Android)

1. Copy `dbip-jp.txt` to device
2. Place in: `/sdcard/Android/data/com.v2ray.ang/files/geoip/`
3. Configure routing rules to use `ext:dbip-jp.txt`

## Running Tests

### All Tests
```bash
cd d:\GeoIP&GeoSites_db\onexray-assets
python -m pytest tests/jp/ -v
```

**Expected output:**
```
99 tests passing:
- 16 tests: DB-IP fetcher
- 10 tests: JP filter
- 37 tests: CIDR converter
- 36 tests: Normalization pipeline
```

### Specific Test Suites
```bash
# Fetcher tests
pytest tests/jp/test_fetch_geoip.py -v

# Filter tests
pytest tests/jp/test_jp_filter_integration.py -v

# Converter tests
pytest tests/jp/test_cidr_converter.py -v

# Pipeline tests
pytest tests/jp/test_normalization_pipeline.py -v
```

## Project Structure

```
onexray-assets/
├── scripts/jp/
│   ├── fetch_geoip.py          # DB-IP fetcher, CSV parser, JP filter
│   ├── cidr_converter.py       # Range-to-CIDR converter
│   ├── normalize_geoip.py      # Main pipeline script
│   └── validators.py           # Validator integrations (WIP)
├── tests/jp/
│   ├── test_fetch_geoip.py
│   ├── test_jp_filter_integration.py
│   ├── test_cidr_converter.py
│   └── test_normalization_pipeline.py
├── build/jp/
│   └── normalized/
│       └── dbip-jp.txt         # Generated output
├── config/jp/
│   ├── sources.yml             # Data source configs
│   ├── policy.yml              # Quality gate thresholds
│   └── categories.yml          # GeoSite categories
└── requirements.txt
```

## Troubleshooting

### "File not found" error
Ensure the DB-IP database path is correct:
```bash
dir "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv"
```

### Import errors
Activate virtual environment:
```bash
cd d:\GeoIP&GeoSites_db\onexray-assets
.venv\Scripts\activate
```

### Tests failing
Ensure all dependencies installed:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Updating the Database

### Monthly Updates

1. Download latest DB-IP Lite database:
   - https://db-ip.com/db/download/ip-to-country-lite
   
2. Replace old database:
   ```bash
   copy dbip-country-lite-2024-12.csv.gz "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv"
   ```

3. Re-run pipeline:
   ```bash
   python scripts/jp/normalize_geoip.py
   ```

4. Compare results:
   ```bash
   # Check CIDR count difference
   (Get-Content build\jp\normalized\dbip-jp.txt | Where-Object { $_ -notmatch '^#' }).Count
   ```

## What's Next?

**Current Status:**
- ✅ Phase 1 Complete: GeoIP Normalization Pipeline
- ⏳ Phase 2 Deferred: Validation & Compilation (manual for now)
- ⏳ Phase 3 Deferred: GeoSite Pipeline
- ⏳ Phase 4 Deferred: CI/CD Automation

**To continue development:**
See `.kiro/specs/onexray-japan-geodata-pipeline/tasks.md` for remaining tasks.

## Support

**Documentation:**
- Design: `.kiro/specs/onexray-japan-geodata-pipeline/design.md`
- Tasks: `.kiro/specs/onexray-japan-geodata-pipeline/tasks.md`
- Progress: `.kiro/specs/onexray-japan-geodata-pipeline/PROGRESS_SUMMARY.md`

**Database Locations:**
- DB-IP: `d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv`
- IP66: `d:\GeoIP&GeoSites_db\Database\ip66.mmdb`
- GeoLite2: `d:\GeoIP&GeoSites_db\Database\GeoLite2-*.mmdb.gz`
