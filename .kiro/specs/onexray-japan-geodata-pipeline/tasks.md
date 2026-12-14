# Implementation Plan: OneXray Japan GeoData Pipeline

## Overview

This implementation plan breaks down the development into four phases over 8 weeks, with 92 discrete tasks organized hierarchically. Each task includes clear acceptance criteria, dependencies, and estimated effort.

**Implementation Strategy:** Design-first, incremental delivery, test-driven development

**Key Milestones:**
- **Week 2:** Phase 1 Complete - Repository foundation and GeoIP normalization
- **Week 4:** Phase 2 Complete - GeoIP production pipeline with cross-validation
- **Week 6:** Phase 3 Complete - GeoSite pipeline
- **Week 8:** Phase 4 Complete - CI/CD automation and first release

**Risk Mitigation:**
- Each phase delivers working, testable components
- Unit tests written alongside implementation
- Integration tests validate end-to-end flows
- Quality gates prevent bad releases

## Task Dependency Graph

### Wave-Based Execution

Tasks are organized into waves for parallel execution. All tasks in a wave can be executed concurrently once their dependencies are met.

```json
{
  "waves": [
    {
      "id": 0,
      "tasks": ["1.1.1", "1.1.3"],
      "description": "Foundation setup and legacy audit"
    },
    {
      "id": 1,
      "tasks": ["1.1.2", "1.2.1", "1.2.2", "1.2.3"],
      "description": "Python environment and configuration"
    },
    {
      "id": 2,
      "tasks": ["1.3.1", "1.4.1"],
      "description": "Data fetching and parsing"
    },
    {
      "id": 3,
      "tasks": ["1.3.2", "1.4.2"],
      "description": "Fetcher tests and filtering"
    },
    {
      "id": 4,
      "tasks": ["1.4.3"],
      "description": "CIDR conversion"
    },
    {
      "id": 5,
      "tasks": ["1.4.4"],
      "description": "Deduplication"
    },
    {
      "id": 6,
      "tasks": ["1.4.5", "1.4.6"],
      "description": "Phase 1 completion - normalization tests and integration"
    },
    {
      "id": 7,
      "tasks": ["2.1.1", "2.1.2", "2.2.1", "2.3.1", "2.3.4"],
      "description": "Phase 2 setup - validators and compiler selection"
    },
    {
      "id": 8,
      "tasks": ["2.1.3", "2.2.2", "2.3.2"],
      "description": "Validation logic and GeoIP compilation"
    },
    {
      "id": 9,
      "tasks": ["2.2.3", "2.3.3", "2.3.5"],
      "description": "Phase 2 testing"
    },
    {
      "id": 10,
      "tasks": ["2.3.6", "2.4.1"],
      "description": "Integration tests and quality gates"
    },
    {
      "id": 11,
      "tasks": ["2.4.2"],
      "description": "Quality gate tests - Phase 2 complete"
    },
    {
      "id": 12,
      "tasks": ["3.1.1", "3.1.2"],
      "description": "GeoSite source audit"
    },
    {
      "id": 13,
      "tasks": ["3.1.3", "3.2.1", "3.2.2", "3.4.1"],
      "description": "Domain rules documentation and fetching"
    },
    {
      "id": 14,
      "tasks": ["3.2.3", "3.3.1"],
      "description": "GeoSite fetch tests and parsing"
    },
    {
      "id": 15,
      "tasks": ["3.3.2"],
      "description": "Domain normalization"
    },
    {
      "id": 16,
      "tasks": ["3.3.3"],
      "description": "Domain deduplication"
    },
    {
      "id": 17,
      "tasks": ["3.3.4"],
      "description": "Category building"
    },
    {
      "id": 18,
      "tasks": ["3.3.5", "3.4.2"],
      "description": "GeoSite normalization tests and compilation"
    },
    {
      "id": 19,
      "tasks": ["3.4.3", "3.4.4"],
      "description": "GeoSite validation and load tests"
    },
    {
      "id": 20,
      "tasks": ["3.4.5"],
      "description": "Phase 3 complete - GeoSite integration tests"
    },
    {
      "id": 21,
      "tasks": ["4.1.1", "4.1.2", "4.2.1", "4.2.2"],
      "description": "Manifest, checksums, and CI workflows"
    },
    {
      "id": 22,
      "tasks": ["4.1.3", "4.2.3", "4.2.4"],
      "description": "PR and release automation"
    },
    {
      "id": 23,
      "tasks": ["4.2.5", "4.3.1", "4.3.2", "4.4.1", "4.4.2", "4.4.3", "4.4.4"],
      "description": "Workflow tests, client testing, and documentation"
    },
    {
      "id": 24,
      "tasks": ["4.3.3"],
      "description": "Update manifest with tested versions"
    },
    {
      "id": 25,
      "tasks": ["4.5.1"],
      "description": "Manual dry run"
    },
    {
      "id": 26,
      "tasks": ["4.5.2"],
      "description": "First automated update"
    },
    {
      "id": 27,
      "tasks": ["4.5.3"],
      "description": "Merge first PR"
    },
    {
      "id": 28,
      "tasks": ["4.5.4"],
      "description": "Create first release"
    },
    {
      "id": 29,
      "tasks": ["4.5.5"],
      "description": "Phase 4 complete - Verify client usage"
    },
    {
      "id": 30,
      "tasks": ["5.1.1", "5.1.2"],
      "description": "Post-release monitoring"
    },
    {
      "id": 31,
      "tasks": ["5.1.3", "5.1.4"],
      "description": "Tuning and documentation"
    }
  ]
}
```

### Dependency Visualization

```mermaid
graph TD
    %% Phase 1
    A[1.1.1 Repository Structure] --> B[1.1.2 Python Environment]
    A --> C[1.2.1 sources.yml]
    A --> D[1.2.2 policy.yml]
    A --> E[1.2.3 categories.yml]
    
    B --> F[1.3.1 DB-IP Fetcher]
    C --> F
    F --> G[1.3.2 Fetcher Tests]
    
    B --> H[1.4.1 CSV Parser]
    H --> I[1.4.2 JP Filter]
    I --> J[1.4.3 Range-to-CIDR]
    J --> K[1.4.4 Deduplicator]
    K --> L[1.4.5 Normalization Tests]
    H --> M[1.4.6 normalize_geoip.py]
    I --> M
    J --> M
    K --> M
    
    %% Phase 2
    B --> N[2.1.1 IP66 Parser]
    C --> N
    N --> O[2.1.3 Validator Tests]
    
    B --> P[2.1.2 GeoLite2 Parser]
    C --> P
    P --> O
    
    B --> Q[2.2.1 Coverage Calculator]
    Q --> R[2.2.2 Validation Report]
    D --> R
    R --> S[2.2.3 Validation Tests]
    
    T[2.3.1 Select GeoIP Compiler] --> U[2.3.2 Compiler Wrapper]
    M --> U
    U --> V[2.3.3 Protobuf Validator]
    
    C --> W[2.3.4 Setup Xray Core]
    U --> X[2.3.5 Xray Load Test]
    W --> X
    
    U --> Y[2.3.6 Integration Tests]
    V --> Y
    X --> Y
    
    D --> Z[2.4.1 Quality Gate Checker]
    R --> Z
    U --> Z
    Z --> AA[2.4.2 Gate Tests]
    
    %% Phase 3
    C --> AB[3.1.1 Audit V2Fly]
    C --> AC[3.1.2 Audit CloudChaser]
    AB --> AD[3.1.3 Document Rules]
    AC --> AD
    
    C --> AE[3.2.1 V2Fly Fetcher]
    E --> AE
    AB --> AE
    
    C --> AF[3.2.2 CloudChaser Fetcher]
    AC --> AF
    
    AE --> AG[3.2.3 GeoSite Fetch Tests]
    AF --> AG
    
    AD --> AH[3.3.1 Domain Parser]
    AH --> AI[3.3.2 Domain Normalizer]
    AI --> AJ[3.3.3 Deduplicator]
    AJ --> AK[3.3.4 Category Builder]
    AH --> AL[3.3.5 Normalization Tests]
    AI --> AL
    AJ --> AL
    AK --> AL
    
    AB --> AM[3.4.1 Select GeoSite Compiler]
    AM --> AN[3.4.2 Compiler Wrapper]
    AK --> AN
    AN --> AO[3.4.3 Protobuf Validator]
    
    AN --> AP[3.4.4 Xray GeoSite Test]
    W --> AP
    
    AN --> AQ[3.4.5 GeoSite Integration Tests]
    AO --> AQ
    AP --> AQ
    
    %% Phase 4
    C --> AR[4.1.1 Manifest Generator]
    R --> AR
    U --> AR
    AN --> AR
    AR --> AS[4.1.3 Manifest Tests]
    
    U --> AT[4.1.2 Checksum Generator]
    AN --> AT
    AT --> AS
    
    A --> AU[4.2.1 build-jp.yml]
    B --> AU
    
    B --> AV[4.2.2 validate-jp.yml]
    
    AR --> AW[4.2.3 PR Creation Logic]
    AU --> AW
    
    AR --> AX[4.2.4 release-jp.yml]
    AT --> AX
    AU --> AX
    
    AU --> AY[4.2.5 Test Workflows]
    AV --> AY
    AW --> AY
    AX --> AY
    
    U --> AZ[4.3.1 V2RayNG Test]
    AN --> AZ
    
    U --> BA[4.3.2 Exclave Test]
    AN --> BA
    
    AZ --> BB[4.3.3 Update Manifest Versions]
    BA --> BB
    C --> BB
    
    AY --> BC[4.5.1 Manual Dry Run]
    AZ --> BC
    BA --> BC
    
    BC --> BD[4.5.2 Trigger First Update]
    AU --> BD
    AW --> BD
    
    BD --> BE[4.5.3 Merge First PR]
    BE --> BF[4.5.4 Create First Release]
    AX --> BF
    
    BF --> BG[4.5.5 Verify Client Usage]
    AZ --> BG
    BA --> BG
    
    %% Post-release
    BG --> BH[5.1.2 Monitor Automated Update]
```

**Legend:**
- Rectangular nodes: Implementation tasks
- Arrows: Dependencies (predecessor → successor)
- Tasks in same wave can be parallelized

**Critical Path:** 1.1.1 → 1.1.2 → 1.4.x → 2.3.x → 2.4.1 → 4.1.1 → 4.2.x → 4.5.x (approx. 8 weeks)

## Tasks

## Phase 1: Foundation (Week 1-2)

### 1.1 Repository Setup

- [x] 1.1.1 Create repository structure directories
  - Create `.github/workflows/`, `config/jp/`, `data/jp/`, `scripts/jp/`, `tests/jp/`, `docs/`
  - Add `.gitignore` for `build/`, `dist/`, `*.pyc`, `.pytest_cache/`, etc.
  - Dependencies: None

- [x] 1.1.2 Initialize Python environment
  - Create `requirements.txt` with pinned dependencies (pandas, maxminddb, ipaddress, protobuf, pyyaml, pytest)
  - Create `requirements-dev.txt` for development tools (flake8/ruff, mypy, black)
  - Set up virtual environment
  - Dependencies: 1.1.1

- [x] 1.1.3 Document legacy .dat files
  - Inspect existing `geoip-cdn-jp-mm-ph.dat`, `geoip_jp-mm-ph.dat`, `geosites_jp-mm-ph.dat`
  - Document format, content, and purpose
  - Create decision: archive, keep, or replace
  - Create `docs/LEGACY_ASSETS.md`
  - Dependencies: None

### 1.2 Configuration Files

- [x] 1.2.1 Create sources.yml
  - Define DB-IP Lite Country IPv4 source (URL template, license, attribution)
  - Define IP66 validator source
  - Define GeoLite2-Country validator source (via WP Statistics)
  - Define V2Fly domain-list-community source
  - Define Team CloudChaser source
  - Pin compiler tool versions (placeholders for now)
  - Dependencies: 1.1.1

- [x] 1.2.2 Create policy.yml
  - Define quality gate thresholds (initial estimates: 80% coverage, 20% change limit)
  - Define validation requirements (require_at_least_one_validator: true)
  - Define gate enforcement rules
  - Dependencies: 1.1.1

- [x] 1.2.3 Create categories.yml
  - Define GeoSite category allowlist
  - Initial categories: `category-bank-jp`, `category-ntp-jp`
  - Document category approval process
  - Dependencies: 1.1.1

### 1.3 GeoIP Data Fetching

- [x] 1.3.1 Implement DB-IP fetcher (scripts/jp/fetch_geoip.py)
  - Download DB-IP Country IPv4 CSV from configured URL
  - Verify file integrity with SHA256 checksum
  - Record fetch metadata (timestamp, URL, file size, snapshot date)
  - Return FetchResult dataclass
  - Handle network errors with retry (3 attempts, exponential backoff)
  - Dependencies: 1.1.2, 1.2.1

- [x] 1.3.2 Write unit tests for DB-IP fetcher
  - Test successful download
  - Test checksum verification
  - Test retry on network failure
  - Test failure on checksum mismatch
  - Mock HTTP requests
  - Dependencies: 1.3.1

### 1.4 GeoIP Normalization

- [x] 1.4.1 Implement CSV parser
  - Parse DB-IP CSV with named columns (not positional)
  - Handle gzip compression
  - Validate required columns present (country_code, ip_range_start, ip_range_end)
  - Dependencies: 1.1.2

- [x] 1.4.2 Implement JP filter
  - Filter rows where country_code == "JP"
  - Log count of filtered vs total entries
  - Reject IPv6 entries with warning
  - Dependencies: 1.4.1

- [x] 1.4.3 Implement range-to-CIDR converter
  - Convert inclusive IP range (start, end) to minimal CIDR list
  - Use `ipaddress.summarize_address_range()`
  - Validate no address expansion beyond original range
  - Validate no address gaps within range
  - Sort CIDRs by network address
  - Dependencies: 1.1.2
  - **Status:** ✅ Complete (2024-01-15)
  - **Deliverables:**
    - `scripts/jp/cidr_converter.py` - Core module with conversion logic
    - `scripts/jp/demo_cidr_converter.py` - Demonstration script
    - `tests/jp/test_cidr_converter.py` - 37 unit tests (all passing)
    - `scripts/jp/CIDR_CONVERTER_README.md` - Comprehensive documentation
    - `scripts/jp/TASK_1.4.3_COMPLETION_SUMMARY.md` - Completion summary
  - **Validation:** All tests pass, real data processed successfully (8,910 ranges → 9,604 CIDRs)

- [x] 1.4.4 Implement duplicate eliminator
  - Remove duplicate CIDR blocks
  - Log duplicate count
  - Dependencies: 1.4.3
  - **Status:** ✅ Complete (implemented in 1.4.3)
  - **Note:** Duplicate elimination is integrated into `convert_ranges_to_cidrs()` function
  - **Features:**
    - Automatic duplicate detection during batch conversion
    - Preserves first occurrence, removes subsequent duplicates
    - Tracks `duplicates_removed` count in statistics
    - Real data: 22 duplicates removed from 9,626 total CIDRs
  - **Implementation:** See `cidr_converter.py` lines 303-311

- [x] 1.4.5 Write unit tests for normalization
  - Test country code filtering
  - Test IPv6 rejection
  - Test range-to-CIDR conversion accuracy
  - Test edge cases: single IP, full /8 block, boundary addresses
  - Test duplicate elimination
  - Use fixtures with known IP ranges
  - Dependencies: 1.4.1, 1.4.2, 1.4.3, 1.4.4
  - **Status:** ✅ Complete
  - **Implementation:** `tests/jp/test_normalization_pipeline.py`
  - **Test Count:** 36 tests, ALL PASSING
  - **Coverage:**
    - Country code filtering (4 tests)
    - IPv6 rejection (3 tests)
    - Range-to-CIDR accuracy (10 tests)
    - Duplicate elimination (4 tests)
    - Edge cases (7 tests)
    - Data integrity (4 tests)
    - Error recovery (2 tests)
    - Full pipeline integration (2 tests)

- [x] 1.4.6 Create normalize_geoip.py script
  - Integrate CSV parser, filter, converter, deduplicator
  - Output normalized CIDR list to build/jp/normalized/dbip-jp.txt
  - Return NormalizedGeoIP dataclass with provenance
  - Dependencies: 1.4.1, 1.4.2, 1.4.3, 1.4.4
  - **Status:** ✅ Complete
  - **Implementation:** `scripts/jp/normalize_geoip.py`
  - **Features:**
    - Complete pipeline integration (parse → filter → convert → save)
    - CLI interface with argparse
    - NormalizedGeoIP dataclass with provenance
    - Comprehensive error handling and logging
    - Progress tracking for each pipeline step
    - Statistics reporting (entries, CIDRs, duplicates)
    - Validation status tracking
  - **Test Results:**
    - Input: 4,844,623 entries
    - JP Filtered: 8,910 (0.18%)
    - CIDRs Generated: 9,604
    - Duplicates Removed: 22
    - Validation: PASSED ✅
    - Output: `build/jp/normalized/dbip-jp.txt`

## Phase 2: GeoIP Production (Week 3-4) - ⏸️ DEFERRED

**Status:** Deferred - Phase 1 complete and usable. Phase 2-4 to be implemented when needed.

**Reason:** 
- Phase 1 output (9,604 CIDRs) is production-ready
- Manual compilation to .dat format is straightforward (see USAGE.md)
- Validator optimization requires significant effort (MMDB iteration too slow)
- Automation provides diminishing returns for current use case

**To Resume:** See tasks below when ready to automate compilation and validation.

### 2.1 Validator Integration

- [⏸️] 2.1.1 Implement IP66 fetcher and parser
  - Download IP66 MMDB
  - Use maxminddb library to read MMDB
  - Extract JP-classified IP ranges
  - Normalize to CIDR format
  - Dependencies: 1.1.2, 1.2.1

- [~] 2.1.2 Implement GeoLite2 fetcher and parser
  - Download GeoLite2-Country MMDB from WP Statistics
  - Use maxminddb library to read MMDB
  - Extract JP-classified IP ranges
  - Normalize to CIDR format
  - Dependencies: 1.1.2, 1.2.1

- [~] 2.1.3 Write unit tests for validators
  - Test MMDB parsing
  - Test JP extraction
  - Test normalization to CIDR
  - Use sample MMDB fixtures
  - Dependencies: 2.1.1, 2.1.2

### 2.2 Cross-Validation Logic

- [~] 2.2.1 Implement coverage calculator (scripts/jp/validate_geoip.py)
  - Calculate intersection of DB-IP and validator prefix sets
  - Calculate coverage percentage (intersection / dbip_total)
  - Identify DB-IP-only ranges
  - Identify validator-only ranges
  - Use efficient IP set operations (consider py-radix or netaddr)
  - Dependencies: 1.1.2

- [~] 2.2.2 Implement validation report generator
  - Create ValidationReport dataclass
  - Include metrics for each validator (coverage %, counts)
  - Generate recommendation (pass/review/fail) based on policy.yml thresholds
  - Output JSON report to build/jp/reports/validation_report.json
  - Dependencies: 2.2.1, 1.2.2

- [~] 2.2.3 Write unit tests for validation
  - Test coverage calculation with known prefix sets
  - Test difference identification
  - Test recommendation logic against various coverage scenarios
  - Dependencies: 2.2.1, 2.2.2

### 2.3 GeoIP Compilation

- [~] 2.3.1 Research and select GeoIP compiler
  - Evaluate v2fly/geoip tool
  - Test input/output format compatibility
  - Pin specific version/commit
  - Document compiler setup
  - Dependencies: None

- [~] 2.3.2 Implement GeoIP compiler wrapper (scripts/jp/compile_geoip.py)
  - Read normalized CIDR list from build/jp/normalized/dbip-jp.txt
  - Invoke compiler tool to generate protobuf
  - Output to build/jp/staging/geoip-jp.dat
  - Return CompilationResult with checksum and stats
  - Dependencies: 2.3.1, 1.4.6

- [~] 2.3.3 Implement protobuf validator
  - Read compiled .dat file back
  - Verify protobuf structure valid
  - Verify country code == "JP"
  - Verify all entries are IPv4 (no IPv6)
  - Verify entry count matches expected
  - Dependencies: 2.3.2

- [~] 2.3.4 Set up Xray Core for integration testing
  - Download and pin specific Xray Core version
  - Create test configuration referencing external geodata
  - Document Xray Core version in sources.yml
  - Dependencies: 1.2.1

- [~] 2.3.5 Implement Xray Core load test
  - Write test script to load geoip-jp.dat in Xray Core
  - Verify no load errors
  - Test IP matching against known JP IPs
  - Test non-JP IPs not matched
  - Dependencies: 2.3.2, 2.3.4

- [~] 2.3.6 Write integration tests for GeoIP pipeline
  - Test end-to-end: fetch → normalize → validate → compile
  - Use cached/fixture data to avoid network dependency in CI
  - Verify artifact checksum stability
  - Verify quality gates enforced correctly
  - Dependencies: 2.3.2, 2.3.3, 2.3.5

### 2.4 Quality Gates

- [~] 2.4.1 Implement quality gate checker (scripts/jp/check_quality_gates.py)
  - Read policy.yml thresholds
  - Evaluate compilation result against gates
  - Evaluate validation report against gates
  - Return GateResult with pass/fail per gate
  - Dependencies: 1.2.2, 2.2.2, 2.3.2

- [~] 2.4.2 Write unit tests for quality gates
  - Test gate evaluation with various scenarios
  - Test pass conditions
  - Test fail conditions
  - Test warning conditions
  - Dependencies: 2.4.1

## Phase 3: GeoSite (Week 5-6)

### 3.1 GeoSite Source Audit

- [~] 3.1.1 Audit V2Fly categories
  - Review V2Fly domain-list-community repository
  - Verify `category-bank-jp` and `category-ntp-jp` exist
  - Examine domain rule format and semantics
  - Pin commit SHA in sources.yml
  - Dependencies: 1.2.1

- [~] 3.1.2 Audit Team CloudChaser source/geo-jp
  - Review Team CloudChaser domain-db repository
  - Verify `source/geo-jp` file exists and format
  - Review license terms for data sources
  - Pin commit SHA in sources.yml
  - Dependencies: 1.2.1

- [~] 3.1.3 Document domain rule formats
  - Document `domain:`, `full:`, `keyword:`, `regexp:` semantics
  - Document `include:` directive behavior
  - Create `docs/DOMAIN_RULES.md`
  - Dependencies: 3.1.1, 3.1.2

### 3.2 GeoSite Fetching

- [~] 3.2.1 Implement V2Fly category fetcher (scripts/jp/fetch_geosite.py)
  - Fetch allowlisted categories from V2Fly repository
  - Download category files from pinned commit
  - Verify file integrity
  - Record provenance (commit SHA, fetch timestamp)
  - Dependencies: 1.2.1, 1.2.3, 3.1.1

- [~] 3.2.2 Implement CloudChaser geo-jp fetcher
  - Fetch `source/geo-jp` from pinned commit
  - Verify file integrity
  - Record provenance
  - Dependencies: 1.2.1, 3.1.2

- [~] 3.2.3 Write unit tests for GeoSite fetching
  - Test category download
  - Test commit SHA pinning
  - Test fetch error handling
  - Dependencies: 3.2.1, 3.2.2

### 3.3 GeoSite Normalization

- [~] 3.3.1 Implement domain rule parser
  - Parse V2Fly domain-list format
  - Handle comments and whitespace
  - Preserve rule types (domain, full, keyword, regexp)
  - Handle `include:` directives
  - Dependencies: 3.1.3

- [~] 3.3.2 Implement domain normalizer
  - Normalize domains: lowercase, strip trailing dots (where safe)
  - Preserve regexp and keyword rules unchanged
  - Validate domain format per rule type
  - Dependencies: 3.3.1

- [~] 3.3.3 Implement domain deduplicator
  - Remove duplicates within each category
  - Deduplicate by (rule_type, normalized_value) pair
  - Log duplicate counts
  - Dependencies: 3.3.2

- [~] 3.3.4 Create GeoSite category builder
  - Build `jp` category from V2Fly sources
  - Build `geo-jp` category from CloudChaser source
  - Ensure categories remain separate
  - Output normalized categories to build/jp/normalized/
  - Dependencies: 3.3.1, 3.3.2, 3.3.3

- [~] 3.3.5 Write unit tests for GeoSite normalization
  - Test rule parsing with various formats
  - Test normalization preserves rule types
  - Test deduplication
  - Test category separation
  - Use domain fixtures
  - Dependencies: 3.3.1, 3.3.2, 3.3.3, 3.3.4

### 3.4 GeoSite Compilation

- [~] 3.4.1 Research and select GeoSite compiler
  - Evaluate V2Fly domain-list-community builder
  - Test input/output format compatibility
  - Pin specific version/commit
  - Document builder setup
  - Dependencies: 3.1.1

- [~] 3.4.2 Implement GeoSite compiler wrapper (scripts/jp/compile_geosite.py)
  - Read normalized category data
  - Invoke compiler tool to generate protobuf
  - Output to build/jp/staging/geosite-jp.dat
  - Return CompilationResult with checksum and stats
  - Dependencies: 3.4.1, 3.3.4

- [~] 3.4.3 Implement GeoSite protobuf validator
  - Read compiled .dat file back
  - Verify protobuf structure valid
  - Verify categories `jp` and `geo-jp` present
  - Verify domain rule counts match expected
  - Dependencies: 3.4.2

- [~] 3.4.4 Implement Xray Core GeoSite load test
  - Load geosite-jp.dat in Xray Core
  - Verify no load errors
  - Test domain matching for `geosite:jp` and `geosite:geo-jp`
  - Test external reference syntax `ext:geosite-jp.dat:jp`
  - Dependencies: 3.4.2, 2.3.4

- [~] 3.4.5 Write integration tests for GeoSite pipeline
  - Test end-to-end: fetch → normalize → compile
  - Use cached/fixture data
  - Verify artifact checksum stability
  - Verify category integrity
  - Dependencies: 3.4.2, 3.4.3, 3.4.4

## Phase 4: CI/CD and Distribution (Week 7-8)

### 4.1 Manifest and Checksums

- [~] 4.1.1 Implement manifest generator (scripts/jp/generate_manifest.py)
  - Create manifest.json with project metadata
  - Include source provenance (URLs, checksums, dates, commits)
  - Include artifact metadata (checksums, stats, counts)
  - Include validation summary
  - Include toolchain versions
  - Include client usage examples
  - Output to dist/jp/manifest.json
  - Dependencies: 1.2.1, 2.2.2, 2.3.2, 3.4.2

- [~] 4.1.2 Implement checksum generator
  - Calculate SHA256 for geoip-jp.dat
  - Calculate SHA256 for geosite-jp.dat
  - Generate SHA256SUMS file
  - Dependencies: 2.3.2, 3.4.2

- [~] 4.1.3 Write unit tests for manifest generation
  - Test manifest structure
  - Test checksum calculation
  - Test manifest completeness
  - Dependencies: 4.1.1, 4.1.2

### 4.2 GitHub Actions Workflows

- [~] 4.2.1 Create build-jp.yml workflow
  - Trigger: monthly schedule (cron: first Monday), workflow_dispatch
  - Steps: checkout, setup Python, install deps, fetch, normalize, validate, compile, quality gates
  - Artifacts: upload build/ directory contents
  - Cache: pip dependencies
  - Permissions: minimal (contents: read)
  - Dependencies: 1.1.1, 1.1.2

- [~] 4.2.2 Create validate-jp.yml workflow
  - Trigger: pull_request, push to main
  - Steps: run unit tests, run integration tests, lint, type check
  - Report: test coverage, lint results
  - Dependencies: 1.1.2

- [~] 4.2.3 Implement PR creation logic
  - Detect changes (compare checksums vs previous release)
  - Create branch `update/jp-geodata-YYYY-MM`
  - Commit validation report and manifest
  - Create PR with summary:
    - Source snapshot dates
    - Prefix/domain count changes
    - Validation metrics
    - Quality gate results
  - Skip if no changes detected
  - Dependencies: 4.1.1, 4.2.1

- [~] 4.2.4 Create release-jp.yml workflow
  - Trigger: push to main (after PR merge), workflow_dispatch
  - Steps: run full build, verify quality gates, create GitHub Release
  - Release tag: `vYYYY.MM`
  - Upload artifacts: geoip-jp.dat, geosite-jp.dat, manifest.json, SHA256SUMS
  - Release notes: source dates, change summary, attribution
  - Dependencies: 4.1.1, 4.1.2, 4.2.1

- [~] 4.2.5 Test workflows locally
  - Use act or similar tool to test workflow steps
  - Verify workflow YAML syntax
  - Test trigger conditions
  - Dependencies: 4.2.1, 4.2.2, 4.2.3, 4.2.4

### 4.3 Client Compatibility Testing

- [~] 4.3.1 Test V2RayNG compatibility
  - Identify target V2RayNG version for testing
  - Install V2RayNG on Android device/emulator
  - Copy geoip-jp.dat and geosite-jp.dat to V2RayNG assets directory
  - Configure routing rule with `ext:geoip-jp.dat:jp`
  - Test with known JP IP address
  - Verify routing decision correct
  - Document app version, Xray Core version, test date, results
  - Create `docs/V2RAYNG_GUIDE.md`
  - Dependencies: 2.3.2, 3.4.2

- [~] 4.3.2 Test Exclave compatibility
  - Identify target Exclave version for testing
  - Install Exclave on Android device/emulator
  - Import geoip-jp.dat and geosite-jp.dat via asset manager
  - Configure routing rule with `ext:geoip-jp.dat:jp`
  - Test with known JP IP address
  - Verify routing decision correct
  - Document app version, Xray Core version, test date, results
  - Create `docs/EXCLAVE_GUIDE.md`
  - Dependencies: 2.3.2, 3.4.2

- [~] 4.3.3 Update manifest with tested versions
  - Record V2RayNG version tested
  - Record Exclave version tested
  - Record Xray Core versions used by each client
  - Update sources.yml with tested versions
  - Dependencies: 4.3.1, 4.3.2, 1.2.1

### 4.4 Documentation

- [~] 4.4.1 Write README.md
  - Project overview and purpose
  - Scope: JP only, IPv4 only, .dat only
  - Target clients: V2RayNG and Exclave
  - Quick start: download artifacts, installation links
  - Links to detailed guides
  - Attribution to data sources
  - License information
  - Dependencies: None

- [~] 4.4.2 Write SOURCES.md
  - Document all data sources with URLs
  - Document licenses and attribution requirements
  - Document update schedules
  - Document pinned versions/commits
  - Dependencies: 1.2.1

- [~] 4.4.3 Write VALIDATION.md
  - Explain cross-validation methodology
  - Explain why validators don't modify production data
  - Document quality gate thresholds
  - Explain validation report format
  - Dependencies: 2.2.2, 2.4.1

- [~] 4.4.4 Write CONTRIBUTING.md
  - Explain PR process
  - Explain how to propose new GeoSite categories
  - Explain how to report issues
  - Explain how to test locally
  - Code style guidelines
  - Dependencies: None

### 4.5 First Release

- [~] 4.5.1 Execute manual dry run
  - Run full pipeline locally with real data
  - Verify all steps complete successfully
  - Verify artifacts generated correctly
  - Verify quality gates pass
  - Fix any issues discovered
  - Dependencies: 4.2.1, 4.3.1, 4.3.2

- [~] 4.5.2 Trigger first monthly update workflow
  - Use workflow_dispatch to manually trigger
  - Monitor workflow execution
  - Review validation report
  - Review generated PR
  - Dependencies: 4.2.1, 4.2.3, 4.5.1

- [~] 4.5.3 Review and merge first update PR
  - Review validation metrics
  - Review change summary
  - Verify manifest complete
  - Verify checksums correct
  - Merge PR after approval
  - Dependencies: 4.5.2

- [~] 4.5.4 Create first GitHub Release
  - Workflow triggers release-jp.yml on merge
  - Verify release created with tag vYYYY.MM
  - Verify all artifacts uploaded
  - Verify release notes complete
  - Verify attribution present
  - Test download links
  - Dependencies: 4.5.3, 4.2.4

- [~] 4.5.5 Verify client usage
  - Download artifacts from release
  - Re-test on V2RayNG with release artifacts
  - Re-test on Exclave with release artifacts
  - Update documentation if needed
  - Dependencies: 4.5.4, 4.3.1, 4.3.2

## Post-Release Tasks

### 5.1 Monitoring and Maintenance

- [~] 5.1.1 Set up issue templates
  - Bug report template
  - Feature request template
  - Data quality issue template
  - Dependencies: None

- [~] 5.1.2 Monitor first monthly automated update
  - Wait for scheduled workflow to trigger
  - Verify automatic PR creation
  - Review validation results
  - Merge PR if quality gates pass
  - Verify release created automatically
  - Dependencies: 4.2.1, 4.2.3, 4.2.4

- [~] 5.1.3 Tune quality gate thresholds
  - After 2-3 releases, review validation metrics
  - Analyze historical validator coverage
  - Analyze historical prefix/domain count changes
  - Adjust thresholds in policy.yml if needed
  - Document rationale for threshold changes
  - Dependencies: 1.2.2, 4.5.4

- [~] 5.1.4 Document operational runbook
  - How to handle workflow failures
  - How to handle quality gate failures
  - How to perform emergency releases
  - How to update source URLs
  - How to update tool versions
  - Create `docs/OPERATIONS.md`
  - Dependencies: 4.5.4

## Task Dependencies Summary

```
Phase 1 (Foundation)
1.1.1 → 1.1.2, 1.2.x, 1.3.1
1.2.1 → 1.3.1, 2.1.1, 2.1.2, 2.3.4, 3.1.1, 3.1.2, 3.2.1, 3.2.2
1.3.1 → 1.3.2, 1.4.1
1.4.x → 1.4.6 → 2.3.2

Phase 2 (GeoIP)
2.1.x → 2.2.1
2.2.1 → 2.2.2 → 2.2.3, 2.4.1
2.3.1 → 2.3.2 → 2.3.3, 2.3.5 → 2.3.6
2.4.1 → 2.4.2

Phase 3 (GeoSite)
3.1.x → 3.2.x, 3.3.x, 3.4.1
3.3.x → 3.4.2 → 3.4.3, 3.4.4 → 3.4.5

Phase 4 (CI/CD)
4.1.1 → 4.1.3, 4.2.3, 4.2.4
4.2.1 → 4.2.3, 4.5.2
4.3.x → 4.5.1
4.5.x → 5.1.x
```

## Notes

- Tasks marked with ⚠️ require manual testing or external resource access
- Tasks marked with 🔒 are blocked until dependency tasks complete
- Task estimates assume one developer working part-time (~20 hours/week)
- Adjust timeline if working full-time or with multiple contributors
- Some tasks can be parallelized within phases (e.g., unit tests can be written alongside implementation)

---

**Document Version:** 1.0  
**Status:** Ready for implementation  
**Last Updated:** 2024-01-15  
**Total Tasks:** 92  
**Estimated Duration:** 8 weeks (160 hours)
