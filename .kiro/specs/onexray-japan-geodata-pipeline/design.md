# Design Document: OneXray Japan GeoData Pipeline

## Overview

Build a **production-ready pipeline** to generate Japan-specific GeoIP and GeoSite databases in Xray/V2Ray `.dat` format for use in V2RayNG and Exclave proxy clients.

**Scope:** Japan (JP), IPv4 only, `.dat` format only

**Strategy:** DB-IP Country IPv4 as primary source with IP66 and GeoLite2-Country as cross-validation (no data fusion)

## Goals

1. Generate `geoip-jp.dat` containing IPv4 ranges classified as Japan
2. Generate `geosite-jp.dat` containing two domain categories: `jp` and `geo-jp`
3. Establish reproducible, traceable, and auditable build pipeline
4. Enable monthly automated updates via GitHub Actions
5. Provide validation reports comparing primary source against validators
6. Release versioned artifacts via GitHub Releases with manifest and checksums

## Non-Goals

- IPv6 support
- Multi-country databases (only JP)
- MMDB, CSV, or SRS format outputs
- Support for clients other than V2RayNG and Exclave
- City-level lookup or routing
- CDN IP mapping (may be future ADR)
- Daily updates (monthly is sufficient per DB-IP Lite schedule)

## Architecture

### High-Level Pipeline

```
┌─────────────────────────────────────────────────────────┐
│              UPSTREAM DATA SOURCES                      │
├─────────────────────────────────────────────────────────┤
│  DB-IP Country IPv4 (primary)                           │
│  IP66 MMDB (validator)                                  │
│  GeoLite2-Country MMDB (validator via WP Statistics)    │
│  V2Fly domain-list-community (geosite)                  │
│  Team CloudChaser source/geo-jp (geosite)               │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│           FETCH & PROVENANCE LAYER                      │
├─────────────────────────────────────────────────────────┤
│  Download, checksum verification, version recording     │
└─────────────────────────────────────────────────────────┘
                        ↓
        ┌───────────────┴───────────────┐
        ↓                               ↓
┌──────────────────┐          ┌──────────────────┐
│ PRODUCTION PATH  │          │ VALIDATION PATH  │
│                  │          │                  │
│ DB-IP → Filter   │          │ IP66 + GeoLite2  │
│   JP → Normalize │          │ → Normalize      │
│   → Validate     │          │ → Compare        │
│   → Compile      │          │ → Report         │
│                  │          │                  │
│ Output:          │          │ Does NOT modify  │
│ geoip-jp.dat     │          │ production data  │
└──────────────────┘          └──────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│              QUALITY GATE                               │
├─────────────────────────────────────────────────────────┤
│  Coverage check, anomaly detection, test suite         │
│  Reproducibility verification, checksum validation      │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│              RELEASE ARTIFACTS                          │
├─────────────────────────────────────────────────────────┤
│  geoip-jp.dat                                           │
│  geosite-jp.dat                                         │
│  manifest.json                                          │
│  SHA256SUMS                                             │
└─────────────────────────────────────────────────────────┘
```

### Key Architectural Principles

1. **Single source of truth:** DB-IP Country IPv4 determines production GeoIP content
2. **Cross-validation without fusion:** Validators provide confidence signals, not data merges
3. **Separation of concerns:** GeoIP and GeoSite pipelines are independent
4. **Traceability:** Every release traceable to source snapshots via checksums and commits
5. **Fail-safe:** Pipeline fails if quality gates not met; never publishes invalid artifacts

## Data Sources

### GeoIP Sources

| Source | Role | License | Update Frequency |
|--------|------|---------|------------------|
| **DB-IP Lite Country IPv4** | Primary production source | CC BY 4.0 | Monthly |
| **IP66 MMDB** | Cross-validator | Custom (check license) | Variable |
| **GeoLite2-Country MMDB** | Cross-validator | CC BY-SA 4.0 | Weekly (via WP Statistics) |

#### Why DB-IP Country (not City)?

- City dataset contains unnecessary fields for country-level routing
- Country dataset is smaller and faster to process
- Country-level classification is sufficient for proxy routing
- Avoids false promises of city-level accuracy

**Important:** Use WP Statistics' **GeoLite2-Country** distribution as independent validator, NOT their DbIP mirror (which would be circular validation).

### GeoSite Sources

| Source | Role | License | Categories |
|--------|------|---------|------------|
| **V2Fly domain-list-community** | Primary domain rules + builder | MIT | Selected JP categories |
| **Team CloudChaser source/geo-jp** | Geo-restricted services | MIT (verify data sources) | `geo-jp` only |
| **ChellyL geosite.txt** | Category index reference | Unspecified (manual upload) | Reference only |

#### Category Definitions

**`geosite:jp`** - Japanese services and infrastructure domains
- Initial sources: V2Fly `category-bank-jp`, `category-ntp-jp`
- Curated additions subject to review
- NOT automatic inclusion of all `.jp` TLDs

**`geosite:geo-jp`** - Services with Japan geo-restrictions
- Source: Team CloudChaser `source/geo-jp`
- Distinct semantic meaning from general JP domains
- Kept separate to allow different routing policies

## Components and Interfaces

### Component Overview

The pipeline consists of six primary components:

1. **Fetch Layer** - Downloads and verifies upstream data sources
2. **Normalization Layer** - Converts raw data to standardized formats
3. **Validation Layer** - Cross-validates data against multiple sources
4. **Compilation Layer** - Builds Xray/V2Ray `.dat` files
5. **Quality Gate Layer** - Enforces release criteria
6. **Release Layer** - Publishes artifacts via GitHub

### Interface Contracts

#### IDataFetcher
```python
class IDataFetcher:
    def fetch(source: SourceConfig) -> FetchResult:
        """
        Download data from upstream source.
        
        Returns:
          FetchResult containing:
            - filepath: local path to downloaded file
            - checksum: SHA256 of file
            - timestamp: download time
            - metadata: source-specific info (version, date, etc.)
        
        Raises:
          FetchError if download fails or checksum mismatch
        """
```

#### INormalizer
```python
class INormalizer:
    def normalize(input: FetchResult, country: str) -> NormalizedData:
        """
        Convert source data to normalized format.
        
        For GeoIP: filters by country, converts ranges to CIDR
        For GeoSite: extracts domains, preserves rule types
        
        Returns:
          NormalizedData containing:
            - entries: list of normalized entries
            - metadata: normalization stats
            - provenance: source traceability
        
        Raises:
          NormalizationError if input invalid or malformed
        """
```

#### IValidator
```python
class IValidator:
    def validate(production: NormalizedData, 
                 validators: List[NormalizedData]) -> ValidationReport:
        """
        Cross-validate production data against validator sources.
        
        Returns:
          ValidationReport containing:
            - coverage_metrics: agreement % with validators
            - differences: entries only in production or only in validators
            - recommendations: pass/warn/fail status
        """
```

#### ICompiler
```python
class ICompiler:
    def compile(normalized: NormalizedData, 
                output_path: str) -> CompilationResult:
        """
        Compile normalized data to Xray .dat format.
        
        Returns:
          CompilationResult containing:
            - filepath: path to compiled .dat file
            - checksum: SHA256 of artifact
            - statistics: entry counts, file size
            - validation_status: protobuf validity check
        
        Raises:
          CompilationError if compilation fails or output invalid
        """
```

#### IQualityGate
```python
class IQualityGate:
    def check(compilation: CompilationResult,
              validation: ValidationReport,
              policy: PolicyConfig) -> GateResult:
        """
        Evaluate if release criteria met.
        
        Returns:
          GateResult containing:
            - passed: boolean
            - failed_checks: list of failed criteria
            - warnings: list of concerning but non-blocking issues
        """
```

### Component Interactions

```
┌─────────────┐
│   Fetcher   │──→ FetchResult
└─────────────┘
       ↓
┌─────────────┐
│ Normalizer  │──→ NormalizedData (production)
└─────────────┘
       ↓                           ↓
       ↓                    ┌─────────────┐
       ↓                    │  Validator  │──→ ValidationReport
       ↓                    └─────────────┘
       ↓                           ↓
┌─────────────┐                   ↓
│  Compiler   │──→ CompilationResult
└─────────────┘                   ↓
       ↓                           ↓
       └──────────→ ┌─────────────────┐
                    │  Quality Gate   │──→ pass/fail
                    └─────────────────┘
                            ↓
                    ┌─────────────┐
                    │   Release   │
                    └─────────────┘
```

## Data Models

### FetchResult

```python
@dataclass
class FetchResult:
    source_name: str
    source_url: str
    local_path: Path
    sha256: str
    fetched_at: datetime
    file_size_bytes: int
    metadata: Dict[str, Any]  # source-specific: version, snapshot_date, etc.
```

### NormalizedData (GeoIP)

```python
@dataclass
class GeoIPEntry:
    cidr: str           # e.g., "1.0.16.0/20"
    country_code: str   # "JP"
    ip_version: int     # 4

@dataclass
class NormalizedGeoIP:
    entries: List[GeoIPEntry]
    source: str
    normalization_method: str
    statistics: Dict[str, int]  # prefix_count, source_range_count, etc.
    provenance: FetchResult
```

### NormalizedData (GeoSite)

```python
@dataclass
class DomainRule:
    type: str         # "domain", "full", "keyword", "regexp"
    value: str        # the domain/pattern
    attributes: Dict  # optional metadata

@dataclass
class NormalizedGeoSite:
    category: str                # "jp" or "geo-jp"
    rules: List[DomainRule]
    source: str
    statistics: Dict[str, int]   # rule_count by type
    provenance: List[FetchResult]  # may come from multiple sources
```

### ValidationReport

```python
@dataclass
class CoverageMetric:
    validator_name: str
    coverage_percent: float      # 0.0 to 1.0
    production_only_count: int
    validator_only_count: int
    intersection_count: int

@dataclass
class ValidationReport:
    production_source: str
    validators: List[CoverageMetric]
    overall_confidence: str  # "high", "medium", "low"
    recommendations: str     # "pass", "review", "fail"
    generated_at: datetime
```

### CompilationResult

```python
@dataclass
class CompilationResult:
    artifact_path: Path
    artifact_type: str        # "geoip" or "geosite"
    sha256: str
    file_size_bytes: int
    entry_count: int
    protobuf_valid: bool
    xray_load_test_passed: bool
    compiled_at: datetime
```

### GateResult

```python
@dataclass
class CheckResult:
    check_name: str
    passed: bool
    actual_value: Any
    threshold: Any
    message: str

@dataclass
class GateResult:
    overall_passed: bool
    checks: List[CheckResult]
    warnings: List[str]
    recommendation: str  # "release", "review", "block"
```

### Manifest

```python
@dataclass
class ArtifactManifest:
    project: str
    version: str              # YYYY.MM format
    generated_at: datetime
    git_commit: str
    
    scope: Dict               # country, ip_version, formats, clients
    sources: Dict             # primary + validators with metadata
    artifacts: Dict           # paths, checksums, statistics
    validation: Dict          # quality gate results
    toolchain: Dict           # compiler versions
    usage: Dict               # client reference syntax
```

## Component Design

### 1. GeoIP Normalization Pipeline

**Input:** DB-IP Country IPv4 CSV (gzipped)
```
ip_range_start, ip_range_end, country_code
```

**Process:**
1. Parse CSV with named columns (not positional)
2. Filter rows where `country_code == "JP"`
3. Reject any IPv6 entries
4. Validate `start_ip <= end_ip`
5. Convert inclusive IP ranges to minimal CIDR list
6. Sort and deduplicate prefixes
7. Detect and report overlaps
8. Generate intermediate CIDR text file

**Output:** Normalized prefix list for compiler

**Key Algorithm - Range to CIDR Conversion:**
```python
def range_to_cidr(start_ip: str, end_ip: str) -> List[str]:
    """
    Convert inclusive IP range to minimal set of CIDR blocks
    ensuring no address expansion beyond original range.
    
    Example:
      range_to_cidr("1.0.16.0", "1.0.31.255")
      → ["1.0.16.0/20"]
    """
    # Use ipaddress.summarize_address_range()
    # Validate no expansion occurred
```

**Validation Rules:**
- All addresses MUST be IPv4
- All country codes MUST be "JP"
- No invalid ranges (start > end)
- No duplicate prefixes in output
- Coverage must not expand beyond input ranges

### 2. Cross-Validation Layer

**Purpose:** Verify DB-IP classification against independent sources without modifying production data.

**Metrics Tracked:**

| Metric | Definition | Threshold |
|--------|------------|-----------|
| `dbip_prefix_count` | Total prefixes in production output | Baseline |
| `ip66_coverage` | % of DB-IP ranges also classified JP by IP66 | >80% (TBD) |
| `geolite2_coverage` | % of DB-IP ranges also classified JP by GeoLite2 | >80% (TBD) |
| `dbip_only_ranges` | Prefixes in DB-IP but not in validators | Report only |
| `validator_only_ranges` | Prefixes in validators but not in DB-IP | Report only |
| `changed_prefix_count` | Delta vs previous release | Monitor trend |

**Comparison Algorithm:**
```python
def compare_coverage(dbip_prefixes: List[str], 
                     validator_prefixes: List[str]) -> Dict:
    """
    Calculate intersection and differences between prefix sets.
    Uses interval tree or IP set operations for efficiency.
    
    Returns:
      - intersection: prefixes agreed by both
      - dbip_only: prefixes unique to DB-IP
      - validator_only: prefixes unique to validator
      - coverage_percent: intersection / dbip_total
    """
```

**Decision Policy:**

| Condition | Action |
|-----------|--------|
| Both validators agree with DB-IP (>80% coverage) | ✅ Pass |
| One validator disagrees significantly | ⚠️ Warning, proceed with review |
| Both validators disagree significantly | ❌ Block release, manual review |
| Validator unavailable | ⚠️ Proceed with partial validation flag |
| DB-IP unavailable or returns zero JP prefixes | ❌ Fail build |

**Important:** Thresholds (80%) are initial estimates. Real thresholds must be established from historical snapshot analysis during Phase 1 implementation.

### 3. GeoIP Compiler

**Input:** Normalized IPv4 CIDR list for JP

**Output:** `geoip-jp.dat` in Xray/V2Ray GeoIP protobuf format

**Process:**
1. Load CIDR list
2. Convert each prefix to protobuf GeoIP entry
3. Set country code to "JP"
4. Serialize to `.dat` file
5. **Quality gate:** Read file back with compatible parser
6. Verify all entries are JP and IPv4
7. Run integration test with pinned Xray Core version

**Tool Selection:**
- Use existing Xray-compatible compiler (e.g., `v2fly/geoip` tooling)
- Pin specific version/commit for reproducibility
- Do NOT implement custom protobuf serializer without necessity

**Validation:**
```python
def validate_geoip_dat(filepath: str) -> bool:
    """
    Read compiled .dat file and verify:
    - File is valid protobuf
    - Contains exactly one country: JP
    - All entries are IPv4 (no IPv6)
    - No empty or malformed entries
    - File can be loaded by Xray Core
    """
```

### 4. GeoSite Pipeline

**Input Sources:**
- V2Fly domain-list-community selected categories
- Team CloudChaser `source/geo-jp`
- Manual curated additions (through PR)

**Output:** `geosite-jp.dat` with two categories: `jp` and `geo-jp`

**Process:**
1. Fetch allowlisted V2Fly categories (baseline: `category-bank-jp`, `category-ntp-jp`)
2. Fetch Team CloudChaser `source/geo-jp` from pinned commit
3. Parse domain rules preserving semantics (`domain:`, `full:`, `keyword:`, `regexp:`)
4. Normalize domains (lowercase, strip trailing dots where safe)
5. Deduplicate by rule type + normalized value
6. Build two separate categories
7. Compile to `geosite-jp.dat` using V2Fly builder
8. Validate protobuf structure

**Important Rules:**
- Do NOT auto-include all `.jp` TLD domains
- Do NOT merge `jp` and `geo-jp` categories
- Do NOT convert all rules to `domain:` type (preserve regex, keyword, etc.)
- Do verify source licenses permit redistribution

**Validation:**
```python
def validate_geosite_dat(filepath: str) -> bool:
    """
    Read compiled .dat file and verify:
    - Contains categories: jp, geo-jp
    - All domains are valid format
    - No empty categories
    - File can be loaded by Xray Core
    """
```

## Repository Structure

```
onexray-assets/
├── .github/
│   └── workflows/
│       ├── build-jp.yml          # Monthly build workflow
│       ├── validate-jp.yml       # PR validation workflow
│       └── release-jp.yml        # Release creation workflow
│
├── .kiro/
│   └── specs/
│       └── onexray-japan-geodata-pipeline/
│           ├── design.md         # This file
│           ├── requirements.md   # To be generated
│           └── tasks.md          # To be generated
│
├── config/
│   └── jp/
│       ├── sources.yml           # Source URLs, versions, checksums
│       ├── policy.yml            # Quality gate thresholds
│       └── categories.yml        # GeoSite category allowlist
│
├── data/
│   └── jp/
│       ├── geoip/
│       │   └── README.md         # GeoIP data documentation
│       └── geosite/
│           ├── allowlist.txt     # Approved V2Fly categories
│           └── README.md         # GeoSite data documentation
│
├── scripts/
│   └── jp/
│       ├── fetch_geoip.py        # Download and verify GeoIP sources
│       ├── normalize_geoip.py    # Range to CIDR conversion
│       ├── validate_geoip.py     # Cross-validation logic
│       ├── compile_geoip.py      # Build geoip-jp.dat
│       ├── fetch_geosite.py      # Download GeoSite sources
│       ├── compile_geosite.py    # Build geosite-jp.dat
│       └── generate_manifest.py  # Create manifest.json
│
├── tests/
│   └── jp/
│       ├── test_geoip_ranges.py      # Unit tests for range conversion
│       ├── test_geoip_protobuf.py    # Protobuf validation tests
│       ├── test_geosite_domains.py   # Domain validation tests
│       ├── test_integration.py       # Xray Core integration tests
│       └── fixtures/
│           ├── sample_jp_ranges.csv
│           ├── sample_domains.txt
│           └── expected_output.dat
│
├── build/              # Generated during pipeline (not committed)
│   └── jp/
│       ├── normalized/
│       │   ├── dbip-jp.txt
│       │   ├── ip66-jp.txt
│       │   └── geolite2-jp.txt
│       ├── reports/
│       │   └── validation_report.json
│       └── staging/
│           ├── geoip-jp.dat
│           └── geosite-jp.dat
│
├── dist/               # Release artifacts (created on release)
│   └── jp/
│       ├── geoip-jp.dat
│       ├── geosite-jp.dat
│       ├── manifest.json
│       └── SHA256SUMS
│
├── docs/
│   ├── SOURCES.md              # Data source documentation
│   ├── VALIDATION.md           # Validation methodology
│   ├── V2RAYNG_GUIDE.md        # V2RayNG installation guide
│   └── EXCLAVE_GUIDE.md        # Exclave installation guide
│
├── .gitignore
├── LICENSE
└── README.md
```

**Git Commit Policy:**
- Commit: config, scripts, tests, docs
- Do NOT commit: `build/`, `dist/`, large source CSV/MMDB files
- Large sources downloaded during CI workflow

## Configuration Design

### sources.yml

```yaml
version: "1.0"

geoip:
  primary:
    name: "DB-IP Lite Country IPv4"
    provider: "db-ip"
    dataset: "country"
    url: "https://download.db-ip.com/free/dbip-country-lite-2024-01.csv.gz"
    # Note: URL contains date, must be updated monthly
    checksum_url: "https://download.db-ip.com/free/dbip-country-lite-2024-01.csv.gz.sha256"
    license: "CC BY 4.0"
    attribution: "IP geolocation by DB-IP (https://db-ip.com)"
    country_code: "JP"
    ip_version: 4
    update_schedule: "monthly"
  
  validators:
    - name: "IP66"
      format: "mmdb"
      url: "https://ip66.dev/download/ip66.mmdb"
      license: "Check https://ip66.dev/license"
      role: "cross-validation"
    
    - name: "GeoLite2-Country"
      provider: "maxmind"
      distribution: "wp-statistics"
      format: "mmdb"
      url: "https://github.com/wp-statistics/GeoLite2-City/raw/master/GeoLite2-Country.mmdb"
      license: "CC BY-SA 4.0"
      attribution: "MaxMind GeoLite2"
      role: "cross-validation"

geosite:
  categories:
    jp:
      sources:
        - provider: "v2fly"
          repo: "https://github.com/v2fly/domain-list-community"
          commit: "PINNED_COMMIT_SHA"  # To be filled during implementation
          categories:
            - "category-bank-jp"
            - "category-ntp-jp"
          license: "MIT"
    
    geo-jp:
      sources:
        - provider: "team-cloudchaser"
          repo: "https://github.com/team-cloudchaser/domain-db"
          commit: "PINNED_COMMIT_SHA"  # To be filled during implementation
          file: "source/geo-jp"
          license: "MIT (verify data source licenses)"

compiler:
  geoip:
    tool: "v2fly/geoip"
    version: "PINNED_VERSION"  # To be determined during implementation
  
  geosite:
    tool: "v2fly/domain-list-community"
    version: "PINNED_VERSION"  # To be determined during implementation
  
  xray_core_test_version: "PINNED_VERSION"  # For integration testing

targets:
  clients:
    - name: "V2RayNG"
      version: "TBD"  # To be tested during implementation
      reference_syntax: "ext:geoip-jp.dat:jp"
    
    - name: "Exclave"
      version: "TBD"  # To be tested during implementation
      reference_syntax: "ext:geoip-jp.dat:jp"
```

### policy.yml

```yaml
version: "1.0"

quality_gates:
  geoip:
    validation:
      # Minimum coverage from validators (to be tuned after baseline)
      min_ip66_coverage: 0.80
      min_geolite2_coverage: 0.80
      
      # Maximum change from previous release (flag for review)
      max_prefix_change_percent: 0.20
      
      # Fail build if no JP prefixes found
      min_prefix_count: 1
      
      # Validator availability
      require_all_validators: false  # Allow partial validation
      require_at_least_one_validator: true
    
    compilation:
      # Must pass protobuf validation
      require_valid_protobuf: true
      # Must load in Xray Core
      require_xray_load_test: true
      # Must contain only IPv4
      allow_ipv6: false
  
  geosite:
    validation:
      # Categories must exist
      required_categories:
        - "jp"
        - "geo-jp"
      
      # Minimum domains per category
      min_domains_per_category: 1
      
      # Maximum change from previous release
      max_domain_change_percent: 0.30
    
    compilation:
      require_valid_protobuf: true
      require_xray_load_test: true

release:
  # Only create release if all quality gates pass
  require_all_gates_pass: true
  
  # Create PR instead of direct release on updates
  update_via_pr: true
  
  # Skip release if no changes detected
  skip_no_change_release: true
```

## Workflow Design

### Monthly Update Workflow

**Trigger:** 
- Scheduled: First Monday of each month
- Manual: `workflow_dispatch`

**Steps:**

1. **Fetch Phase**
   - Download DB-IP Country IPv4 snapshot
   - Download IP66 MMDB
   - Download GeoLite2-Country MMDB
   - Record checksums, dates, URLs
   - Cache sources for validation and production paths

2. **GeoIP Production Phase**
   - Parse DB-IP CSV
   - Filter JP entries
   - Normalize to CIDR prefixes
   - Save normalized output: `build/jp/normalized/dbip-jp.txt`

3. **GeoIP Validation Phase**
   - Parse IP66 MMDB for JP entries
   - Parse GeoLite2 MMDB for JP entries
   - Save normalized outputs
   - Compare DB-IP against validators
   - Calculate coverage metrics
   - Generate validation report: `build/jp/reports/validation_report.json`

4. **GeoIP Compilation Phase**
   - Compile `dbip-jp.txt` → `build/jp/staging/geoip-jp.dat`
   - Validate protobuf structure
   - Run Xray Core load test
   - Calculate artifact checksum

5. **GeoSite Phase**
   - Fetch allowlisted V2Fly categories
   - Fetch Team CloudChaser `geo-jp`
   - Normalize and deduplicate domains
   - Compile → `build/jp/staging/geosite-jp.dat`
   - Validate protobuf structure
   - Run Xray Core load test

6. **Quality Gate Phase**
   - Check all quality gates from `policy.yml`
   - If any gate fails: stop workflow, create issue
   - If all pass: proceed to release preparation

7. **Release Preparation Phase**
   - Generate `manifest.json`
   - Calculate SHA256 for artifacts
   - Create `SHA256SUMS`
   - Compare with previous release
   - If no changes: exit without release

8. **Pull Request Phase**
   - Create new branch: `update/jp-geodata-YYYY-MM`
   - Commit validation report and manifest
   - Create PR with summary:
     - Source snapshot dates
     - Prefix count changes
     - Domain count changes
     - Validation metrics
     - Quality gate results
   - Request review

9. **Release Phase** (after PR merge)
   - Create GitHub Release with tag `vYYYY.MM`
   - Upload artifacts to release:
     - `geoip-jp.dat`
     - `geosite-jp.dat`
     - `manifest.json`
     - `SHA256SUMS`
   - Copy artifacts to `dist/jp/`

### PR Validation Workflow

**Trigger:** Pull Request

**Steps:**
1. Run all unit tests
2. Run validation scripts on fixtures
3. Check configuration syntax
4. If PR modifies scripts or config: run full build in test mode
5. Report results as PR check

## Manifest Format

```json
{
  "project": "OneXray Japan GeoData",
  "version": "2024.01",
  "generated_at": "2024-01-15T10:30:00Z",
  "git_commit": "abc123def456",
  
  "scope": {
    "country": "JP",
    "ip_version": 4,
    "formats": [".dat"],
    "target_clients": ["V2RayNG", "Exclave"]
  },
  
  "sources": {
    "geoip": {
      "primary": {
        "provider": "DB-IP",
        "dataset": "DB-IP Lite Country IPv4",
        "snapshot_date": "2024-01",
        "url": "https://download.db-ip.com/free/dbip-country-lite-2024-01.csv.gz",
        "sha256": "abc123...",
        "license": "CC BY 4.0",
        "attribution": "IP geolocation by DB-IP (https://db-ip.com)"
      },
      "validators": [
        {
          "name": "IP66",
          "snapshot_date": "2024-01-10",
          "coverage": 0.87
        },
        {
          "name": "GeoLite2-Country",
          "snapshot_date": "2024-01-12",
          "coverage": 0.92
        }
      ]
    },
    "geosite": {
      "v2fly": {
        "repo": "v2fly/domain-list-community",
        "commit": "def456...",
        "categories": ["category-bank-jp", "category-ntp-jp"]
      },
      "cloudchaser": {
        "repo": "team-cloudchaser/domain-db",
        "commit": "ghi789...",
        "file": "source/geo-jp"
      }
    }
  },
  
  "artifacts": {
    "geoip-jp.dat": {
      "sha256": "xyz789...",
      "size_bytes": 12345,
      "prefix_count": 456,
      "category": "jp"
    },
    "geosite-jp.dat": {
      "sha256": "uvw456...",
      "size_bytes": 67890,
      "categories": {
        "jp": {
          "domain_count": 123
        },
        "geo-jp": {
          "domain_count": 45
        }
      }
    }
  },
  
  "validation": {
    "all_quality_gates_passed": true,
    "geoip_validation": {
      "ip66_coverage": 0.87,
      "geolite2_coverage": 0.92,
      "prefix_change_vs_previous": 0.05
    }
  },
  
  "toolchain": {
    "geoip_compiler": {
      "tool": "v2fly/geoip",
      "version": "1.2.3"
    },
    "geosite_compiler": {
      "tool": "v2fly/domain-list-community",
      "version": "4.5.6"
    },
    "xray_core_tested": "1.8.4"
  },
  
  "usage": {
    "v2rayng": {
      "geoip_reference": "ext:geoip-jp.dat:jp",
      "geosite_reference": [
        "ext:geosite-jp.dat:jp",
        "ext:geosite-jp.dat:geo-jp"
      ]
    },
    "exclave": {
      "geoip_reference": "ext:geoip-jp.dat:jp",
      "geosite_reference": [
        "ext:geosite-jp.dat:jp",
        "ext:geosite-jp.dat:geo-jp"
      ]
    }
  }
}
```

## Testing Strategy

### Unit Tests

**test_geoip_ranges.py:**
- Range to CIDR conversion accuracy
- IPv4 validation
- Duplicate detection
- Overlap detection
- Sort ordering

**test_geoip_protobuf.py:**
- Protobuf serialization
- Protobuf deserialization
- Country code preservation
- IPv4 type enforcement

**test_geosite_domains.py:**
- Domain normalization
- Rule type preservation
- Deduplication
- Allowlist enforcement

### Integration Tests

**test_integration.py:**
- Load `geoip-jp.dat` in Xray Core
- Load `geosite-jp.dat` in Xray Core
- Match sample JP IPs against `geoip:jp`
- Match sample domains against `geosite:jp` and `geosite:geo-jp`
- Verify external reference syntax: `ext:geoip-jp.dat:jp`

### Client Compatibility Tests

**Manual testing required (document in `docs/`):**

**V2RayNG:**
1. Copy `geoip-jp.dat` to V2RayNG assets directory
2. Configure rule: `"ip": ["ext:geoip-jp.dat:jp"]`
3. Test with known JP IP address
4. Verify routing decision
5. Document app version, Xray Core version, test date

**Exclave:**
1. Import `geoip-jp.dat` via Exclave asset manager
2. Configure rule: `"ip": ["ext:geoip-jp.dat:jp"]`
3. Test with known JP IP address
4. Verify routing decision
5. Document app version, Xray Core version, test date

## Implementation Phases

### Phase 1: Foundation (Week 1-2)
- Create repository structure
- Implement `sources.yml` and `policy.yml`
- Write DB-IP fetcher and normalizer
- Write range-to-CIDR converter
- Unit tests for normalization
- Document legacy `.dat` files

### Phase 2: GeoIP Production (Week 3-4)
- Implement IP66 parser
- Implement GeoLite2 parser
- Implement cross-validation logic
- Write validation report generator
- Implement GeoIP compiler wrapper
- Integration tests with Xray Core

### Phase 3: GeoSite (Week 5-6)
- Audit V2Fly categories
- Audit Team CloudChaser `geo-jp`
- Implement GeoSite fetcher
- Implement domain normalizer
- Implement GeoSite compiler wrapper
- Integration tests with Xray Core

### Phase 4: CI/CD (Week 7-8)
- Implement GitHub Actions workflows
- Test monthly update workflow
- Test PR validation workflow
- Implement manifest generator
- Create release workflow
- Write V2RayNG and Exclave guides

## Technical Decisions (ADRs)

### ADR-001: Use DB-IP Country (not City) as GeoIP source

**Decision:** Use DB-IP Lite **Country** IPv4 dataset, not City dataset

**Rationale:**
- Country-level classification sufficient for proxy routing
- Smaller dataset, faster processing
- Avoids misleading promises of city-level accuracy
- City dataset contains unnecessary fields (lat/lon, timezone, etc.)

**Consequences:**
- No city-level lookup capability
- If city-level needed in future, requires separate ADR and pipeline

### ADR-002: Cross-validation without data fusion

**Decision:** Validators (IP66, GeoLite2) provide confidence signals only; they do NOT contribute prefixes to production output

**Rationale:**
- Single source of truth maintains traceability
- Conflicting sources would create non-deterministic results
- Changes in production data always traceable to DB-IP updates
- Validators detect anomalies, not "truth by majority vote"

**Consequences:**
- If validators disagree significantly, manual review required
- Cannot automatically "fill gaps" from validator data
- Validation reports are advisory, not prescriptive

### ADR-003: IPv4 only

**Decision:** Only IPv4 addresses in GeoIP output

**Rationale:**
- Aligns with project scope
- Simplifies validation and testing
- IPv6 geolocation accuracy still lower than IPv4

**Consequences:**
- IPv6 traffic not matched by `geoip:jp` rule
- Users must handle IPv6 separately or use fallback rules

### ADR-004: Monthly updates, not daily

**Decision:** Scheduled update workflow runs monthly

**Rationale:**
- DB-IP Lite updated monthly
- More frequent updates provide no value
- Reduces CI resource usage
- Gives time for review before release

**Consequences:**
- GeoIP data freshness limited to monthly snapshots
- If urgent update needed, manual `workflow_dispatch` available

### ADR-005: Release via PR, not automatic

**Decision:** Updates create Pull Request for review, not automatic release

**Rationale:**
- Human oversight prevents automated errors
- Validation metrics reviewed before release
- Breaking changes caught before distribution

**Consequences:**
- Releases require manual PR merge
- Slight delay between data fetch and release
- Added safety at cost of full automation

### ADR-006: Separate `jp` and `geo-jp` GeoSite categories

**Decision:** Maintain two distinct domain categories

**Rationale:**
- Different semantic meanings (general JP vs geo-restricted)
- Different sources (V2Fly vs CloudChaser)
- Allows different routing policies

**Consequences:**
- Users can choose one or both categories
- More granular control, but more config complexity

### ADR-007: External geodata filenames `geoip-jp.dat` and `geosite-jp.dat`

**Decision:** Use custom filenames, not overwrite default `geoip.dat`/`geosite.dat`

**Rationale:**
- Avoids replacing client's default geodata
- Prevents breaking existing user configs
- Allows coexistence with other geodata
- Requires `ext:` syntax support in clients

**Consequences:**
- Must verify V2RayNG and Exclave support custom filenames
- Requires testing external reference syntax
- May not work on clients without external geodata support

## Open Questions (To be resolved during implementation)

1. **Exact version pinning:**
   - Which Xray Core version for testing?
   - Which GeoIP compiler version?
   - Which GeoSite compiler version?
   - Which V2RayNG version tested?
   - Which Exclave version tested?

2. **Validation thresholds:**
   - What % coverage from validators is acceptable?
   - What % prefix change triggers manual review?
   - Should we require both validators or allow one?

3. **GeoSite allowlist:**
   - Are `category-bank-jp` and `category-ntp-jp` sufficient baseline?
   - What other V2Fly categories should be included?
   - How to evaluate new category requests?

4. **Legacy `.dat` files:**
   - What is content and format of existing `geoip-cdn-jp-mm-ph.dat`?
   - Should they be archived, deleted, or kept?
   - Are they compatible with new pipeline?

5. **IP66 and GeoLite2 licensing:**
   - Final confirmation of redistribution permissions
   - Attribution requirements
   - Any usage restrictions

## Correctness Properties

### GeoIP Correctness Properties

**Property 1: IPv4 Exclusivity**
```
∀ entry ∈ geoip-jp.dat:
  entry.ip_version = 4
```
All entries in the output must be IPv4 addresses. No IPv6 addresses allowed.

**Property 2: Country Code Consistency**
```
∀ entry ∈ geoip-jp.dat:
  entry.country_code = "JP"
```
All entries must have country code "JP". No other country codes allowed.

**Property 3: CIDR Range Validity**
```
∀ cidr ∈ normalized_output:
  is_valid_ipv4_cidr(cidr) ∧
  network_address(cidr) ≤ broadcast_address(cidr)
```
All CIDR blocks must be valid IPv4 CIDR notation with correct network boundaries.

**Property 4: Range Equivalence**
```
∀ input_range ∈ DB-IP_source:
  coverage(input_range) = coverage(cidr_conversion(input_range))
```
Converting inclusive IP ranges to CIDR blocks must preserve exact address coverage (no expansion, no gaps).

**Property 5: No Duplicates**
```
∀ cidr_i, cidr_j ∈ normalized_output where i ≠ j:
  cidr_i ≠ cidr_j
```
No duplicate CIDR blocks in the final output.

**Property 6: Deterministic Output**
```
∀ input, toolchain:
  compile(input, toolchain) at time_t1 = compile(input, toolchain) at time_t2
```
Given identical input and toolchain versions, output must be identical (reproducible builds).

### GeoSite Correctness Properties

**Property 7: Category Completeness**
```
categories(geosite-jp.dat) = {"jp", "geo-jp"}
```
Output must contain exactly these two categories.

**Property 8: Domain Format Validity**
```
∀ rule ∈ geosite-jp.dat:
  (rule.type = "domain" ⟹ is_valid_domain(rule.value)) ∧
  (rule.type = "full" ⟹ is_valid_fqdn(rule.value)) ∧
  (rule.type = "regexp" ⟹ is_valid_regex(rule.value))
```
All domain rules must have valid format according to their type.

**Property 9: Rule Type Preservation**
```
∀ rule_in ∈ source:
  ∃ rule_out ∈ output: rule_out.type = rule_in.type ∧ rule_out.value = normalize(rule_in.value)
```
Normalization must preserve rule types (domain, full, keyword, regexp).

**Property 10: Category Separation**
```
categories("jp") ∩ categories("geo-jp") = ∅
  ⟹ separate_sources("jp") ≠ separate_sources("geo-jp")
```
The two categories have different semantic meanings and distinct sources.

### Validation Correctness Properties

**Property 11: Validator Independence**
```
validator_data("IP66") ∉ production_data_sources ∧
validator_data("GeoLite2") ∉ production_data_sources
```
Validators must be independent sources, not derivatives of production source.

**Property 12: Coverage Monotonicity**
```
∀ validator_v, production_p:
  coverage(v, p) ∈ [0, 1]
```
Coverage metric must be a valid percentage between 0 and 100%.

**Property 13: Quality Gate Consistency**
```
all_gates_passed(result) ⟹ can_release(result)
¬all_gates_passed(result) ⟹ ¬can_release(result)
```
Release only occurs if all quality gates pass.

### Client Compatibility Properties

**Property 14: Protobuf Validity**
```
∀ artifact ∈ {geoip-jp.dat, geosite-jp.dat}:
  can_parse_protobuf(artifact, xray_core_version)
```
Artifacts must be valid protobuf files loadable by target Xray Core version.

**Property 15: External Reference Support**
```
∀ client ∈ {V2RayNG, Exclave}:
  can_reference(client, "ext:geoip-jp.dat:jp") ∧
  can_reference(client, "ext:geosite-jp.dat:jp")
```
Target clients must support external geodata reference syntax.

## Error Handling

### Error Categories

1. **Fetch Errors** - Network issues, missing sources, checksum mismatches
2. **Parse Errors** - Malformed CSV, invalid MMDB, corrupt files
3. **Validation Errors** - Invalid IP ranges, bad domain formats, missing data
4. **Compilation Errors** - Protobuf serialization failures, invalid output
5. **Quality Gate Errors** - Threshold violations, anomaly detection triggers

### Error Handling Strategy by Component

#### Fetcher

| Error | Strategy | Recovery |
|-------|----------|----------|
| Network timeout | Retry 3x with exponential backoff | Fail build if all retries exhausted |
| 404 Not Found | Fail immediately | Manual intervention required |
| Checksum mismatch | Fail immediately | Indicates upstream corruption |
| File size zero | Fail immediately | Invalid source data |

**Code Pattern:**
```python
def fetch_with_retry(url: str, max_retries: int = 3) -> FetchResult:
    for attempt in range(max_retries):
        try:
            return fetch(url)
        except NetworkError as e:
            if attempt == max_retries - 1:
                raise FetchError(f"Failed after {max_retries} attempts: {e}")
            time.sleep(2 ** attempt)  # exponential backoff
```

#### Normalizer

| Error | Strategy | Recovery |
|-------|----------|----------|
| Invalid IP range (start > end) | Skip entry, log warning | Continue with valid entries |
| IPv6 in IPv4-only source | Skip entry, log warning | Expected behavior per ADR-003 |
| Missing required column | Fail immediately | Source format changed |
| Unparseable CIDR | Skip entry, log error | Continue with valid entries |
| Zero entries after filtering | Fail immediately | No JP data found (anomaly) |

**Code Pattern:**
```python
def normalize_geoip(csv_data: pd.DataFrame) -> NormalizedGeoIP:
    valid_entries = []
    errors = []
    
    for idx, row in csv_data.iterrows():
        try:
            entry = validate_and_convert(row)
            valid_entries.append(entry)
        except ValidationError as e:
            errors.append(f"Row {idx}: {e}")
            # Continue processing
    
    if len(valid_entries) == 0:
        raise NormalizationError("No valid entries after normalization")
    
    if len(errors) > 0:
        logger.warning(f"Skipped {len(errors)} invalid entries")
    
    return NormalizedGeoIP(entries=valid_entries, ...)
```

#### Validator

| Error | Strategy | Recovery |
|-------|----------|----------|
| Validator source unavailable | Mark validator as unavailable | Proceed with partial validation if policy allows |
| Coverage < threshold | Generate warning report | Decision per policy.yml |
| Validator data format error | Mark validator as failed | Proceed with remaining validators |

**Code Pattern:**
```python
def cross_validate(production: NormalizedGeoIP,
                   validators: List[ValidatorConfig]) -> ValidationReport:
    metrics = []
    
    for validator in validators:
        try:
            validator_data = fetch_and_normalize(validator)
            metric = calculate_coverage(production, validator_data)
            metrics.append(metric)
        except ValidatorError as e:
            logger.error(f"Validator {validator.name} failed: {e}")
            if policy.require_all_validators:
                raise
            # Continue with partial validation
    
    if len(metrics) == 0 and policy.require_at_least_one_validator:
        raise ValidationError("No validators available")
    
    return ValidationReport(validators=metrics, ...)
```

#### Compiler

| Error | Strategy | Recovery |
|-------|----------|----------|
| Protobuf serialization error | Fail immediately | Bug in compiler or data |
| Output file cannot be read back | Fail immediately | Critical compilation error |
| Xray Core load test fails | Fail immediately | Incompatible format |
| Zero entries in output | Fail immediately | Data loss during compilation |

**Code Pattern:**
```python
def compile_geoip(normalized: NormalizedGeoIP,
                  output_path: Path) -> CompilationResult:
    try:
        # Compile
        write_protobuf(normalized, output_path)
        
        # Verify
        result = verify_output(output_path)
        
        if not result.protobuf_valid:
            raise CompilationError("Invalid protobuf output")
        
        if not result.xray_load_test_passed:
            raise CompilationError("Xray Core cannot load output")
        
        return result
        
    except Exception as e:
        # Clean up partial output
        if output_path.exists():
            output_path.unlink()
        raise CompilationError(f"Compilation failed: {e}")
```

#### Quality Gate

| Error | Strategy | Recovery |
|-------|----------|----------|
| Required gate fails | Block release, create issue | Manual review required |
| Warning gate fails | Allow release, flag in manifest | Notify maintainers |
| Gate configuration invalid | Fail immediately | Fix policy.yml |

**Code Pattern:**
```python
def check_quality_gates(compilation: CompilationResult,
                        validation: ValidationReport,
                        policy: PolicyConfig) -> GateResult:
    checks = []
    
    # Run all checks even if some fail (collect all issues)
    for gate in policy.quality_gates:
        try:
            check = evaluate_gate(gate, compilation, validation)
            checks.append(check)
        except Exception as e:
            checks.append(CheckResult(
                check_name=gate.name,
                passed=False,
                message=f"Gate evaluation error: {e}"
            ))
    
    failed = [c for c in checks if not c.passed]
    
    if policy.require_all_gates_pass and failed:
        return GateResult(
            overall_passed=False,
            checks=checks,
            recommendation="block"
        )
    
    return GateResult(overall_passed=True, checks=checks, ...)
```

### Error Recovery Procedures

**Build Failure:**
1. Log complete error context (stack trace, data sample, environment)
2. Create GitHub issue with error report
3. Preserve failed build artifacts for debugging
4. Notify maintainers via issue

**Partial Data Loss:**
1. If <5% entries skipped: warn and continue
2. If 5-20% entries skipped: warn and require manual review
3. If >20% entries skipped: fail build (likely format change)

**Validation Disagreement:**
1. Record disagreement in validation report
2. If within configured thresholds: proceed with warning
3. If exceeds thresholds: block release, request review
4. Never automatically merge conflicting data

**Compilation Success, Load Test Failure:**
1. This indicates format incompatibility
2. Fail build immediately
3. Flag compiler version and Xray Core version mismatch
4. Require toolchain version audit

### Logging and Observability

**Log Levels:**
- **DEBUG:** Detailed data processing steps
- **INFO:** Normal pipeline progress (fetch complete, normalization complete, etc.)
- **WARNING:** Skipped entries, partial validation, minor anomalies
- **ERROR:** Component failures, recoverable errors
- **CRITICAL:** Build failures, quality gate blocks, unrecoverable errors

**Structured Logging:**
```python
logger.info("geoip.normalize.complete", extra={
    "source": "db-ip",
    "input_ranges": 1234,
    "output_prefixes": 567,
    "skipped_entries": 3,
    "duration_seconds": 2.5
})
```

**Error Context:**
```python
try:
    normalize_geoip(data)
except NormalizationError as e:
    logger.error("geoip.normalize.failed", extra={
        "source": "db-ip",
        "error_type": type(e).__name__,
        "error_message": str(e),
        "data_snapshot": data.head().to_dict(),  # first few rows
        "traceback": traceback.format_exc()
    })
    raise
```

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| DB-IP format change | Pipeline break | Parse by column name, not position; fail-safe on unexpected format |
| Validator unavailable | Reduced confidence | Allow partial validation; flag in manifest |
| Upstream source deletion | Pipeline break | Cache sources; document alternatives |
| CIDR conversion bug | Incorrect routing | Extensive unit tests; validate no address expansion |
| Protobuf incompatibility | Client load failure | Integration tests with pinned Xray Core; client testing |
| Quality gate too strict | False positive blocks | Tune thresholds based on historical data |
| Quality gate too loose | Bad data released | Start conservative; relax incrementally with justification |

## Success Criteria

**Phase 1 Complete:**
- Repository structure created
- DB-IP fetcher and normalizer working
- Range-to-CIDR conversion tested
- Unit tests passing

**Phase 2 Complete:**
- Cross-validation logic working
- Validation report generated
- `geoip-jp.dat` compiles successfully
- Loads in Xray Core test

**Phase 3 Complete:**
- GeoSite sources integrated
- `geosite-jp.dat` compiles successfully
- Both categories (`jp`, `geo-jp`) present
- Loads in Xray Core test

**Phase 4 Complete:**
- GitHub Actions workflows functional
- First monthly update PR created
- First release published
- V2RayNG compatibility documented
- Exclave compatibility documented

**Project Success:**
- Monthly updates running reliably
- Validation reports show consistent quality
- Zero manual intervention needed for normal updates
- Users successfully importing and using artifacts
- Documentation complete and accurate

## References

- [DB-IP Lite Country](https://db-ip.com/db/download/ip-to-country-lite)
- [IP66 Geolocation Database](https://ip66.dev/)
- [MaxMind GeoLite2](https://dev.maxmind.com/geoip/geolite2-free-geolocation-data)
- [WP Statistics GeoLite2 Mirror](https://github.com/wp-statistics/GeoLite2-City)
- [V2Fly Domain List Community](https://github.com/v2fly/domain-list-community)
- [Team CloudChaser Domain DB](https://github.com/team-cloudchaser/domain-db)
- [Xray Core](https://github.com/XTLS/Xray-core)
- [V2RayNG](https://github.com/2dust/v2rayNG)
- [Exclave](https://github.com/dyhkwong/Exclave)

---

**Document Status:** Draft for review  
**Last Updated:** 2024-01-15  
**Next Steps:** Generate requirements.md and tasks.md from this design
