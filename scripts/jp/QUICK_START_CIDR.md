# Quick Start: CIDR Converter

**Task 1.4.3: Range-to-CIDR Converter**

## 🚀 Quick Demo

Run the demonstration script to see the converter in action:

```bash
cd onexray-assets
python scripts/jp/demo_cidr_converter.py
```

**Output:**
- Parses 4.8M DB-IP entries
- Filters 8,910 Japan (JP) ranges
- Converts to 9,604 CIDR blocks
- Saves to `build/jp/normalized/jp-cidrs.txt`

## 📦 Basic Usage

### Single Range Conversion

```python
from scripts.jp.cidr_converter import convert_range_to_cidr

# Convert one range to CIDR blocks
cidrs = convert_range_to_cidr("1.0.16.0", "1.0.31.255")
print(cidrs)  # ['1.0.16.0/20']
```

### Batch Conversion (Full Pipeline)

```python
from pathlib import Path
from scripts.jp.fetch_geoip import parse_dbip_csv, filter_jp_entries
from scripts.jp.cidr_converter import convert_ranges_to_cidrs, save_cidrs_to_file

# 1. Parse DB-IP CSV
csv_path = Path("data/jp/raw/geolocationDBIPv4.csv")
parse_result = parse_dbip_csv(csv_path)

# 2. Filter for Japan
filter_result = filter_jp_entries(parse_result, "JP")

# 3. Convert to CIDRs
cidr_result = convert_ranges_to_cidrs(filter_result.entries, country_code='JP')

# 4. Save to file
save_cidrs_to_file(
    cidr_result.cidrs,
    'build/jp/normalized/jp-cidrs.txt',
    country_code='JP'
)

# 5. Results
print(f"✓ {cidr_result.total_ranges_input:,} ranges → {cidr_result.total_cidrs_output:,} CIDRs")
```

## ✅ Run Tests

```bash
cd onexray-assets
pytest tests/jp/test_cidr_converter.py -v
```

**Expected:** 37 tests pass

## 📊 Check Output

```bash
# View generated CIDR file
cat build/jp/normalized/jp-cidrs.txt | head -20

# Count CIDRs
wc -l build/jp/normalized/jp-cidrs.txt
```

## 📚 Full Documentation

See `CIDR_CONVERTER_README.md` for complete API reference, examples, and architecture details.

## 🔧 Requirements

- Python 3.14+
- pandas
- ipaddress (built-in)

## 📝 Output Format

```
# JP IP Ranges in CIDR Notation
# Total CIDRs: 9604
# Generated: 2024-01-15T10:30:00+00:00
#
1.0.16.0/20
1.0.64.0/18
...
```

## ✨ Features

✅ Minimal CIDR generation  
✅ Coverage validation (no expansion, no gaps)  
✅ Duplicate removal  
✅ Sorted output  
✅ Error handling  
✅ Statistics tracking  

## 🎯 Next Steps

After running the converter, the output file `jp-cidrs.txt` is ready for:
- **Task 1.5:** GeoIP Compiler (convert to .dat format)
- **Task 1.6:** Validation Layer (cross-validate with IP66, GeoLite2)

---

**Status:** ✅ Complete  
**Tests:** ✅ 37/37 passing  
**Real Data:** ✅ 8,910 ranges → 9,604 CIDRs
