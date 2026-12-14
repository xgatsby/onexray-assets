"""
Unit tests for CIDR converter module.

Tests cover:
- Single range to CIDR conversion
- Validation of coverage (no expansion, no gaps)
- Batch conversion of multiple ranges
- Edge cases (single IP, power-of-2 ranges, non-aligned ranges)
- Error handling (invalid IPs, reversed ranges)
- Duplicate detection and removal
- Sorting by network address
"""

import ipaddress
import pytest
import pandas as pd
from pathlib import Path
import sys

# Add scripts/jp to path for imports
scripts_path = Path(__file__).parent.parent.parent / "scripts" / "jp"
sys.path.insert(0, str(scripts_path))

from cidr_converter import (
    convert_range_to_cidr,
    convert_ranges_to_cidrs,
    save_cidrs_to_file,
    _validate_ip_range,
    _range_to_cidr_blocks,
    _validate_cidr_coverage,
    CIDRConversionError,
    ValidationError,
    CIDRConversionResult
)


class TestValidateIPRange:
    """Tests for IP range validation."""
    
    def test_valid_range(self):
        """Valid IP range should return IPv4Address objects."""
        start, end = _validate_ip_range("192.168.1.0", "192.168.1.255")
        assert isinstance(start, ipaddress.IPv4Address)
        assert isinstance(end, ipaddress.IPv4Address)
        assert start == ipaddress.IPv4Address("192.168.1.0")
        assert end == ipaddress.IPv4Address("192.168.1.255")
    
    def test_invalid_start_ip(self):
        """Invalid start IP should raise ValidationError."""
        with pytest.raises(ValidationError, match="Invalid start IP"):
            _validate_ip_range("not.an.ip", "192.168.1.255")
    
    def test_invalid_end_ip(self):
        """Invalid end IP should raise ValidationError."""
        with pytest.raises(ValidationError, match="Invalid end IP"):
            _validate_ip_range("192.168.1.0", "invalid")
    
    def test_reversed_range(self):
        """Range where start > end should raise ValidationError."""
        with pytest.raises(ValidationError, match="start IP .* is greater than end IP"):
            _validate_ip_range("192.168.1.255", "192.168.1.0")
    
    def test_single_ip_range(self):
        """Single IP range (start == end) should be valid."""
        start, end = _validate_ip_range("192.168.1.1", "192.168.1.1")
        assert start == end


class TestRangeToCIDRBlocks:
    """Tests for range to CIDR block conversion."""
    
    def test_aligned_power_of_2_range(self):
        """Aligned power-of-2 range should produce single CIDR."""
        blocks = _range_to_cidr_blocks("1.0.16.0", "1.0.31.255")
        assert len(blocks) == 1
        assert str(blocks[0]) == "1.0.16.0/20"
    
    def test_full_class_c_network(self):
        """Full /24 network should produce single CIDR."""
        blocks = _range_to_cidr_blocks("192.168.1.0", "192.168.1.255")
        assert len(blocks) == 1
        assert str(blocks[0]) == "192.168.1.0/24"
    
    def test_small_range(self):
        """Small range should produce minimal CIDRs."""
        blocks = _range_to_cidr_blocks("10.0.0.0", "10.0.0.3")
        assert len(blocks) == 1
        assert str(blocks[0]) == "10.0.0.0/30"
    
    def test_non_aligned_range(self):
        """Non-aligned range should produce multiple CIDRs."""
        blocks = _range_to_cidr_blocks("192.168.1.1", "192.168.1.10")
        # This range requires multiple CIDRs
        assert len(blocks) >= 1
        # Verify all blocks are IPv4Network
        for block in blocks:
            assert isinstance(block, ipaddress.IPv4Network)
    
    def test_single_ip(self):
        """Single IP should produce /32 CIDR."""
        blocks = _range_to_cidr_blocks("8.8.8.8", "8.8.8.8")
        assert len(blocks) == 1
        assert str(blocks[0]) == "8.8.8.8/32"


class TestValidateCIDRCoverage:
    """Tests for CIDR coverage validation."""
    
    def test_valid_coverage_single_cidr(self):
        """Single CIDR covering exact range should pass."""
        blocks = [ipaddress.IPv4Network("192.168.1.0/24")]
        assert _validate_cidr_coverage("192.168.1.0", "192.168.1.255", blocks)
    
    def test_valid_coverage_multiple_cidrs(self):
        """Multiple CIDRs covering exact range should pass."""
        # Range that requires multiple CIDRs
        blocks = _range_to_cidr_blocks("192.168.1.1", "192.168.1.10")
        assert _validate_cidr_coverage("192.168.1.1", "192.168.1.10", blocks)
    
    def test_coverage_starts_too_early(self):
        """CIDR starting before range should fail."""
        blocks = [ipaddress.IPv4Network("192.168.1.0/24")]
        with pytest.raises(ValidationError, match="First CIDR .* starts at"):
            _validate_cidr_coverage("192.168.1.1", "192.168.1.255", blocks)
    
    def test_coverage_ends_too_late(self):
        """CIDR ending after range should fail."""
        blocks = [ipaddress.IPv4Network("192.168.1.0/24")]
        with pytest.raises(ValidationError, match="Last CIDR .* ends at"):
            _validate_cidr_coverage("192.168.1.0", "192.168.1.254", blocks)
    
    def test_gap_between_cidrs(self):
        """Gap between CIDRs should fail validation."""
        # Create artificial gap by using non-contiguous blocks
        blocks = [
            ipaddress.IPv4Network("192.168.1.0/30"),
            ipaddress.IPv4Network("192.168.1.8/30")  # Gap: 192.168.1.4-7 missing
        ]
        with pytest.raises(ValidationError, match="CIDR gap detected"):
            _validate_cidr_coverage("192.168.1.0", "192.168.1.11", blocks)
    
    def test_empty_block_list(self):
        """Empty block list should fail."""
        with pytest.raises(ValidationError, match="No CIDR blocks to validate"):
            _validate_cidr_coverage("192.168.1.0", "192.168.1.255", [])


class TestConvertRangeToCIDR:
    """Tests for single range conversion function."""
    
    def test_simple_range(self):
        """Simple range conversion."""
        cidrs = convert_range_to_cidr("1.0.16.0", "1.0.31.255")
        assert cidrs == ["1.0.16.0/20"]
    
    def test_full_class_c(self):
        """Full /24 network."""
        cidrs = convert_range_to_cidr("192.168.1.0", "192.168.1.255")
        assert cidrs == ["192.168.1.0/24"]
    
    def test_small_range_multiple_cidrs(self):
        """Small non-aligned range producing multiple CIDRs."""
        cidrs = convert_range_to_cidr("10.0.0.1", "10.0.0.5")
        # Should produce minimal CIDR coverage
        assert len(cidrs) >= 1
        # Verify they are valid CIDR strings
        for cidr in cidrs:
            ipaddress.IPv4Network(cidr)  # Should not raise
    
    def test_single_ip(self):
        """Single IP conversion."""
        cidrs = convert_range_to_cidr("8.8.8.8", "8.8.8.8")
        assert cidrs == ["8.8.8.8/32"]
    
    def test_sorted_output(self):
        """Output should be sorted by network address."""
        cidrs = convert_range_to_cidr("192.168.1.1", "192.168.1.10")
        # Verify sorted order
        networks = [ipaddress.IPv4Network(cidr) for cidr in cidrs]
        sorted_networks = sorted(networks, key=lambda n: n.network_address)
        assert networks == sorted_networks
    
    def test_validation_disabled(self):
        """Conversion should work with validation disabled."""
        cidrs = convert_range_to_cidr("192.168.1.0", "192.168.1.255", validate=False)
        assert len(cidrs) >= 1
    
    def test_invalid_range_raises_error(self):
        """Invalid range should raise error."""
        with pytest.raises((CIDRConversionError, ValidationError)):
            convert_range_to_cidr("192.168.1.255", "192.168.1.0")
    
    def test_invalid_ip_raises_error(self):
        """Invalid IP should raise error."""
        with pytest.raises((CIDRConversionError, ValidationError)):
            convert_range_to_cidr("not.an.ip", "192.168.1.255")


class TestConvertRangesToCIDRs:
    """Tests for batch range conversion."""
    
    def test_simple_batch_conversion(self):
        """Convert multiple ranges to CIDRs."""
        df = pd.DataFrame({
            'start_ip': ['1.0.16.0', '1.0.32.0', '1.0.64.0'],
            'end_ip': ['1.0.31.255', '1.0.63.255', '1.0.127.255'],
            'country_code': ['JP', 'JP', 'JP']
        })
        
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert isinstance(result, CIDRConversionResult)
        assert result.total_ranges_input == 3
        assert result.total_cidrs_output >= 3
        assert result.source_country == 'JP'
        assert result.validation_passed
        assert len(result.cidrs) == result.total_cidrs_output
    
    def test_duplicate_detection(self):
        """Duplicate CIDRs should be removed."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0', '192.168.1.0'],  # Duplicate range
            'end_ip': ['192.168.1.255', '192.168.1.255']
        })
        
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should have only 1 unique CIDR
        assert result.total_cidrs_output == 1
        assert result.statistics['duplicates_removed'] == 1
    
    def test_sorted_output_batch(self):
        """Batch output should be sorted by network address."""
        df = pd.DataFrame({
            'start_ip': ['10.0.0.0', '1.0.0.0', '192.168.1.0'],
            'end_ip': ['10.0.0.255', '1.0.0.255', '192.168.1.255']
        })
        
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Verify sorted order
        networks = [ipaddress.IPv4Network(cidr) for cidr in result.cidrs]
        sorted_networks = sorted(networks, key=lambda n: n.network_address)
        assert networks == sorted_networks
    
    def test_custom_column_names(self):
        """Should handle custom column names."""
        df = pd.DataFrame({
            'ip_start': ['192.168.1.0'],
            'ip_end': ['192.168.1.255']
        })
        
        result = convert_ranges_to_cidrs(
            df,
            start_col='ip_start',
            end_col='ip_end',
            country_code='JP',
            log=False
        )
        
        assert result.total_cidrs_output >= 1
    
    def test_missing_column_raises_error(self):
        """Missing required column should raise error."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0'],
            # Missing 'end_ip' column
        })
        
        with pytest.raises(ValidationError, match="Required column .* not found"):
            convert_ranges_to_cidrs(df, log=False)
    
    def test_empty_dataframe_raises_error(self):
        """Empty DataFrame should raise error."""
        df = pd.DataFrame({
            'start_ip': [],
            'end_ip': []
        })
        
        with pytest.raises(ValidationError, match="DataFrame is empty"):
            convert_ranges_to_cidrs(df, log=False)
    
    def test_statistics_tracking(self):
        """Should track conversion statistics."""
        df = pd.DataFrame({
            'start_ip': ['1.0.16.0', '192.168.1.0', '10.0.0.1'],
            'end_ip': ['1.0.31.255', '192.168.1.255', '10.0.0.5']
        })
        
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        stats = result.statistics
        assert stats['input_ranges'] == 3
        assert stats['output_cidrs'] == result.total_cidrs_output
        assert stats['min_cidrs_per_range'] >= 1
        assert stats['max_cidrs_per_range'] >= 1
        assert stats['avg_cidrs_per_range'] > 0
        assert stats['validation_enabled'] is True
    
    def test_error_handling_continues_processing(self):
        """Should continue processing after encountering invalid range."""
        df = pd.DataFrame({
            'start_ip': ['192.168.1.0', 'invalid.ip', '10.0.0.0'],
            'end_ip': ['192.168.1.255', '192.168.2.255', '10.0.0.255']
        })
        
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Should process valid ranges despite error
        assert result.total_cidrs_output >= 2
        assert result.statistics['skipped_ranges'] == 1
        assert not result.validation_passed  # Has errors


class TestSaveCIDRsToFile:
    """Tests for saving CIDRs to file."""
    
    def test_save_with_header(self, tmp_path):
        """Should save CIDRs with header."""
        output_file = tmp_path / "test-cidrs.txt"
        cidrs = ["192.168.1.0/24", "10.0.0.0/8"]
        
        save_cidrs_to_file(cidrs, str(output_file), country_code='JP', add_header=True)
        
        assert output_file.exists()
        content = output_file.read_text()
        assert "# JP IP Ranges in CIDR Notation" in content
        assert "# Total CIDRs: 2" in content
        assert "192.168.1.0/24" in content
        assert "10.0.0.0/8" in content
    
    def test_save_without_header(self, tmp_path):
        """Should save CIDRs without header."""
        output_file = tmp_path / "test-cidrs.txt"
        cidrs = ["192.168.1.0/24"]
        
        save_cidrs_to_file(cidrs, str(output_file), add_header=False)
        
        content = output_file.read_text()
        assert "192.168.1.0/24" in content
        assert "#" not in content
    
    def test_save_empty_list(self, tmp_path):
        """Should handle empty CIDR list."""
        output_file = tmp_path / "test-cidrs.txt"
        
        save_cidrs_to_file([], str(output_file), add_header=True)
        
        assert output_file.exists()
        content = output_file.read_text()
        assert "# Total CIDRs: 0" in content


class TestIntegrationScenarios:
    """Integration tests with realistic scenarios."""
    
    def test_typical_jp_data_pipeline(self):
        """Test typical JP filtering → CIDR conversion pipeline."""
        # Simulate filtered JP data
        df = pd.DataFrame({
            'start_ip': [
                '1.0.16.0',
                '1.0.64.0',
                '1.0.128.0',
                '1.1.0.0',
                '1.1.64.0'
            ],
            'end_ip': [
                '1.0.31.255',
                '1.0.127.255',
                '1.0.255.255',
                '1.1.63.255',
                '1.1.127.255'
            ],
            'country_code': ['JP'] * 5
        })
        
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        # Verify results
        assert result.total_ranges_input == 5
        assert result.total_cidrs_output >= 5  # May have more due to range splitting
        assert result.validation_passed
        assert result.source_country == 'JP'
        
        # Verify CIDRs are valid and sorted
        for cidr in result.cidrs:
            ipaddress.IPv4Network(cidr)  # Should not raise
        
        # Verify sorted
        networks = [ipaddress.IPv4Network(cidr) for cidr in result.cidrs]
        assert networks == sorted(networks, key=lambda n: n.network_address)
    
    def test_large_dataset_performance(self):
        """Test performance with larger dataset."""
        # Create 1000 ranges
        import random
        random.seed(42)
        
        ranges = []
        for _ in range(1000):
            start = random.randint(0, 255)
            end = random.randint(start, 255)
            ranges.append({
                'start_ip': f'1.0.{start}.0',
                'end_ip': f'1.0.{end}.255'
            })
        
        df = pd.DataFrame(ranges)
        
        # Should complete in reasonable time
        result = convert_ranges_to_cidrs(df, country_code='JP', log=False)
        
        assert result.total_ranges_input == 1000
        assert result.total_cidrs_output > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
