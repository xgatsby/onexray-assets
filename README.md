# OneXray Japan GeoData Pipeline

**Automated pipeline for generating Japan GeoIP data for Xray/V2Ray clients**

## Status: Phase 1 Complete ✅

**Working Features:**
- ✅ DB-IP database processing
- ✅ Japan IP filtering
- ✅ CIDR normalization
- ✅ 9,604 validated CIDR blocks
- ✅ 99 unit tests passing

**Output:** `build/jp/normalized/dbip-jp.txt` - Ready to use!

## Quick Start

### 1. Setup
```bash
<<<<<<< HEAD
cd onexray-assets
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
=======
cd d:\GeoIP&GeoSites_db\onexray-assets
python -m venv .venv
.venv\Scripts\activate
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)
pip install -r requirements.txt
```

### 2. Run Pipeline
```bash
cd scripts/jp
python normalize_geoip.py \
<<<<<<< HEAD
  --input "/path/to/geolocationDBIPv4.csv" \
  --output "../../build/jp/normalized/dbip-jp.txt"
=======
  --input "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv" \
  --output "..\..\build\jp\normalized\dbip-jp.txt"
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)
```

### 3. Output
```
✅ 9,604 Japan CIDR blocks generated
📄 File: build/jp/normalized/dbip-jp.txt
⚡ Processing: ~60 seconds
✅ Validation: PASSED
```

## What You Get

**Clean CIDR List:**
```
# JP IP Ranges in CIDR Notation
# Total CIDRs: 9604
# Generated: 2024-12-14T13:19:29.839329+00:00
#
1.0.16.0/20
1.0.64.0/18
1.1.64.0/18
1.5.0.0/16
...
```

**Statistics:**
- Input: 4,844,623 database entries
- Filtered: 8,910 Japan entries (0.18%)
- Output: 9,604 CIDR blocks
- Duplicates removed: 22

## Using the Output

### Option 1: Direct Use in Xray
```json
{
  "routing": {
    "rules": [
      {
        "type": "field",
        "ip": ["ext:dbip-jp.txt"],
        "outboundTag": "direct"
      }
    ]
  }
}
```

### Option 2: Compile to .dat Format
```bash
# Using v2ray-geodata tools
geoip convert \
  --inputdir build/jp/normalized \
  --outputdir build/jp/compiled \
  --outputname geoip-jp.dat
```

### Option 3: Use in V2RayNG
1. Copy `dbip-jp.txt` to device
2. Place in `/sdcard/Android/data/com.v2ray.ang/files/geoip/`
3. Reference as `ext:dbip-jp.txt` in routing rules

## Testing

```bash
# Run all tests (99 tests)
pytest tests/jp/ -v

# Expected output:
# 99 passed in X.XXs ✅
```

## Project Structure

```
onexray-assets/
├── scripts/jp/
│   ├── normalize_geoip.py     # Main pipeline
│   ├── fetch_geoip.py         # Fetcher, parser, filter
│   └── cidr_converter.py      # Range-to-CIDR converter
├── tests/jp/                  # 99 unit tests
├── build/jp/normalized/       # Output CIDRs
├── config/jp/                 # Configuration files
├── USAGE.md                   # Detailed usage guide
└── PROJECT_STATUS.md          # Project status report
```

## Documentation

- **[USAGE.md](USAGE.md)** - Detailed usage instructions
- **[PROJECT_STATUS.md](PROJECT_STATUS.md)** - Complete project status
<<<<<<< HEAD
=======
- **[.kiro/specs/onexray-japan-geodata-pipeline/design.md](.kiro/specs/onexray-japan-geodata-pipeline/design.md)** - Technical design
- **[.kiro/specs/onexray-japan-geodata-pipeline/tasks.md](.kiro/specs/onexray-japan-geodata-pipeline/tasks.md)** - Task breakdown
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)

## Monthly Updates

```bash
# 1. Download latest DB-IP database
# https://db-ip.com/db/download/ip-to-country-lite

# 2. Replace database file
<<<<<<< HEAD
cp new-database.csv /path/to/geolocationDBIPv4.csv
=======
copy new-database.csv "d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv"
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)

# 3. Re-run pipeline
python scripts/jp/normalize_geoip.py

# Done! New CIDRs generated.
```

## Roadmap

### ✅ Phase 1: GeoIP Normalization (COMPLETE)
- Repository setup
- DB-IP fetcher
- Japan filter
- CIDR converter
- Pipeline integration
- Test suite (99 tests)

### ⏸️ Phase 2: Validation & Compilation (Deferred)
- Multi-source validation (IP66, GeoLite2)
- Cross-validation reports
- Automated .dat compilation
- Xray Core integration testing
- Quality gates

### ⏸️ Phase 3: GeoSite Pipeline (Deferred)
- V2Fly domain list integration
- CloudChaser geo-jp integration
- Domain parser
- GeoSite compilation

### ⏸️ Phase 4: CI/CD Automation (Deferred)
- GitHub Actions workflows
- Automated monthly updates
- PR automation
- Release automation

**Note:** Phases 2-4 are deferred because Phase 1 output is production-ready. Manual compilation takes 5 minutes using existing tools.

## Requirements

**Python:** 3.8+

**Dependencies:**
- pandas
- ipaddress
- pyyaml
- pytest

**Optional (for compilation):**
- v2ray-geodata tools
- Xray Core (for testing)

## Database

**Primary Source:** DB-IP Lite Country IPv4
- URL: https://db-ip.com/db/download/ip-to-country-lite
- License: CC BY 4.0
- Update: Monthly
<<<<<<< HEAD

## License

MIT License - See LICENSE file
=======
- Current: `d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv`

## License

[Specify your license here]
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)

## Contributing

Currently in development. Phase 1 complete. See `PROJECT_STATUS.md` for details.

## Support

<<<<<<< HEAD
**Issues:** Open an issue on GitHub
=======
**Issues:** See `.kiro/specs/onexray-japan-geodata-pipeline/` for specs  
**Database:** `d:\GeoIP&GeoSites_db\Database\`  
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)
**Output:** `build/jp/normalized/dbip-jp.txt`

---

<<<<<<< HEAD
**TL;DR:** Run `python scripts/jp/normalize_geoip.py` to get 9,604 validated Japan CIDRs. Ready to use. ✅
=======
**TL;DR:** Run `python scripts/jp/normalize_geoip.py` to get 9,604 validated Japan CIDRs. Ready to use. ✅
>>>>>>> 779063c (feat: Complete Phase 1 - GeoIP Normalization Pipeline)
