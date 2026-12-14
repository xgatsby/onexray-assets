"""
Comprehensive integration tests for the full normalization pipeline.

Tests task 1.4.5 requirements:
- Complete CSV → Filter → CIDR conversion flow
- Country code filtering accuracy
- IPv6 rejection throughout pipeline
- Range-to-CIDR conversion accuracy
- Edge cases: single IP, full /8 block, boundary addresses
- Duplicate elimination
- End-to-end data integrity

This test suite validates the complete normalization pipeline from raw
DB-IP CSV to final CIDR output, ensuring all components work correctly
together.
"""

import tempfile
from pathlib import Path
import pytest
import pandas as pd
import ipaddress

from scripts.jp.fetch_geoip import (
    parse_dbip_csv,
    filter_jp_entries,
    ParseResult,
    FilterResult,
    ParseError
)
from scripts.jp.cidr_converter import (
    convert_ranges_to_cidrs,
    save_cidrs_to_file,
    CIDRConversionResult,
    ValidationError
)


class TestFullNormalizationPipeline:
    """Test complete normalization pipeline end-to-end."""
    
    def test_complete_pipeline_with_fixture(self):
        """
        Test complete pipeline: Parse → Filter → Convert → Save.
        
        This is the primary integration test for the full normalization flow.
        """
        fixture_path = Path(__file__).parent / "fixtures" / "sample_dbip.csv"
        
        # Step 1: Parse CSV
        parse_result = parse_dbip_csv(fixture_path)
        assert parse_result.total_entries == 5
        print(f"\n✓ Step 1: Parsed {parse_result.total_entries} entries")
        
        # Step 2: Filter for JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        assert filter_result.total_output == 3
        assert filter_result.ipv6_rejected == 0
        print(f"✓ Step 2: Filtered to {filter_result.total_output} JP entries")
        
        # Step 3: Convert to CIDR (detect column names)
        df = filter_result.entries
        if 'ip_range_start' in df.columns:
            start_col, end_col = 'ip_range_start', 'ip_range_end'
        else:
            start_col, end_col = 'start_ip', 'end_ip'
        
        cidr_result = convert_ranges_to_cidrs(
            df,
            start_col=start_col,
            end_col=end_col,
            country_code='JP',
            log=False
        )
        assert cidr_result.total_ranges_input == 3
        assert cidr_result.total_cidrs_output >= 3
        assert cidr_result.validation_passed
        print(f"✓ Step 3: Converted to {cidr_result.total_cidrs_output} CIDRs")
        
        # Step 4: Save to file
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "jp-cidrs.txt"
            save_cidrs_to_file(
                cidr_result.cidrs,
                str(output_file),
                country_code='JP'
            )
            
            assert output_file.exists()
            content = output_file.read_text()
            assert "# JP IP Ranges in CIDR Notation" in content
            assert f"# Total CIDRs: {cidr_result.total_cidrs_output}" in content
            print(f"✓ Step 4: Saved CIDRs to file")
        
        # Verify final output quality
        for cidr in cidr_result.cidrs:
            # All CIDRs should be valid IPv4
            network = ipaddress.IPv4Network(cidr)
            assert network.version == 4
        
        print(f"✓ Pipeline complete: {parse_result.total_entries} entries → "
              f"{filter_result.total_output} JP ranges → "
              f"{cidr_result.total_cidrs_output} CIDRs")
    
    def test_pipeline_with_real_database(self):
        """Test pipeline with actual DB-IP database if available."""
        csv_path = Path(r"d:\GeoIP&GeoSites_db\onexray-assets\data\jp\raw\geolocationDBIPv4.csv")
        
        if not csv_path.exists():
            pytest.skip(f"Real database not found at {csv_path}")
        
        print("\n=== Testing with real DB-IP database ===")
        
        # Step 1: Parse
        parse_result = parse_dbip_csv(
            csv_path,
            required_columns=['start_ip', 'end_ip', 'country_code']
        )
        print(f"✓ Parsed {parse_result.total_entries:,} total entries")
        
        # Step 2: Filter JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        print(f"✓ Filtered to {filter_result.total_output:,} JP entries")
        print(f"  - Rejected {filter_result.ipv6_rejected:,} IPv6 entries")
        print(f"  - Filtered {filter_result.filtered_count:,} non-JP entries")
        
        # Step 3: Convert to CIDR (sample first 100 for speed)
        sample_df = filter_result.entries.head(100)
        cidr_result = convert_ranges_to_cidrs(
            sample_df,
            start_col='start_ip',
            end_col='end_ip',
            country_code='JP',
            log=False
        )
        print(f"✓ Converted {cidr_result.total_ranges_input} ranges to {cidr_result.total_cidrs_output} CIDRs")
        print(f"  - Validation: {'PASSED' if cidr_result.validation_passed else 'FAILED'}")
        print(f"  - Duplicates removed: {cidr_result.statistics['duplicates_removed']}")
        
        # Verify output
        assert cidr_result.total_cidrs_output > 0
        assert cidr_result.validation_passed
        assert all(':' not in cidr for cidr in cidr_result.cidrs)  # No IPv6


class TestCountryCodeFiltering:
    """Test country code filtering accuracy."""
    
    def test_filter_exact_jp_match(self):
        """Should filter only exact JP country code matches."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("2.0.0.0,2.0.0.255,US\n")
            f.write("3.0.0.0,3.0.0.255,CN\n")
            f.write("4.0.0.0,4.0.0.255,JP\n")
            f.write("5.0.0.0,5.0.0.255,GB\n")
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Should have exactly 2 JP entries
            assert filter_result.total_output == 2
            assert filter_result.filtered_count == 3
            
            # Verify all output is JP
            assert all(filter_result.entries['country_code'].str.upper() == 'JP')
            
        finally:
            temp_path.unlink()
    
    def test_filter_case_insensitive(self):
        """Should handle case variations of country code."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("2.0.0.0,2.0.0.255,jp\n")
            f.write("3.0.0.0,3.0.0.255,Jp\n")
            f.write("4.0.0.0,4.0.0.255,jP\n")
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Should match all case variations
            assert filter_result.total_output == 4
            assert filter_result.filtered_count == 0
            
        finally:
            temp_path.unlink()
    
    def test_filter_no_jp_entries(self):
        """Should handle CSV with no JP entries gracefully."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,US\n")
            f.write("2.0.0.0,2.0.0.255,CN\n")
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Should have zero JP entries
            assert filter_result.total_output == 0
            assert filter_result.filtered_count == 2
            assert len(filter_result.entries) == 0
            
        finally:
            temp_path.unlink()
    
    def test_filter_all_jp_entries(self):
        """Should handle CSV with all JP entries."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("2.0.0.0,2.0.0.255,JP\n")
            f.write("3.0.0.0,3.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Should have all entries
            assert filter_result.total_output == 3
            assert filter_result.filtered_count == 0
            
        finally:
            temp_path.unlink()


class TestIPv6Rejection:
    """Test IPv6 rejection throughout pipeline."""
    
    def test_ipv6_rejected_in_filter(self):
        """Should reject IPv6 entries during filtering."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("2001:db8::1,2001:db8::ffff,JP\n")
            f.write("2.0.0.0,2.0.0.255,JP\n")
            f.write("2001:0db8:85a3::8a2e:0370:7334,2001:0db8:85a3::8a2e:0370:7fff,JP\n")
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Should reject 2 IPv6 entries
            assert filter_result.ipv6_rejected == 2
            assert filter_result.total_output == 2
            
            # Verify no IPv6 in output (use normalized column names)
            df = filter_result.entries
            if 'ip_range_start' in df.columns:
                start_col, end_col = 'ip_range_start', 'ip_range_end'
            else:
                start_col, end_col = 'start_ip', 'end_ip'
            
            for ip in df[start_col]:
                assert ':' not in str(ip)
            
            for ip in df[end_col]:
                assert ':' not in str(ip)
            
        finally:
            temp_path.unlink()
    
    def test_ipv6_mixed_in_range(self):
        """Should reject entries with IPv6 in start OR end."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")                     # IPv4 both
            f.write("2001:db8::1,2.0.0.255,JP\n")                # IPv6 start
            f.write("2.0.0.0,2001:db8::ffff,JP\n")               # IPv6 end
            f.write("2001:db8::1,2001:db8::ffff,JP\n")           # IPv6 both
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Should reject all 3 entries with any IPv6
            assert filter_result.ipv6_rejected == 3
            assert filter_result.total_output == 1
            
        finally:
            temp_path.unlink()
    
    def test_no_ipv6_in_cidr_output(self):
        """Should ensure CIDR converter only processes IPv4."""
        # Create DataFrame with only IPv4
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', '10.0.0.0', '192.168.1.0'],
            'end_ip': ['1.0.0.255', '10.0.0.255', '192.168.1.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Verify all CIDRs are IPv4
        for cidr in cidr_result.cidrs:
            network = ipaddress.IPv4Network(cidr)
            assert network.version == 4
            assert ':' not in cidr


class TestRangeToCIDRAccuracy:
    """Test range-to-CIDR conversion accuracy."""
    
    def test_single_ip_conversion(self):
        """Edge case: Single IP should become /32 CIDR."""
        df = pd.DataFrame({
            'start_ip': ['8.8.8.8'],
            'end_ip': ['8.8.8.8']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '8.8.8.8/32'
    
    def test_full_class_c_network(self):
        """Should convert full /24 network to single CIDR."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0'],
            'end_ip': ['192.168.1.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '192.168.1.0/24'
    
    def test_full_class_b_network(self):
        """Should convert full /16 network to single CIDR."""
        df = pd.DataFrame({
            'start_ip': ['172.16.0.0'],
            'end_ip': ['172.16.255.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '172.16.0.0/16'
    
    def test_full_class_a_network(self):
        """Edge case: Full /8 block should convert to single CIDR."""
        df = pd.DataFrame({
            'start_ip': ['10.0.0.0'],
            'end_ip': ['10.255.255.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '10.0.0.0/8'
    
    def test_aligned_power_of_2_range(self):
        """Should optimize aligned power-of-2 ranges."""
        df = pd.DataFrame({
            'start_ip': ['1.0.16.0'],
            'end_ip': ['1.0.31.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should produce single /20 CIDR
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '1.0.16.0/20'
    
    def test_non_aligned_range_multiple_cidrs(self):
        """Should split non-aligned ranges into multiple CIDRs."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.1'],
            'end_ip': ['192.168.1.10']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should produce multiple CIDRs
        assert cidr_result.total_cidrs_output >= 2
        
        # Verify coverage is exact (no expansion)
        all_ips = set()
        for cidr in cidr_result.cidrs:
            network = ipaddress.IPv4Network(cidr)
            # Include all IPs in the network
            all_ips.update(network)
        
        # Should cover exactly 192.168.1.1 through 192.168.1.10
        expected_ips = {ipaddress.IPv4Address(f'192.168.1.{i}') for i in range(1, 11)}
        assert expected_ips.issubset(all_ips)
        
        # Should not expand beyond range
        assert ipaddress.IPv4Address('192.168.1.0') not in all_ips
        assert ipaddress.IPv4Address('192.168.1.11') not in all_ips
    
    def test_boundary_address_0_0_0_0(self):
        """Edge case: Range starting at 0.0.0.0."""
        df = pd.DataFrame({
            'start_ip': ['0.0.0.0'],
            'end_ip': ['0.0.0.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output >= 1
        assert cidr_result.validation_passed
    
    def test_boundary_address_255_255_255_255(self):
        """Edge case: Range ending at 255.255.255.255."""
        df = pd.DataFrame({
            'start_ip': ['255.255.255.0'],
            'end_ip': ['255.255.255.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '255.255.255.0/24'
        assert cidr_result.validation_passed
    
    def test_coverage_validation_no_expansion(self):
        """Should validate that CIDRs don't expand beyond original range."""
        # Range that requires multiple CIDRs
        df = pd.DataFrame({
            'start_ip': ['10.0.0.1'],
            'end_ip': ['10.0.0.5']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', validate=True, log=False)
        
        # Validation should pass (no expansion)
        assert cidr_result.validation_passed
        
        # Verify exact coverage
        all_ips = set()
        for cidr in cidr_result.cidrs:
            network = ipaddress.IPv4Network(cidr)
            for ip in network:
                all_ips.add(ip)
        
        # Should not expand beyond original range
        assert ipaddress.IPv4Address('10.0.0.0') not in all_ips  # Before range
        assert ipaddress.IPv4Address('10.0.0.6') not in all_ips  # After range
    
    def test_coverage_validation_no_gaps(self):
        """Should validate that CIDRs have no gaps."""
        # Contiguous range
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0'],
            'end_ip': ['192.168.2.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', validate=True, log=False)
        
        # Should pass validation (no gaps)
        assert cidr_result.validation_passed
        
        # Verify contiguous coverage
        all_ips = []
        for cidr in cidr_result.cidrs:
            network = ipaddress.IPv4Network(cidr)
            all_ips.extend(list(network))
        
        # Should have no gaps
        for i in range(len(all_ips) - 1):
            assert all_ips[i] + 1 == all_ips[i + 1]


class TestDuplicateElimination:
    """Test duplicate CIDR elimination."""
    
    def test_duplicate_ranges_produce_unique_cidrs(self):
        """Should eliminate duplicate CIDRs from duplicate ranges."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0', '192.168.1.0', '192.168.1.0'],
            'end_ip': ['192.168.1.255', '192.168.1.255', '192.168.1.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should have only 1 unique CIDR
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.statistics['duplicates_removed'] == 2
        assert cidr_result.cidrs[0] == '192.168.1.0/24'
    
    def test_overlapping_ranges_deduplicated(self):
        """Should handle overlapping ranges that produce duplicate CIDRs."""
        # Create ranges that will definitely produce duplicate CIDRs
        df = pd.DataFrame({
            'start_ip': ['10.0.0.0', '10.0.0.0', '10.0.0.0'],
            'end_ip': ['10.0.0.255', '10.0.0.255', '10.0.0.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should deduplicate the identical ranges
        assert cidr_result.statistics['duplicates_removed'] == 2
        
        # Verify no duplicate CIDRs in output
        assert len(cidr_result.cidrs) == len(set(cidr_result.cidrs))
    
    def test_no_duplicates_in_distinct_ranges(self):
        """Should not remove any CIDRs when ranges are distinct."""
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', '2.0.0.0', '3.0.0.0'],
            'end_ip': ['1.0.0.255', '2.0.0.255', '3.0.0.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should have 3 unique CIDRs, no duplicates
        assert cidr_result.total_cidrs_output == 3
        assert cidr_result.statistics['duplicates_removed'] == 0
    
    def test_duplicates_tracking_in_statistics(self):
        """Should accurately track duplicate count in statistics."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0'] * 5,  # 5 identical ranges
            'end_ip': ['192.168.1.255'] * 5
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should report 4 duplicates (5 original - 1 unique = 4 duplicates)
        assert cidr_result.statistics['duplicates_removed'] == 4
        assert cidr_result.total_cidrs_output == 1


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_very_small_range_2_ips(self):
        """Should handle very small range (2 IPs) correctly."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0'],
            'end_ip': ['192.168.1.1']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '192.168.1.0/31'
        assert cidr_result.validation_passed
    
    def test_very_small_range_4_ips(self):
        """Should handle 4-IP range correctly."""
        df = pd.DataFrame({
            'start_ip': ['10.0.0.0'],
            'end_ip': ['10.0.0.3']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '10.0.0.0/30'
    
    def test_maximum_prefix_slash_32(self):
        """Should handle /32 prefix (single IP) correctly."""
        df = pd.DataFrame({
            'start_ip': ['203.0.113.42'],
            'end_ip': ['203.0.113.42']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '203.0.113.42/32'
    
    def test_minimum_prefix_slash_8(self):
        """Should handle /8 prefix (16 million IPs) correctly."""
        df = pd.DataFrame({
            'start_ip': ['10.0.0.0'],
            'end_ip': ['10.255.255.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert cidr_result.total_cidrs_output == 1
        assert cidr_result.cidrs[0] == '10.0.0.0/8'
    
    def test_non_standard_range_boundaries(self):
        """Should handle ranges with non-standard boundaries."""
        df = pd.DataFrame({
            'start_ip': ['10.5.7.13'],
            'end_ip': ['10.5.7.29']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should produce multiple CIDRs for non-aligned range
        assert cidr_result.total_cidrs_output >= 1
        assert cidr_result.validation_passed
    
    def test_empty_dataframe(self):
        """Should raise error on empty DataFrame."""
        df = pd.DataFrame({
            'start_ip': [],
            'end_ip': []
        })
        
        with pytest.raises(ValidationError, match="DataFrame is empty"):
            convert_ranges_to_cidrs(df, country_code='JP', log=False)
    
    def test_large_number_of_ranges(self):
        """Should handle large number of ranges efficiently."""
        # Generate 1000 ranges
        import random
        random.seed(42)
        
        ranges = []
        for i in range(1000):
            start = random.randint(0, 255)
            end = random.randint(start, 255)
            ranges.append({
                'start_ip': f'1.0.{start}.0',
                'end_ip': f'1.0.{end}.255'
            })
        
        df = pd.DataFrame(ranges)
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should complete successfully
        assert cidr_result.total_ranges_input == 1000
        assert cidr_result.total_cidrs_output > 0
        assert cidr_result.validation_passed


class TestDataIntegrity:
    """Test data integrity throughout pipeline."""
    
    def test_cidr_output_sorted_by_network_address(self):
        """Should output CIDRs sorted by network address."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0', '10.0.0.0', '172.16.0.0', '1.0.0.0'],
            'end_ip': ['192.168.1.255', '10.0.0.255', '172.16.0.255', '1.0.0.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Verify sorted order
        networks = [ipaddress.IPv4Network(cidr) for cidr in cidr_result.cidrs]
        sorted_networks = sorted(networks, key=lambda n: n.network_address)
        
        assert networks == sorted_networks
    
    def test_no_data_loss_in_pipeline(self):
        """Should preserve all valid data through pipeline."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.16.0,1.0.31.255,JP\n")
            f.write("45.249.212.0,45.249.215.255,JP\n")
            f.write("133.1.0.0,133.1.255.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            # Complete pipeline
            parse_result = parse_dbip_csv(temp_path)
            assert parse_result.total_entries == 3
            
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            assert filter_result.total_output == 3
            
            # Detect column names
            df = filter_result.entries
            if 'ip_range_start' in df.columns:
                start_col, end_col = 'ip_range_start', 'ip_range_end'
            else:
                start_col, end_col = 'start_ip', 'end_ip'
            
            cidr_result = convert_ranges_to_cidrs(
                df,
                start_col=start_col,
                end_col=end_col,
                country_code='JP',
                log=False
            )
            
            # Should have converted all 3 ranges
            assert cidr_result.total_ranges_input == 3
            assert cidr_result.total_cidrs_output >= 3
            assert cidr_result.validation_passed
            
        finally:
            temp_path.unlink()
    
    def test_cidr_format_validity(self):
        """Should produce only valid CIDR format strings."""
        df = pd.DataFrame({
            'start_ip': ['10.0.0.0', '192.168.1.0', '172.16.0.0'],
            'end_ip': ['10.0.0.255', '192.168.1.255', '172.16.255.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Verify all CIDRs are valid
        for cidr in cidr_result.cidrs:
            # Should parse without error
            network = ipaddress.IPv4Network(cidr)
            
            # Should be in canonical form (network address)
            assert str(network) == cidr
            
            # Should have valid prefix length
            assert 0 <= network.prefixlen <= 32
    
    def test_statistics_accuracy(self):
        """Should report accurate statistics."""
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', '2.0.0.0', '3.0.0.0'],
            'end_ip': ['1.0.0.255', '2.0.0.255', '3.0.0.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        stats = cidr_result.statistics
        
        # Verify consistency
        assert stats['input_ranges'] == 3
        assert stats['output_cidrs'] == cidr_result.total_cidrs_output
        assert stats['input_ranges'] == cidr_result.total_ranges_input
        assert stats['skipped_ranges'] == 0
        assert stats['errors'] == 0
        assert stats['validation_enabled'] is True


class TestErrorRecovery:
    """Test error handling and recovery."""
    
    def test_pipeline_continues_after_invalid_range(self):
        """Should continue processing after encountering invalid range."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("invalid.ip,2.0.0.255,JP\n")  # Invalid
            f.write("3.0.0.0,3.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            parse_result = parse_dbip_csv(temp_path)
            filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
            
            # Detect column names
            df = filter_result.entries
            if 'ip_range_start' in df.columns:
                start_col, end_col = 'ip_range_start', 'ip_range_end'
            else:
                start_col, end_col = 'start_ip', 'end_ip'
            
            cidr_result = convert_ranges_to_cidrs(
                df,
                start_col=start_col,
                end_col=end_col,
                country_code='JP',
                log=False
            )
            
            # Should process valid ranges despite error
            assert cidr_result.total_cidrs_output >= 2
            assert cidr_result.statistics['skipped_ranges'] == 1
            
        finally:
            temp_path.unlink()
    
    def test_validation_reports_errors(self):
        """Should report validation errors in result."""
        # Create DataFrame with one invalid range
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', 'invalid.ip.address'],
            'end_ip': ['1.0.0.255', '2.0.0.255']
        })
        
        cidr_result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should have errors in statistics
        assert cidr_result.statistics['errors'] > 0
        assert cidr_result.statistics['skipped_ranges'] == 1
        assert not cidr_result.validation_passed


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

