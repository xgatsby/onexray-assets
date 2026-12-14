"""
Integration tests for JP filter functionality.

Tests the complete flow:
1. Parse DB-IP CSV
2. Filter for JP entries
3. Reject IPv6 entries
4. Validate output statistics

This test file verifies task 1.4.2 requirements:
- Filter rows where country_code == "JP"
- Log count of filtered vs total entries
- Reject IPv6 entries with warning
"""

from pathlib import Path
import pytest
import pandas as pd

from scripts.jp.fetch_geoip import (
    parse_dbip_csv,
    filter_jp_entries,
    ParseResult,
    FilterResult
)


class TestJpFilterIntegration:
    """Integration tests for JP filtering with real database."""
    
    def test_filter_real_database(self):
        """Should filter real DB-IP database for JP entries."""
        # Use actual database file if available
        csv_path = Path(r"d:\GeoIP&GeoSites_db\onexray-assets\data\jp\raw\geolocationDBIPv4.csv")
        
        if not csv_path.exists():
            pytest.skip(f"Database file not found at {csv_path}")
        
        # Parse CSV
        parse_result = parse_dbip_csv(
            csv_path,
            required_columns=['start_ip', 'end_ip', 'country_code']
        )
        
        assert parse_result.total_entries > 0
        print(f"\n✓ Parsed {parse_result.total_entries:,} entries from database")
        
        # Filter for JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Verify results
        assert filter_result.country_code == "JP"
        assert filter_result.total_input == parse_result.total_entries
        assert filter_result.total_output > 0
        assert filter_result.total_input == (
            filter_result.total_output +
            filter_result.filtered_count +
            filter_result.ipv6_rejected
        )
        
        print(f"✓ Filtered to {filter_result.total_output:,} JP entries")
        print(f"✓ Rejected {filter_result.ipv6_rejected:,} IPv6 entries")
        print(f"✓ Filtered out {filter_result.filtered_count:,} non-JP entries")
        
        # Verify all output entries are JP
        assert all(filter_result.entries['country_code'].str.upper() == 'JP')
        
        # Verify no IPv6 addresses
        for ip in filter_result.entries['start_ip']:
            assert ':' not in str(ip), f"Found IPv6 in start_ip: {ip}"
        
        for ip in filter_result.entries['end_ip']:
            assert ':' not in str(ip), f"Found IPv6 in end_ip: {ip}"
        
        print(f"✓ All entries verified as IPv4 JP addresses")
    
    def test_filter_sample_fixture(self):
        """Should filter sample fixture file for JP entries."""
        fixture_path = Path(__file__).parent / "fixtures" / "sample_dbip.csv"
        
        # Parse sample CSV
        parse_result = parse_dbip_csv(fixture_path)
        
        assert parse_result.total_entries == 5
        
        # Filter for JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Sample has 3 JP entries
        assert filter_result.total_output == 3
        assert filter_result.filtered_count == 2
        assert filter_result.ipv6_rejected == 0
        
        # Verify all are JP
        assert all(filter_result.entries['country_code'] == 'JP')
    
    def test_filter_with_logging(self, capsys):
        """Should log statistics when filtering."""
        # Create small test dataset
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', '2.0.0.0', '3.0.0.0', '2001:db8::1'],
            'end_ip': ['1.0.0.255', '2.0.0.255', '3.0.0.255', '2001:db8::ffff'],
            'country_code': ['JP', 'US', 'JP', 'JP']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=4,
            source_file="test.csv"
        )
        
        # Filter with logging enabled
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=True)
        
        # Capture output
        captured = capsys.readouterr()
        
        # Verify log messages present
        assert "Filtering for country code: JP" in captured.out
        assert "Total input entries: 4" in captured.out
        assert "WARNING: Rejecting 1 IPv6 entries" in captured.out
        assert "Entries matching JP: 2" in captured.out
        assert "Entries filtered out (non-JP): 1" in captured.out
        assert "IPv6 entries rejected: 1" in captured.out
        assert "Filter efficiency:" in captured.out
        assert "Filtering complete: 2 JP entries ready" in captured.out
        
        # Verify results
        assert filter_result.total_output == 2
        assert filter_result.ipv6_rejected == 1
        assert filter_result.filtered_count == 1
    
    def test_filter_preserves_data_integrity(self):
        """Should preserve IP range data without modification."""
        # Create test data with specific IP ranges
        df = pd.DataFrame({
            'start_ip': ['1.0.16.0', '45.249.212.0', '133.1.0.0'],
            'end_ip': ['1.0.31.255', '45.249.215.255', '133.1.255.255'],
            'country_code': ['JP', 'JP', 'JP']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Filter for JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Verify all entries preserved
        assert filter_result.total_output == 3
        
        # Verify exact IP addresses preserved
        assert '1.0.16.0' in filter_result.entries['start_ip'].values
        assert '1.0.31.255' in filter_result.entries['end_ip'].values
        assert '45.249.212.0' in filter_result.entries['start_ip'].values
        assert '45.249.215.255' in filter_result.entries['end_ip'].values
        assert '133.1.0.0' in filter_result.entries['start_ip'].values
        assert '133.1.255.255' in filter_result.entries['end_ip'].values
    
    def test_filter_alternative_column_names(self):
        """Should support alternative column naming conventions."""
        # Create test data with ip_range_start/end naming
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '3.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255', '3.0.0.255'],
            'country_code': ['JP', 'US', 'JP']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Filter should work with either naming convention
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.total_output == 2
        assert all(filter_result.entries['country_code'] == 'JP')
    
    def test_filter_case_variations(self):
        """Should handle different case variations of JP country code."""
        # Create test data with mixed case
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', '2.0.0.0', '3.0.0.0', '4.0.0.0'],
            'end_ip': ['1.0.0.255', '2.0.0.255', '3.0.0.255', '4.0.0.255'],
            'country_code': ['JP', 'jp', 'Jp', 'US']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=4,
            source_file="test.csv"
        )
        
        # Filter with uppercase JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Should match all case variations
        assert filter_result.total_output == 3
        assert filter_result.filtered_count == 1
    
    def test_filter_statistics_consistency(self):
        """Should maintain consistent statistics across filtering."""
        # Create diverse test dataset
        df = pd.DataFrame({
            'start_ip': [
                '1.0.0.0',      # JP
                '2.0.0.0',      # US
                '3.0.0.0',      # JP
                '2001:db8::1',  # JP but IPv6
                '4.0.0.0',      # CN
                '::1',          # JP but IPv6
                '5.0.0.0',      # JP
            ],
            'end_ip': [
                '1.0.0.255',
                '2.0.0.255',
                '3.0.0.255',
                '2001:db8::ffff',
                '4.0.0.255',
                '::ffff',
                '5.0.0.255',
            ],
            'country_code': ['JP', 'US', 'JP', 'JP', 'CN', 'JP', 'JP']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=7,
            source_file="test.csv"
        )
        
        # Filter for JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Verify statistics
        assert filter_result.total_input == 7
        assert filter_result.ipv6_rejected == 2  # Two IPv6 entries
        assert filter_result.total_output == 3   # Three IPv4 JP entries
        assert filter_result.filtered_count == 2 # US and CN
        
        # Verify accounting: input = output + filtered + ipv6_rejected
        assert filter_result.total_input == (
            filter_result.total_output +
            filter_result.filtered_count +
            filter_result.ipv6_rejected
        )


class TestFilterErrorHandling:
    """Test error handling in JP filter."""
    
    def test_filter_missing_country_code_column(self):
        """Should raise ValueError if country_code column missing."""
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0'],
            'end_ip': ['1.0.0.255']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=1,
            source_file="test.csv"
        )
        
        with pytest.raises(ValueError, match="Missing required column"):
            filter_jp_entries(parse_result, country_code="JP", log=False)
    
    def test_filter_missing_ip_columns(self):
        """Should raise ValueError if IP range columns missing."""
        df = pd.DataFrame({
            'country_code': ['JP']
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=1,
            source_file="test.csv"
        )
        
        with pytest.raises(ValueError) as exc_info:
            filter_jp_entries(parse_result, country_code="JP", log=False)
        
        error_msg = str(exc_info.value)
        assert "ip_range_start" in error_msg or "start_ip" in error_msg
    
    def test_filter_empty_input(self):
        """Should handle empty input gracefully."""
        df = pd.DataFrame({
            'start_ip': [],
            'end_ip': [],
            'country_code': []
        })
        
        parse_result = ParseResult(
            entries=df,
            total_entries=0,
            source_file="test.csv"
        )
        
        # Should not raise error
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.total_input == 0
        assert filter_result.total_output == 0
        assert filter_result.filtered_count == 0
        assert filter_result.ipv6_rejected == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
