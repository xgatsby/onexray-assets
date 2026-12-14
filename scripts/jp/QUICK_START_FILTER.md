# JP Filter - Quick Start Guide

## Basic Usage

```python
from pathlib import Path
from scripts.jp.fetch_geoip import parse_dbip_csv, filter_jp_entries

# 1. Parse CSV
csv_path = Path("data/jp/raw/geolocationDBIPv4.csv")
parse_result = parse_dbip_csv(
    csv_path,
    required_columns=['start_ip', 'end_ip', 'country_code']
)

# 2. Filter for JP
filter_result = filter_jp_entries(parse_result, country_code="JP")

# 3. Use the results
print(f"Found {filter_result.total_output:,} JP entries")
jp_data = filter_result.entries  # pandas DataFrame
```

## Run Demo

```bash
cd scripts/jp
python demo_jp_filter.py
```

## Run Tests

```bash
# Unit tests (16 tests)
python -m pytest tests/jp/test_fetch_geoip.py::TestFilterJpEntries -v

# Integration tests (10 tests)
python -m pytest tests/jp/test_jp_filter_integration.py -v

# All filter tests (26 tests)
python -m pytest tests/jp/test_fetch_geoip.py::TestFilterJpEntries tests/jp/test_jp_filter_integration.py -v
```

## Key Statistics (Real Data)

- **Input:** 4,844,623 entries
- **Output:** 8,910 JP entries (0.18%)
- **IPv6 Rejected:** 0
- **Processing Time:** ~0.5 seconds

## Documentation

- **Full API Docs:** `scripts/jp/JP_FILTER_README.md`
- **Task Summary:** `scripts/jp/TASK_1.4.2_COMPLETION_SUMMARY.md`
- **Source Code:** `scripts/jp/fetch_geoip.py` (lines 440-559)

## Status

✅ Task 1.4.2 Complete - Ready for Production
