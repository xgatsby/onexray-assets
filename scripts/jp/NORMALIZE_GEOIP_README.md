# GeoIP Normalization Script

**Task:** 1.4.6 - Create normalize_geoip.py script  
**Status:** ✅ Complete

## Overview

`normalize_geoip.py` is the production-ready integration script that orchestrates the complete GeoIP normalization pipeline. It combines all previously implemented components into a single, cohesive workflow.

## Pipeline Architecture

```
Input: DB-IP CSV Database
         ↓
    [1. Parse CSV]
         ↓
    [2. Filter JP Entries]
         ↓
    [3. Convert to CIDRs]
         ↓
    [4. Save Output]
         ↓
Output: Normalized CIDR List + Metadata
```

## Features

### Core Functionality
- **Complete Pipeline Integration**: Combines CSV parser, JP filter, CIDR converter, and deduplicator
- **Provenance Tracking**: Records source metadata, checksums, and timestamps
- **Statistics Collection**: Detailed metrics for every pipeline stage
- **Error Handling**: Comprehensive error handling with informative messages
- **Validation**: Built-in CIDR coverage validation (can be disabled)
- **Logging**: Structured logging with configurable verbosity

### Output Artifacts
- **CIDR File**: `build/jp/normalized/dbip-jp.txt` with header comments
- **NormalizedGeoIP Result**: Dataclass with comprehensive metadata
- **Statistics**: Processing metrics for monitoring and audit
- **Provenance**: Full traceability to source database

## Usage

### Basic Usage

```bash
# Using default local database
python scripts/jp/normalize_geoip.py
```

### Custom Input/Output

```bash
# Custom database path
python scripts/jp/normalize_geoip.py --input /path/to/database.csv

# Custom output file
python scripts/jp/normalize_geoip.py --output build/jp/normalized/custom-output.txt

# Custom output directory
python scripts/jp/normalize_geoip.py --output-dir build/jp/normalized
```

### Provenance Options

```bash
# Record source metadata
python scripts/jp/normalize_geoip.py \
    --checksum abc123def456... \
    --snapshot-date 2024-12
```

### Processing Options

```bash
# Different country code
python scripts/jp/normalize_geoip.py --country US

# Disable validation (not recommended)
python scripts/jp/normalize_geoip.py --no-validate

# Verbose logging
python scripts/jp/normalize_geoip.py --verbose
```

## Command-Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--input` | `-i` | Path to DB-IP CSV database | `d:/GeoIP&GeoSites_db/Database/geolocationDBIPv4.csv` |
| `--output` | `-o` | Path to output CIDR file | `build/jp/normalized/dbip-jp.txt` |
| `--output-dir` | | Output directory for CIDR file | `build/jp/normalized/` |
| `--country` | `-c` | Country code to filter | `JP` |
| `--no-validate` | | Disable CIDR validation | (validation enabled) |
| `--checksum` | | SHA256 checksum of source | (none) |
| `--snapshot-date` | | Snapshot date of source data | (none) |
| `--verbose` | `-v` | Enable verbose logging | (INFO level) |

## Output Format

### CIDR List File

```
# JP IP Ranges in CIDR Notation
# Total CIDRs: 9604
# Generated: 2024-12-14T13:01:53.389632+00:00
#
1.0.16.0/20
1.0.64.0/18
1.1.64.0/18
...
```

### NormalizedGeoIP Dataclass

```python
@dataclass
class NormalizedGeoIP:
    output_file: str                    # Path to output CIDR file
    total_input_entries: int            # Total entries in source database
    total_jp_entries: int               # Total JP entries after filtering
    total_cidrs: int                    # Total CIDR blocks generated
    duplicates_removed: int             # Number of duplicates removed
    ipv6_rejected: int                  # Number of IPv6 entries rejected
    country_code: str                   # Country code filtered
    source_database: str                # Path to source CSV
    source_checksum: Optional[str]      # SHA256 checksum of source
    snapshot_date: Optional[str]        # Snapshot date of source data
    normalized_at: str                  # ISO 8601 timestamp
    validation_passed: bool             # Whether validation passed
    statistics: Dict                    # Detailed statistics
    provenance: Dict                    # Source traceability
```

## Pipeline Statistics

The pipeline collects comprehensive statistics:

```python
statistics = {
    'pipeline': {
        'processing_time_seconds': 50.09,
        'validation_enabled': True,
        'validation_passed': True
    },
    'parse': {
        'total_entries': 4844623,
        'source_file': 'geolocationDBIPv4.csv'
    },
    'filter': {
        'total_input': 4844623,
        'total_output': 8910,
        'filtered_count': 4835713,
        'ipv6_rejected': 0,
        'retention_rate': 0.0018
    },
    'cidr_conversion': {
        'input_ranges': 8910,
        'output_cidrs': 9604,
        'duplicates_removed': 22,
        'min_cidrs_per_range': 1,
        'max_cidrs_per_range': 18,
        'avg_cidrs_per_range': 1.08
    },
    'output': {
        'file_path': 'build/jp/normalized/dbip-jp.txt',
        'file_exists': True,
        'file_size_bytes': 123456
    }
}
```

## Provenance Tracking

Full traceability information:

```python
provenance = {
    'source': {
        'database_path': 'd:/GeoIP&GeoSites_db/Database/geolocationDBIPv4.csv',
        'checksum': 'abc123...',  # If provided
        'snapshot_date': '2024-12'  # If provided
    },
    'pipeline': {
        'normalized_at': '2024-12-14T13:01:53.407388Z',
        'country_code': 'JP',
        'validation_enabled': True
    },
    'components': {
        'parser': 'parse_dbip_csv',
        'filter': 'filter_jp_entries',
        'converter': 'convert_ranges_to_cidrs',
        'deduplicator': 'integrated_in_converter'
    }
}
```

## Performance

Typical performance on standard hardware:

- **Input**: 4.8M entries (DB-IP CSV)
- **Processing Time**: ~50-60 seconds
- **Memory Usage**: < 500 MB
- **Output**: ~9,600 CIDRs for Japan

Performance breakdown:
1. Parse CSV: ~15-20s
2. Filter JP: ~5-10s
3. Convert to CIDR: ~25-30s
4. Save output: <1s

## Error Handling

The script provides comprehensive error handling:

### Input Validation Errors
```
✗ Normalization failed: Input database not found: /path/to/file.csv
```

### Parse Errors
```
✗ Normalization failed: Missing required columns: ['start_ip', 'end_ip']
```

### Conversion Errors
```
✗ Normalization failed: Invalid IP range: start IP 2.0.0.0 is greater than end IP 1.0.0.0
```

### Empty Result Errors
```
✗ Normalization failed: No JP entries found in database
```

## Programmatic Usage

```python
from pathlib import Path
from normalize_geoip import normalize_geoip

# Run normalization
result = normalize_geoip(
    input_path=Path("data/geolocationDBIPv4.csv"),
    output_path=Path("build/jp/normalized/dbip-jp.txt"),
    country_code="JP",
    validate=True,
    source_checksum="abc123...",
    snapshot_date="2024-12"
)

# Access results
print(f"Generated {result.total_cidrs} CIDRs")
print(f"Validation passed: {result.validation_passed}")
print(f"Processing time: {result.statistics['pipeline']['processing_time_seconds']:.2f}s")

# Access provenance
print(f"Source: {result.provenance['source']['database_path']}")
print(f"Normalized at: {result.normalized_at}")
```

## Testing

### Unit Tests

```bash
# Run all tests
python -m pytest tests/jp/test_normalize_geoip.py -v

# Run specific test
python -m pytest tests/jp/test_normalize_geoip.py::TestNormalizeGeoIP::test_integration_with_real_database -v
```

### Test Coverage

- ✅ DataFrame column standardization
- ✅ Complete pipeline integration
- ✅ Custom provenance parameters
- ✅ Error handling for missing files
- ✅ Dataclass structure validation

### Test Results

```
7 passed in 129.71s (0:02:09)
```

## Integration with Pipeline Components

The script integrates these completed components:

1. **CSV Parser** (`geoip_parser.py` via `fetch_geoip.py`)
   - Task 1.4.1: Parse DB-IP CSV
   - Handles gzip compression
   - Column name normalization

2. **JP Filter** (`fetch_geoip.py`)
   - Task 1.4.2: Filter JP entries
   - IPv6 rejection
   - Statistics collection

3. **CIDR Converter** (`cidr_converter.py`)
   - Task 1.4.3: Range-to-CIDR conversion
   - Validation of coverage
   - Deduplication

4. **Column Standardizer**
   - Handles both naming conventions:
     - `ip_range_start/end` → `start_ip/end_ip`
     - `start_ip/end_ip` (unchanged)

## Production Readiness Checklist

- ✅ Complete pipeline integration
- ✅ Comprehensive error handling
- ✅ Structured logging
- ✅ CLI interface with argparse
- ✅ Provenance tracking
- ✅ Statistics collection
- ✅ Validation support
- ✅ Unit tests (7 tests, all passing)
- ✅ Documentation
- ✅ Tested with real database (4.8M entries)
- ✅ Performance verified (~50s processing time)

## Dependencies

Required components (all completed):
- Task 1.4.1: CSV parser ✅
- Task 1.4.2: JP filter ✅
- Task 1.4.3: CIDR converter ✅
- Task 1.4.4: Deduplicator ✅ (integrated in CIDR converter)

Python packages:
- `pandas` - DataFrame operations
- `ipaddress` - IP address manipulation
- Standard library: `argparse`, `logging`, `dataclasses`, `pathlib`, `datetime`

## Future Enhancements

Potential improvements for future iterations:

1. **Multi-threaded Processing**: Parallel conversion of IP ranges
2. **Incremental Updates**: Only process changed entries
3. **Multiple Output Formats**: Support MMDB, SRS formats
4. **Validation Reports**: Generate detailed validation reports
5. **Comparison with Previous**: Diff against previous normalization
6. **Metrics Export**: Export metrics to monitoring systems

## Related Documentation

- [CSV Parser README](./CSV_PARSER_README.md)
- [JP Filter README](./JP_FILTER_README.md)
- [CIDR Converter README](./CIDR_CONVERTER_README.md)
- [Task Completion Summary](./TASK_1.4.6_COMPLETION_SUMMARY.md)

## Support

For issues or questions:
1. Check the error message and logs
2. Verify input database exists and is readable
3. Ensure output directory is writable
4. Run with `--verbose` for detailed logging
5. Review component documentation for specific errors

## License

Part of the OneXray Japan GeoData Pipeline project.
