# Legacy Assets Documentation

## Overview

This document provides a comprehensive analysis of the three legacy `.dat` files found in the `onexray-assets` repository. These files are Protocol Buffer (protobuf) format geodata files compatible with Xray/V2Ray proxy clients.

**Inspection Date:** 2026-12-14  
**Repository:** xgatsby/onexray-assets  
**Branch:** main

---

## Executive Summary

| File | Type | Size | Countries | Purpose | Decision |
|------|------|------|-----------|---------|----------|
| `geoip-cdn-jp-mm-ph.dat` | GeoIP | 8.20 KB | JP, MM, PH | CDN IP ranges | **Archive** |
| `geoip_jp-mm-ph.dat` | GeoIP | 67.06 KB | JP, MM, PH | Standard IP ranges | **Replace** |
| `geosites_jp-mm-ph.dat` | GeoSite | 2.11 MB | JP, MM, PH | Domain lists | **Replace** |

**Rationale:** The new OneXray Japan GeoData Pipeline is designed to generate Japan-only (JP) artifacts with improved data sources, validation, and reproducibility. The legacy multi-country files (JP, MM, PH) should be:
- **Archived** to preserve historical data and allow rollback if needed
- **Replaced** by new single-purpose `geoip-jp.dat` and `geosite-jp.dat` files
- **Not deleted** immediately to maintain backward compatibility during transition

---

## File 1: geoip-cdn-jp-mm-ph.dat

### Basic Information

- **File Size:** 8,397 bytes (8.20 KB)
- **Format:** Xray/V2Ray GeoIP Protocol Buffer (protobuf)
- **Last Modified:** 2026-12-13 23:38:48
- **Purpose:** CDN IP address ranges for Japan, Myanmar, and Philippines

### Content Analysis

**Protobuf Structure:**
- ✅ Valid protobuf format (starts with field marker `0x0A`)
- ✅ Compatible with Xray/V2Ray GeoIP specification

**Country Coverage:**
| Country | Code | Occurrences | Coverage |
|---------|------|-------------|----------|
| Japan | JP | 6 | Primary |
| Myanmar | MM | 3 | Secondary |
| Philippines | PH | 6 | Secondary |

**Special Markers:**
- **CLOUDFLARE Tag Present:** Yes (position: 5)
  - Context: `0aab040a0d434c4f5544464c4152452d4a501208`
  - Indicates this file specifically targets Cloudflare CDN IP ranges
  - Tag name: `CLOUDFLARE-JP`
- **CIDR Prefix Markers:** 827 (indicates ~827 IP range entries)

### Technical Details

**File Structure:**
```
Byte 0: 0x0A (Protobuf field marker - message boundary)
Bytes 5-18: "CLOUDFLARE-JP" (custom category tag)
Remainder: IP range entries in protobuf-encoded CIDR format
```

**Identified Categories:**
1. `CLOUDFLARE-JP` - Cloudflare CDN ranges for Japan
2. Likely additional categories for MM and PH (not explicitly tagged in header)

### Purpose

This file appears to be a **specialized GeoIP database** focusing on CDN (Content Delivery Network) IP ranges, particularly Cloudflare IPs serving Japan, Myanmar, and Philippines regions. This would be used for:
- Routing CDN traffic differently from general traffic
- Identifying Cloudflare edge servers in specific countries
- Optimizing proxy routes for CDN-served content

### Compatibility Assessment

**Compatible with New Pipeline?** ❌ No

**Reasons:**
1. **Scope mismatch:** New pipeline targets Japan (JP) only, not multi-country (JP+MM+PH)
2. **Semantic difference:** This is CDN-focused, while new pipeline generates general country IP ranges
3. **Source unknown:** No provenance information about data source
4. **Validation unknown:** No cross-validation or quality gates documented

### Decision: **ARCHIVE**

**Recommendation:** Archive this file to `legacy/` directory with version tag

**Rationale:**
- **Specialized use case:** CDN routing is explicitly out of scope for Phase 1 (see design.md "Out of Scope - OS-4")
- **Future consideration:** May be revisited in a future ADR if CDN IP mapping becomes a requirement
- **Preserve for reference:** Keep for users who may rely on CDN-specific routing
- **Historical value:** Provides insight into previous project scope

**Action Items:**
1. Move file to `legacy/geoip-cdn-jp-mm-ph.dat`
2. Create `legacy/README.md` documenting original purpose and date archived
3. Add GitHub release note explaining deprecation and migration path
4. Consider creating ADR (Architecture Decision Record) for CDN IP mapping in future

---

## File 2: geoip_jp-mm-ph.dat

### Basic Information

- **File Size:** 68,667 bytes (67.06 KB)
- **Format:** Xray/V2Ray GeoIP Protocol Buffer (protobuf)
- **Last Modified:** 2026-12-13 23:38:48
- **Purpose:** Standard country-level IP address ranges for Japan, Myanmar, and Philippines

### Content Analysis

**Protobuf Structure:**
- ✅ Valid protobuf format (starts with field marker `0x0A`)
- ✅ Compatible with Xray/V2Ray GeoIP specification

**Country Coverage:**
| Country | Code | Occurrences | Coverage |
|---------|------|-------------|----------|
| Japan | JP | 1 | Multi-country |
| Myanmar | MM | 1 | Multi-country |
| Philippines | PH | 1 | Multi-country |

**IP Range Statistics:**
- **CIDR Prefix Markers:** 6,999
- **Estimated IP Ranges:** ~6,999 CIDR blocks across all three countries
- **Average per Country:** ~2,333 CIDR blocks (if evenly distributed)

### Technical Details

**File Structure:**
```
Byte 0: 0x0A (Protobuf field marker)
Bytes 2-3: "JP" (first country code)
Followed by: IP range entries for JP
Followed by: MM entries
Followed by: PH entries
```

**Category Structure:**
- Each country is represented as a separate category
- Standard GeoIP format without special tags
- No CDN or specialized subcategories

### Purpose

This file serves as a **general-purpose GeoIP database** for three Southeast Asian countries. Use cases include:
- Country-based proxy routing (route Japan traffic differently from Myanmar/Philippines)
- Geo-restriction bypassing for region-locked content
- Network policy enforcement based on client/server country

### Compatibility Assessment

**Compatible with New Pipeline?** ⚠️ Partially

**Compatibility Analysis:**
| Aspect | Compatible? | Notes |
|--------|-------------|-------|
| Format | ✅ Yes | Standard Xray/V2Ray GeoIP protobuf |
| Japan data | ⚠️ Maybe | JP portion could be compatible if sources align |
| Multi-country | ❌ No | New pipeline is Japan-only |
| Provenance | ❌ Unknown | Cannot verify data source or quality |
| Validation | ❌ Unknown | No cross-validation information |

### Decision: **REPLACE**

**Recommendation:** Replace with new `geoip-jp.dat` from pipeline

**Rationale:**
1. **Scope alignment:** New pipeline generates Japan-only data, which is a subset of this file
2. **Quality improvement:** New pipeline uses DB-IP Country IPv4 with IP66 and GeoLite2 cross-validation
3. **Traceability:** New pipeline provides full provenance (sources, checksums, dates)
4. **Reproducibility:** New pipeline ensures deterministic builds with pinned versions
5. **Maintenance:** Automated monthly updates vs. unknown update schedule for legacy file

**Migration Path:**

**Phase 1: Parallel Deployment (Month 1-2)**
- Keep `geoip_jp-mm-ph.dat` in repository
- Release new `geoip-jp.dat` alongside it
- Document both files in README with clear differentiation
- Update usage guides with both options

**Phase 2: Transition (Month 3-4)**
- Move `geoip_jp-mm-ph.dat` to `legacy/` directory
- Update all documentation to recommend `geoip-jp.dat`
- Add deprecation notice in release notes
- Provide migration guide for users

**Phase 3: Archive (Month 5+)**
- After confirming no issues with new artifact
- Keep legacy file in `legacy/` directory for reference
- Remove from main distribution
- Maintain in git history for rollback capability

**Action Items:**
1. Extract Japan-only data from this file for baseline comparison
2. Compare against DB-IP data to understand source differences
3. Create migration guide for users currently using `ext:geoip_jp-mm-ph.dat:JP`
4. Update client configuration examples in documentation
5. Add validation test: ensure new `geoip-jp.dat` has comparable or better JP coverage

**Myanmar (MM) and Philippines (PH) Users:**
- If MM/PH data is still needed by community, create separate issue to discuss
- Current project scope is Japan-only per requirements.md
- Could be future enhancement if maintainers approve scope expansion
- Alternative: users can reference other public GeoIP sources for MM/PH

---

## File 3: geosites_jp-mm-ph.dat

### Basic Information

- **File Size:** 2,159,261 bytes (2.11 MB)
- **Format:** Xray/V2Ray GeoSite Protocol Buffer (protobuf)
- **Last Modified:** 2026-12-13 23:38:48
- **Purpose:** Domain categorization lists for Japanese, Myanmar, and Philippines services

### Content Analysis

**Protobuf Structure:**
- ✅ Valid protobuf format (starts with field marker `0x0A`)
- ✅ Compatible with Xray/V2Ray GeoSite specification

**Country Coverage:**
| Country | Code | Occurrences | Estimated Domains |
|---------|------|-------------|-------------------|
| Japan | JP | 1 country tag | ~16,426 domain entries |
| Myanmar | MM | 1 country tag | ~2,253 domain entries |
| Philippines | PH | 1 country tag | ~91,288 domain entries |

**Domain Statistics:**
- **Total Approximate Domains:** ~109,967 domain rules
- **.jp TLD domains:** ~16,426
- **.mm TLD domains:** ~2,253
- **.ph TLD domains:** ~91,288
- **Largest category:** Philippines (83% of content)

**Note:** These are approximate counts based on TLD occurrence and may include domain patterns, keywords, and regular expressions (not just exact domains).

### Technical Details

**File Structure:**
```
Byte 0: 0x0A (Protobuf field marker)
Bytes 2-3: "JP" (first category)
Followed by: Domain rules for JP category
Followed by: MM category and rules
Followed by: PH category and rules
```

**Domain Rule Types (Xray/V2Ray standard):**
The file likely contains a mix of:
- `domain:` - Subdomain matching (e.g., `domain:example.com` matches `*.example.com`)
- `full:` - Exact match (e.g., `full:www.example.com`)
- `keyword:` - Substring match (e.g., `keyword:google`)
- `regexp:` - Regular expression pattern

### Purpose

This file provides **domain categorization** for routing decisions, enabling:
- Route Japanese domains through Japan-optimized proxy
- Route Myanmar domains through Myanmar proxy
- Route Philippines domains through Philippines proxy
- Geo-restriction bypass for region-specific services
- Ad/tracking domain blocking (if included)
- Banking/financial service routing

### Compatibility Assessment

**Compatible with New Pipeline?** ⚠️ Partially

**Compatibility Analysis:**
| Aspect | Compatible? | Notes |
|--------|-------------|-------|
| Format | ✅ Yes | Standard Xray/V2Ray GeoSite protobuf |
| Japan data | ⚠️ Maybe | JP portion could inform new pipeline if sources align |
| Multi-country | ❌ No | New pipeline has JP-specific categories only |
| Category design | ❌ Different | New pipeline uses `jp` and `geo-jp` semantic separation |
| Provenance | ❌ Unknown | Cannot verify domain sources |

### Decision: **REPLACE**

**Recommendation:** Replace with new `geosite-jp.dat` from pipeline

**Rationale:**

**1. Semantic Structure Mismatch:**
- **Legacy structure:** Country-based categories (JP, MM, PH)
- **New structure:** Semantic categories (`jp` for general Japanese services, `geo-jp` for geo-restricted content)
- **Advantage:** New structure allows more granular routing policies

**2. Source Traceability:**
- **Legacy:** Unknown data sources, no provenance
- **New:** Explicitly sourced from V2Fly domain-list-community and Team CloudChaser with pinned commits

**3. Quality and Maintenance:**
- **Legacy:** No documented update process, unknown freshness
- **New:** Monthly automated updates with PR review process

**4. Scope Alignment:**
- **Legacy:** Multi-country (JP+MM+PH) increases maintenance burden
- **New:** Japan-only focus allows deeper curation and validation

**5. Community Standards:**
- **New pipeline** integrates with established community sources (V2Fly, CloudChaser)
- Easier for contributors to propose additions via upstream PRs

### Migration Path

**Phase 1: Parallel Deployment (Month 1-2)**
- Keep `geosites_jp-mm-ph.dat` available
- Release new `geosite-jp.dat` with categories: `jp` and `geo-jp`
- Provide category mapping guide:
  - Old `geosite:JP` → New `geosite:jp` (general domains) or `geosite:geo-jp` (geo-restricted)
- Document breaking changes in release notes

**Phase 2: User Migration (Month 3-4)**
- Create migration tool/script to help users update configs:
  - Find: `ext:geosites_jp-mm-ph.dat:JP`
  - Replace: `ext:geosite-jp.dat:jp` or `ext:geosite-jp.dat:geo-jp`
- Collect user feedback on domain coverage gaps
- Add missing domains to new pipeline via PRs

**Phase 3: Archive (Month 5+)**
- Move `geosites_jp-mm-ph.dat` to `legacy/` directory
- Remove from main distribution
- Maintain in git history

**Action Items:**
1. **Domain Coverage Analysis:**
   - Extract JP domains from legacy file
   - Compare against V2Fly categories (`category-bank-jp`, `category-ntp-jp`)
   - Compare against Team CloudChaser `geo-jp` list
   - Identify gaps and add to pipeline sources

2. **Category Mapping:**
   - Create `docs/CATEGORY_MIGRATION.md` explaining semantic differences
   - Provide examples: which domains go to `jp` vs `geo-jp`
   - Document edge cases

3. **User Communication:**
   - Announce deprecation with 2-month notice period
   - Provide clear migration steps in release notes
   - Offer support channel for migration questions

4. **Validation:**
   - Test that common Japanese services work with new categories
   - Verify geo-restricted services (Netflix JP, Hulu JP, etc.) in `geo-jp`
   - Check bank domains work with `jp` category

**Myanmar (MM) and Philippines (PH) Users:**
- Same as GeoIP: out of scope for current project
- Community can maintain separate `geosite-mm.dat` and `geosite-ph.dat` if needed
- Not blocking Japan-focused pipeline development

---

## Cross-File Analysis

### Multi-Country Strategy Assessment

**Current Legacy Approach:**
- Single files containing multiple countries (JP, MM, PH)
- Advantages:
  - Fewer files to distribute
  - Unified maintenance
- Disadvantages:
  - Increases file size for single-country users
  - Unclear data sources per country
  - Difficult to validate individual countries
  - Mixed update schedules (different countries may update at different rates)

**New Pipeline Approach:**
- Single-purpose files per country (starting with Japan)
- Advantages:
  - Smaller files for focused use cases
  - Clear provenance per artifact
  - Independent update schedules
  - Easier to validate (single-country cross-validation)
  - Better aligns with Xray external reference system
- Disadvantages:
  - More files to maintain (future: separate MM, PH pipelines if added)
  - Each country needs dedicated pipeline

**Verdict:** New approach is superior for quality, traceability, and maintainability. The disadvantage of multiple files is acceptable given improved data quality.

### File Naming Convention Analysis

**Legacy Naming:**
- `geoip-cdn-jp-mm-ph.dat` - Descriptive but long
- `geoip_jp-mm-ph.dat` - Underscore separator
- `geosites_jp-mm-ph.dat` - Underscore separator, inconsistent with file 1

**New Pipeline Naming:**
- `geoip-jp.dat` - Clean, follows Xray conventions
- `geosite-jp.dat` - Consistent hyphen usage

**Verdict:** New naming convention is more consistent, follows community standards, and is easier to reference in Xray configs.

### Size Comparison Expectations

**Legacy:**
- GeoIP (standard): 67.06 KB
- GeoSite: 2.11 MB

**Expected New Artifacts (Japan-only):**
- GeoIP: ~20-30 KB (1/3 of legacy, since only JP data)
- GeoSite: ~600-800 KB (1/3 of legacy, since only JP data)

**Quality Gate:** If new files are significantly larger or smaller than expected, requires investigation:
- **Larger:** May indicate data expansion or source differences
- **Smaller:** May indicate missing data or incomplete sources

---

## Provenance Investigation

### Legacy Files - Unknown Origins

**Investigation Performed:**
1. ✅ File format confirmed (Xray/V2Ray protobuf)
2. ✅ Country coverage identified
3. ❌ Data sources unknown (no manifest, no documentation)
4. ❌ Creation date uncertain (Git history required)
5. ❌ Update schedule unknown
6. ❌ Validation methods unknown

**Attempts to Identify Sources:**
- README.md: Minimal information ("geoip and geosite JP,MM and PH")
- No `manifest.json` or similar metadata file
- No `SOURCES.md` or attribution documentation
- Git commit history inspection needed (not performed in this analysis)

**Risk Assessment:**
- **Data Quality:** Unknown - cannot verify accuracy without source
- **License Compliance:** Unknown - cannot verify if sources properly attributed
- **Update Freshness:** Unknown - last modified date doesn't indicate data snapshot date

**Conclusion:** Legacy files fail basic provenance requirements. This is a primary motivation for the new pipeline with comprehensive manifest generation.

---

## Recommendations Summary

### Immediate Actions (Phase 1 - Foundation)

1. **Archive CDN File:**
   ```bash
   mkdir -p legacy
   mv geoip-cdn-jp-mm-ph.dat legacy/
   ```

2. **Keep Standard Files (Temporarily):**
   - Maintain `geoip_jp-mm-ph.dat` and `geosites_jp-mm-ph.dat` during transition
   - Add "DEPRECATED - Migration in Progress" notice to README

3. **Create Legacy Documentation:**
   - Create `legacy/README.md` documenting:
     - Original purpose of each file
     - Reason for deprecation
     - Migration path to new artifacts
     - Date archived

4. **Extract Baseline Data:**
   - Use legacy JP data as validation baseline
   - Compare new pipeline output against legacy for sanity checks
   - Document any significant differences

### Transition Actions (Phase 2-3)

5. **User Communication:**
   - Add deprecation notice in next release
   - Provide 2-month transition period
   - Create migration guide with examples

6. **Final Archive:**
   - After successful transition (2-3 monthly releases with new pipeline)
   - Move remaining legacy files to `legacy/`
   - Update all documentation to reference new artifacts only
   - Keep files in git history for rollback capability

### Documentation Actions

7. **Create Supporting Documents:**
   - `docs/MIGRATION_GUIDE.md` - Step-by-step user migration
   - `docs/CATEGORY_MIGRATION.md` - GeoSite category mapping
   - `docs/SOURCES.md` - New pipeline data sources (required by NFR-6.1.2)
   - Update `README.md` with new artifact references

8. **GitHub Release Notes Template:**
   ```markdown
   ## Breaking Changes
   - Legacy multi-country files (`geoip_jp-mm-ph.dat`, `geosites_jp-mm-ph.dat`) 
     are deprecated
   - New Japan-only files (`geoip-jp.dat`, `geosite-jp.dat`) are now primary
   - See MIGRATION_GUIDE.md for update instructions
   
   ## Migration Path
   - Old: `ext:geoip_jp-mm-ph.dat:JP`
   - New: `ext:geoip-jp.dat:jp`
   
   ## Myanmar/Philippines Users
   - MM/PH data is out of scope for this release
   - See issue #XX for discussion on future support
   ```

---

## Technical Validation Checklist

Before replacing legacy files, ensure new pipeline passes:

### GeoIP Validation

- [ ] New `geoip-jp.dat` loads successfully in Xray Core test
- [ ] New file contains only JP country code
- [ ] New file contains only IPv4 addresses (no IPv6)
- [ ] Cross-validation coverage >80% (IP66 and GeoLite2)
- [ ] Prefix count is reasonable compared to legacy (~2,000-3,000 expected)
- [ ] File size is reasonable (20-40 KB expected)
- [ ] Sample known JP IPs route correctly
- [ ] External reference syntax `ext:geoip-jp.dat:jp` works in V2RayNG
- [ ] External reference syntax `ext:geoip-jp.dat:jp` works in Exclave

### GeoSite Validation

- [ ] New `geosite-jp.dat` loads successfully in Xray Core test
- [ ] File contains both categories: `jp` and `geo-jp`
- [ ] Domain count is reasonable per category (>100 each)
- [ ] File size is reasonable (500 KB - 1 MB expected)
- [ ] Known Japanese domains match correctly (e.g., `rakuten.co.jp`)
- [ ] Known geo-restricted services match `geo-jp` (e.g., Netflix JP)
- [ ] External reference `ext:geosite-jp.dat:jp` works in V2RayNG
- [ ] External reference `ext:geosite-jp.dat:geo-jp` works in Exclave

### Quality Assurance

- [ ] All quality gates defined in `policy.yml` pass
- [ ] Manifest.json generated correctly with provenance
- [ ] SHA256 checksums match artifacts
- [ ] Reproducible build verified (same input = same output)
- [ ] No protobuf parsing errors
- [ ] Integration tests pass

---

## Conclusion

The three legacy `.dat` files represent an earlier iteration of the OneXray assets project with multi-country support but lacking modern data quality standards. The new OneXray Japan GeoData Pipeline addresses these limitations with:

1. **Clear Scope:** Japan-only focus with potential future expansion
2. **Traceability:** Full provenance from source to artifact
3. **Quality:** Cross-validation and quality gates
4. **Maintenance:** Automated monthly updates
5. **Standards:** Community-aligned sources and formats

**Final Decision Matrix:**

| File | Decision | Timeline | Priority |
|------|----------|----------|----------|
| `geoip-cdn-jp-mm-ph.dat` | Archive immediately | Phase 1 | Low |
| `geoip_jp-mm-ph.dat` | Replace over 2-3 months | Phase 2-3 | High |
| `geosites_jp-mm-ph.dat` | Replace over 2-3 months | Phase 2-3 | High |

The transition should be gradual, well-documented, and user-focused to minimize disruption while improving data quality and maintainability.

---

**Document Version:** 1.0  
**Author:** Kiro AI - OneXray Japan GeoData Pipeline  
**Date:** 2026-12-14  
**Related Documents:**
- `.kiro/specs/onexray-japan-geodata-pipeline/requirements.md`
- `.kiro/specs/onexray-japan-geodata-pipeline/design.md`
- `.kiro/specs/onexray-japan-geodata-pipeline/tasks.md`
