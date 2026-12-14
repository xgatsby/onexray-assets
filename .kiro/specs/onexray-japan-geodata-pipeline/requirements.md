# Requirements Document

## Introduction

### Purpose

This document specifies the functional and non-functional requirements for the OneXray Japan GeoData Pipeline, an automated system to generate Japan-specific GeoIP and GeoSite databases in Xray/V2Ray `.dat` format for proxy routing in V2RayNG and Exclave clients.

### Scope

The pipeline processes IP geolocation data and domain categorization data from multiple sources to produce:
- `geoip-jp.dat` - IPv4 ranges classified as Japan
- `geosite-jp.dat` - Japanese service domains in two categories (`jp` and `geo-jp`)

**In Scope:**
- Japan (JP) country only
- IPv4 addresses only
- Xray/V2Ray `.dat` format only
- V2RayNG and Exclave clients only
- Monthly automated updates
- Cross-validation without data fusion

**Out of Scope:**
- Multi-country databases
- IPv6 support
- MMDB, SRS, or CSV formats
- Other proxy clients (NekoBox, sing-box, etc.)
- City-level routing
- Real-time updates

### Stakeholders

| Role | Name/Group | Responsibility |
|------|------------|----------------|
| Repository Owner | xgatsby | Project direction, PR approval, releases |
| End Users | V2RayNG/Exclave users | Using artifacts for Japan routing |
| Data Providers | DB-IP, IP66, MaxMind, V2Fly, CloudChaser | Upstream data sources |
| Maintainers | Contributors | Pipeline development, bug fixes, reviews |

### Related Documents

- **design.md** - Technical architecture and implementation details
- **tasks.md** - Implementation task breakdown (to be generated)

## Glossary

| Term | Definition |
|------|------------|
| **GeoIP** | IP address to geographic location mapping database |
| **GeoSite** | Domain name to category mapping database |
| **.dat** | Binary protobuf format used by Xray/V2Ray for geodata |
| **CIDR** | Classless Inter-Domain Routing notation (e.g., 1.0.0.0/24) |
| **Cross-validation** | Comparing production data against independent sources for confidence |
| **Data fusion** | Merging data from multiple sources (NOT used in this project) |
| **Quality gate** | Automated check that must pass before release |
| **Protobuf** | Protocol Buffers, binary serialization format |
| **JP** | ISO 3166-1 alpha-2 country code for Japan |
| **Validator** | Independent data source used to verify production data |
| **External geodata** | Custom geodata files referenced via `ext:file:tag` syntax |
| **Provenance** | Traceability of data to original sources |

## Requirements

### Functional Requirements

### FR-1: GeoIP Database Generation

**FR-1.1: Primary Data Source**
The system SHALL fetch DB-IP Lite Country IPv4 dataset as the primary source for Japan IP ranges.

**Acceptance Criteria:**
- AC-1.1.1: System downloads DB-IP Country CSV from official URL
- AC-1.1.2: System verifies file integrity using SHA256 checksum
- AC-1.1.3: System records snapshot date, URL, and download timestamp
- AC-1.1.4: Download fails if checksum mismatch detected

**FR-1.2: IP Range Filtering**
The system SHALL filter IP ranges to include only entries with country code "JP".

**Acceptance Criteria:**
- AC-1.2.1: Only rows where `country_code = "JP"` are included
- AC-1.2.2: All non-JP entries are excluded
- AC-1.2.3: System logs count of filtered entries

**FR-1.3: IPv4 Exclusivity**
The system SHALL process only IPv4 addresses and reject any IPv6 entries.

**Acceptance Criteria:**
- AC-1.3.1: All IP addresses in output are IPv4 format
- AC-1.3.2: IPv6 entries are skipped with warning logged
- AC-1.3.3: Output validation confirms no IPv6 addresses present

**FR-1.4: Range to CIDR Conversion**
The system SHALL convert inclusive IP ranges (start_ip, end_ip) to minimal CIDR block representation.

**Acceptance Criteria:**
- AC-1.4.1: Conversion produces minimal set of CIDR blocks covering exact range
- AC-1.4.2: No address expansion beyond original range boundaries
- AC-1.4.3: No address gaps within original range
- AC-1.4.4: All CIDR blocks are valid IPv4 CIDR notation

**FR-1.5: Duplicate Elimination**
The system SHALL remove duplicate CIDR blocks from the output.

**Acceptance Criteria:**
- AC-1.5.1: No duplicate CIDR blocks in final prefix list
- AC-1.5.2: Duplicates detected and logged
- AC-1.5.3: Original entry count vs deduplicated count reported

**FR-1.6: GeoIP Compilation**
The system SHALL compile normalized CIDR list into Xray/V2Ray GeoIP `.dat` format.

**Acceptance Criteria:**
- AC-1.6.1: Output file is valid Xray/V2Ray GeoIP protobuf
- AC-1.6.2: File contains country code "JP"
- AC-1.6.3: All entries are IPv4 type
- AC-1.6.4: Compiled file can be parsed back successfully
- AC-1.6.5: Output file named `geoip-jp.dat`

### FR-2: Cross-Validation

**FR-2.1: IP66 Validation**
The system SHALL validate DB-IP results against IP66 geolocation database.

**Acceptance Criteria:**
- AC-2.1.1: System fetches IP66 MMDB file
- AC-2.1.2: System extracts JP-classified ranges from IP66
- AC-2.1.3: System calculates coverage percentage between DB-IP and IP66
- AC-2.1.4: Differences (DB-IP only, IP66 only) are reported

**FR-2.2: GeoLite2 Validation**
The system SHALL validate DB-IP results against GeoLite2-Country database.

**Acceptance Criteria:**
- AC-2.2.1: System fetches GeoLite2-Country MMDB from WP Statistics
- AC-2.2.2: System extracts JP-classified ranges from GeoLite2
- AC-2.2.3: System calculates coverage percentage between DB-IP and GeoLite2
- AC-2.2.4: Differences are reported

**FR-2.3: Validation Report Generation**
The system SHALL generate a validation report comparing production data against validators.

**Acceptance Criteria:**
- AC-2.3.1: Report includes coverage metrics for each validator
- AC-2.3.2: Report identifies DB-IP-only ranges
- AC-2.3.3: Report identifies validator-only ranges
- AC-2.3.4: Report includes recommendation (pass/review/fail)
- AC-2.3.5: Report saved as JSON in build artifacts

**FR-2.4: Validation Non-Modification**
The system SHALL NOT modify production data based on validator results.

**Acceptance Criteria:**
- AC-2.4.1: Validator data never merged into production output
- AC-2.4.2: Production output derived solely from DB-IP source
- AC-2.4.3: Validators only provide confidence signals

### FR-3: GeoSite Database Generation

**FR-3.1: Domain Source Integration**
The system SHALL integrate domain rules from approved sources.

**Acceptance Criteria:**
- AC-3.1.1: System fetches V2Fly domain-list-community categories from allowlist
- AC-3.1.2: System fetches Team CloudChaser `source/geo-jp` file
- AC-3.1.3: Commits/versions of sources are pinned and recorded
- AC-3.1.4: Only allowlisted categories are processed

**FR-3.2: Category jp Generation**
The system SHALL generate category `jp` containing Japanese service domains.

**Acceptance Criteria:**
- AC-3.2.1: Initial sources include V2Fly `category-bank-jp` and `category-ntp-jp`
- AC-3.2.2: Domain rules preserve original type (domain, full, keyword, regexp)
- AC-3.2.3: Duplicates are removed within category
- AC-3.2.4: Category contains at least 1 domain rule

**FR-3.3: Category geo-jp Generation**
The system SHALL generate category `geo-jp` containing geo-restricted Japanese services.

**Acceptance Criteria:**
- AC-3.3.1: Source is Team CloudChaser `source/geo-jp` file
- AC-3.3.2: Domain rules preserve original type
- AC-3.3.3: Duplicates are removed within category
- AC-3.3.4: Category contains at least 1 domain rule

**FR-3.4: Category Separation**
The system SHALL maintain `jp` and `geo-jp` as separate, non-overlapping categories.

**Acceptance Criteria:**
- AC-3.4.1: Both categories present in output file
- AC-3.4.2: Categories have distinct semantic meanings
- AC-3.4.3: Sources for each category are traceable

**FR-3.5: GeoSite Compilation**
The system SHALL compile domain rules into Xray/V2Ray GeoSite `.dat` format.

**Acceptance Criteria:**
- AC-3.5.1: Output file is valid Xray/V2Ray GeoSite protobuf
- AC-3.5.2: File contains both categories: `jp` and `geo-jp`
- AC-3.5.3: All domain rules are valid format
- AC-3.5.4: Compiled file can be parsed back successfully
- AC-3.5.5: Output file named `geosite-jp.dat`

### FR-4: Quality Gates

**FR-4.1: Quality Gate Evaluation**
The system SHALL evaluate all quality gates before allowing release.

**Acceptance Criteria:**
- AC-4.1.1: All gates defined in policy.yml are evaluated
- AC-4.1.2: Pass/fail status recorded for each gate
- AC-4.1.3: Failed gates block release
- AC-4.1.4: Warning gates flag issues but allow release

**FR-4.2: GeoIP Quality Gates**
The system SHALL enforce quality gates for GeoIP artifacts.

**Acceptance Criteria:**
- AC-4.2.1: Validator coverage meets minimum thresholds
- AC-4.2.2: Prefix count is non-zero
- AC-4.2.3: Prefix count change vs previous release within acceptable range
- AC-4.2.4: Protobuf validation passes
- AC-4.2.5: Xray Core load test passes
- AC-4.2.6: No IPv6 addresses in output

**FR-4.3: GeoSite Quality Gates**
The system SHALL enforce quality gates for GeoSite artifacts.

**Acceptance Criteria:**
- AC-4.3.1: Both required categories (`jp`, `geo-jp`) present
- AC-4.3.2: Minimum domain count per category met
- AC-4.3.3: Domain count change vs previous release within acceptable range
- AC-4.3.4: Protobuf validation passes
- AC-4.3.5: Xray Core load test passes

### FR-5: Artifact Distribution

**FR-5.1: Manifest Generation**
The system SHALL generate a manifest.json file for each release.

**Acceptance Criteria:**
- AC-5.1.1: Manifest includes project version (YYYY.MM format)
- AC-5.1.2: Manifest includes source URLs, checksums, snapshot dates
- AC-5.1.3: Manifest includes artifact checksums and statistics
- AC-5.1.4: Manifest includes validation summary
- AC-5.1.5: Manifest includes toolchain versions
- AC-5.1.6: Manifest includes client usage examples

**FR-5.2: Checksum Generation**
The system SHALL generate SHA256 checksums for all artifacts.

**Acceptance Criteria:**
- AC-5.2.1: SHA256SUMS file contains checksums for `geoip-jp.dat`
- AC-5.2.2: SHA256SUMS file contains checksums for `geosite-jp.dat`
- AC-5.2.3: Checksums are verifiable

**FR-5.3: GitHub Release Creation**
The system SHALL publish artifacts via GitHub Releases.

**Acceptance Criteria:**
- AC-5.3.1: Release created with version tag `vYYYY.MM`
- AC-5.3.2: Release includes `geoip-jp.dat`
- AC-5.3.3: Release includes `geosite-jp.dat`
- AC-5.3.4: Release includes `manifest.json`
- AC-5.3.5: Release includes `SHA256SUMS`
- AC-5.3.6: Release notes include source dates and change summary

### FR-6: Automated Updates

**FR-6.1: Monthly Update Schedule**
The system SHALL execute automated update workflow monthly.

**Acceptance Criteria:**
- AC-6.1.1: Workflow triggers on first Monday of each month
- AC-6.1.2: Workflow can be manually triggered via workflow_dispatch
- AC-6.1.3: Failed workflows create GitHub issue

**FR-6.2: Pull Request Creation**
The system SHALL create Pull Request for review when updates detected.

**Acceptance Criteria:**
- AC-6.2.1: PR created when source data changes
- AC-6.2.2: PR title indicates update month (YYYY-MM)
- AC-6.2.3: PR description includes validation report summary
- AC-6.2.4: PR description includes change statistics
- AC-6.2.5: No PR created if no changes detected

**FR-6.3: Change Detection**
The system SHALL detect changes between current and previous release.

**Acceptance Criteria:**
- AC-6.3.1: System compares prefix counts
- AC-6.3.2: System compares domain counts
- AC-6.3.3: System compares artifact checksums
- AC-6.3.4: System skips release if no changes detected

### FR-7: Reproducibility

**FR-7.1: Deterministic Builds**
The system SHALL produce identical output given identical input and toolchain.

**Acceptance Criteria:**
- AC-7.1.1: Same input data produces same output checksum
- AC-7.1.2: Same toolchain version produces consistent results
- AC-7.1.3: Build timestamp excluded from checksum calculation

**FR-7.2: Version Pinning**
The system SHALL pin all tool and source versions.

**Acceptance Criteria:**
- AC-7.2.1: GeoIP compiler version pinned in config
- AC-7.2.2: GeoSite compiler version pinned in config
- AC-7.2.3: Xray Core test version pinned in config
- AC-7.2.4: Source commits/snapshots recorded in manifest

**FR-7.3: Provenance Tracking**
The system SHALL track provenance of all data and artifacts.

**Acceptance Criteria:**
- AC-7.3.1: Source URLs recorded
- AC-7.3.2: Source checksums recorded
- AC-7.3.3: Source fetch timestamps recorded
- AC-7.3.4: Git commit of pipeline code recorded
- AC-7.3.5: All metadata stored in manifest

## Non-Functional Requirements

### NFR-1: Performance

**NFR-1.1: Pipeline Execution Time**
The complete pipeline SHALL complete within 30 minutes under normal conditions.

**Acceptance Criteria:**
- AC-NFR-1.1.1: Fetch phase completes in < 5 minutes
- AC-NFR-1.1.2: Normalization phase completes in < 5 minutes
- AC-NFR-1.1.3: Validation phase completes in < 5 minutes
- AC-NFR-1.1.4: Compilation phase completes in < 5 minutes
- AC-NFR-1.1.5: Quality gate phase completes in < 2 minutes
- AC-NFR-1.1.6: Release phase completes in < 8 minutes

**NFR-1.2: Artifact Size**
Artifact files SHALL be optimized for client distribution.

**Acceptance Criteria:**
- AC-NFR-1.2.1: `geoip-jp.dat` file size < 10 MB
- AC-NFR-1.2.2: `geosite-jp.dat` file size < 5 MB
- AC-NFR-1.2.3: Total release package < 15 MB

### NFR-2: Reliability

**NFR-2.1: Error Recovery**
The system SHALL handle transient failures gracefully.

**Acceptance Criteria:**
- AC-NFR-2.1.1: Network errors retried up to 3 times with exponential backoff
- AC-NFR-2.1.2: Partial data loss < 5% allows continuation with warning
- AC-NFR-2.1.3: Critical failures stop pipeline and create issue

**NFR-2.2: Data Integrity**
The system SHALL ensure data integrity throughout pipeline.

**Acceptance Criteria:**
- AC-NFR-2.2.1: All downloads verified with checksums
- AC-NFR-2.2.2: All artifacts verified with checksums
- AC-NFR-2.2.3: Protobuf validity checked before release
- AC-NFR-2.2.4: Round-trip read test for all compiled artifacts

**NFR-2.3: Availability**
The pipeline SHALL have high availability during scheduled runs.

**Acceptance Criteria:**
- AC-NFR-2.3.1: Pipeline success rate > 95% over 6 months
- AC-NFR-2.3.2: Upstream source failures handled gracefully
- AC-NFR-2.3.3: Validator unavailability does not block release (if policy allows)

### NFR-3: Maintainability

**NFR-3.1: Code Quality**
The codebase SHALL follow Python best practices.

**Acceptance Criteria:**
- AC-NFR-3.1.1: Code passes linting (flake8 or ruff)
- AC-NFR-3.1.2: Type hints provided for all functions
- AC-NFR-3.1.3: Docstrings provided for all public functions
- AC-NFR-3.1.4: Unit test coverage > 80%

**NFR-3.2: Configuration Management**
Configuration SHALL be externalized and version controlled.

**Acceptance Criteria:**
- AC-NFR-3.2.1: All sources defined in `sources.yml`
- AC-NFR-3.2.2: All thresholds defined in `policy.yml`
- AC-NFR-3.2.3: Configuration changes via Pull Request
- AC-NFR-3.2.4: Configuration validation on startup

**NFR-3.3: Logging and Observability**
The system SHALL provide comprehensive logging.

**Acceptance Criteria:**
- AC-NFR-3.3.1: Structured logging with JSON format
- AC-NFR-3.3.2: Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- AC-NFR-3.3.3: Error logs include full context (stack trace, data sample)
- AC-NFR-3.3.4: Workflow artifacts include complete logs

### NFR-4: Security

**NFR-4.1: Secure Downloads**
The system SHALL download data securely.

**Acceptance Criteria:**
- AC-NFR-4.1.1: HTTPS used for all downloads
- AC-NFR-4.1.2: Checksums verified before processing
- AC-NFR-4.1.3: Unexpected redirects rejected

**NFR-4.2: Access Control**
The system SHALL protect sensitive operations.

**Acceptance Criteria:**
- AC-NFR-4.2.1: GitHub Actions uses minimal required permissions
- AC-NFR-4.2.2: Release creation requires PR approval
- AC-NFR-4.2.3: No secrets stored in repository

**NFR-4.3: Supply Chain Security**
The system SHALL ensure supply chain integrity.

**Acceptance Criteria:**
- AC-NFR-4.3.1: All tool versions pinned
- AC-NFR-4.3.2: Dependencies listed in requirements.txt with pinned versions
- AC-NFR-4.3.3: GitHub Actions pinned to commit SHAs (not tags)

### NFR-5: Compatibility

**NFR-5.1: Xray Core Compatibility**
Artifacts SHALL be compatible with target Xray Core version.

**Acceptance Criteria:**
- AC-NFR-5.1.1: Artifacts load successfully in Xray Core test version
- AC-NFR-5.1.2: External reference syntax `ext:geoip-jp.dat:jp` works
- AC-NFR-5.1.3: Domain matching works for `ext:geosite-jp.dat:jp`

**NFR-5.2: V2RayNG Compatibility**
Artifacts SHALL be compatible with V2RayNG client.

**Acceptance Criteria:**
- AC-NFR-5.2.1: Files import successfully to V2RayNG assets directory
- AC-NFR-5.2.2: External reference syntax recognized
- AC-NFR-5.2.3: IP routing rules function correctly
- AC-NFR-5.2.4: Compatibility documented for tested version

**NFR-5.3: Exclave Compatibility**
Artifacts SHALL be compatible with Exclave client.

**Acceptance Criteria:**
- AC-NFR-5.3.1: Files import successfully via Exclave asset manager
- AC-NFR-5.3.2: External reference syntax recognized
- AC-NFR-5.3.3: IP routing rules function correctly
- AC-NFR-5.3.4: Compatibility documented for tested version

### NFR-6: Usability

**NFR-6.1: Documentation**
The project SHALL provide comprehensive documentation.

**Acceptance Criteria:**
- AC-NFR-6.1.1: README explains project purpose and scope
- AC-NFR-6.1.2: SOURCES.md documents all data sources
- AC-NFR-6.1.3: V2RAYNG_GUIDE.md provides installation instructions
- AC-NFR-6.1.4: EXCLAVE_GUIDE.md provides installation instructions
- AC-NFR-6.1.5: Manifest.json self-documents each release

**NFR-6.2: Error Messages**
Error messages SHALL be clear and actionable.

**Acceptance Criteria:**
- AC-NFR-6.2.1: Error messages include failure reason
- AC-NFR-6.2.2: Error messages include suggested remediation
- AC-NFR-6.2.3: Error messages include relevant context
- AC-NFR-6.2.4: GitHub issues created for failures include diagnostic info

### NFR-7: Compliance

**NFR-7.1: License Compliance**
The project SHALL comply with all source data licenses.

**Acceptance Criteria:**
- AC-NFR-7.1.1: DB-IP attribution present in manifest and documentation
- AC-NFR-7.1.2: MaxMind GeoLite2 attribution present (for validator use)
- AC-NFR-7.1.3: V2Fly and CloudChaser license terms respected
- AC-NFR-7.1.4: All licenses documented in SOURCES.md

**NFR-7.2: Attribution Requirements**
The system SHALL properly attribute data sources.

**Acceptance Criteria:**
- AC-NFR-7.2.1: Manifest includes attribution for each source
- AC-NFR-7.2.2: Release notes include attribution
- AC-NFR-7.2.3: Documentation includes attribution

## Constraints

### C-1: Data Scope
- **C-1.1:** Only Japan (JP) country code processed
- **C-1.2:** Only IPv4 addresses supported (no IPv6)
- **C-1.3:** Only `.dat` format output (no MMDB, SRS, CSV)

### C-2: Client Targets
- **C-2.1:** Only V2RayNG and Exclave officially supported
- **C-2.2:** No support for NekoBox, sing-box, or other clients

### C-3: Infrastructure
- **C-3.1:** Pipeline runs on GitHub Actions (no external servers)
- **C-3.2:** No VPS or cloud infrastructure required
- **C-3.3:** All artifacts distributed via GitHub Releases

### C-4: Update Frequency
- **C-4.1:** Monthly update schedule (aligned with DB-IP Lite release)
- **C-4.2:** No daily updates
- **C-4.3:** Manual updates available via workflow_dispatch

### C-5: Quality Standards
- **C-5.1:** All quality gates must pass before release
- **C-5.2:** All releases require PR review and approval
- **C-5.3:** Failed builds do not publish artifacts

## Assumptions

### A-1: Data Availability
- **A-1.1:** DB-IP Lite Country IPv4 remains freely available under CC BY 4.0
- **A-1.2:** IP66 MMDB remains accessible
- **A-1.3:** WP Statistics GeoLite2 mirror remains available
- **A-1.4:** V2Fly domain-list-community remains MIT licensed
- **A-1.5:** Team CloudChaser domain-db remains accessible

### A-2: Format Stability
- **A-2.1:** Xray/V2Ray GeoIP/GeoSite protobuf format remains stable
- **A-2.2:** External geodata syntax (`ext:file:tag`) remains supported
- **A-2.3:** DB-IP CSV format remains consistent

### A-3: Tool Availability
- **A-3.1:** V2Fly GeoIP and GeoSite compilers remain available
- **A-3.2:** GitHub Actions infrastructure remains available
- **A-3.3:** Xray Core test binary accessible for integration testing

### A-4: User Environment
- **A-4.1:** Users know how to place files in V2RayNG/Exclave assets directory
- **A-4.2:** Users can configure routing rules with external references
- **A-4.3:** Users understand Japan-specific routing use cases

## Dependencies

### D-1: External Data Sources
- DB-IP Lite Country IPv4 (primary GeoIP)
- IP66 MMDB (validator)
- MaxMind GeoLite2-Country MMDB (validator)
- V2Fly domain-list-community (GeoSite)
- Team CloudChaser domain-db (GeoSite)

### D-2: Tools and Libraries
- Python 3.10+ (pipeline scripts)
- V2Fly GeoIP compiler
- V2Fly GeoSite builder
- Xray Core (integration testing)
- GitHub Actions (CI/CD)

### D-3: Python Libraries
- pandas (CSV parsing)
- maxminddb (MMDB reading)
- ipaddress (IP address operations)
- protobuf (protobuf serialization)
- PyYAML (configuration parsing)
- pytest (testing)

## Out of Scope

The following are explicitly OUT OF SCOPE for this project:

### OS-1: Geographic Coverage
- Multi-country databases (only JP supported)
- City-level lookup or routing
- Regional subdivisions within Japan

### OS-2: IP Version
- IPv6 support
- Dual-stack databases

### OS-3: Output Formats
- MMDB format
- sing-box SRS format
- CSV or JSON exports
- Firewall rule formats

### OS-4: Advanced Features
- CDN IP mapping (may be future ADR)
- DNS-based IP resolution
- BGP route observation
- ASN databases
- Port or protocol fingerprinting

### OS-5: Infrastructure
- VPS hosting
- API endpoints
- Real-time updates
- Dashboard or web interface

### OS-6: Client Support
- NekoBox
- sing-box
- Clash
- Surfboard
- Other proxy clients not explicitly V2RayNG or Exclave

## Success Metrics

### SM-1: Delivery Metrics
- **SM-1.1:** First release published within 8 weeks of project start
- **SM-1.2:** Monthly releases published on schedule >90% of months
- **SM-1.3:** PR review time < 48 hours

### SM-2: Quality Metrics
- **SM-2.1:** Quality gate pass rate >95%
- **SM-2.2:** Validator coverage >80% (IP66 and GeoLite2)
- **SM-2.3:** Zero invalid protobuf releases
- **SM-2.4:** Zero Xray Core load failures in releases

### SM-3: Reliability Metrics
- **SM-3.1:** Pipeline success rate >95% over 6 months
- **SM-3.2:** Artifact corruption rate = 0%
- **SM-3.3:** Checksum verification failure rate = 0%

### SM-4: Usability Metrics
- **SM-4.1:** Client compatibility documented for 100% of releases
- **SM-4.2:** V2RayNG import success rate = 100% (for tested versions)
- **SM-4.3:** Exclave import success rate = 100% (for tested versions)

### SM-5: Maintenance Metrics
- **SM-5.1:** Unit test coverage >80%
- **SM-5.2:** Integration test coverage for all core workflows
- **SM-5.3:** Zero manual intervention for normal monthly updates

---

**Document Version:** 1.0  
**Status:** Extracted from Design Document  
**Last Updated:** 2024-01-15  
**Related Documents:**
- design.md - Technical design and architecture
- tasks.md - Implementation tasks (to be generated)
