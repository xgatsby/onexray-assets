"""
Unit tests for normalize_geoip.py script

Tests the GeoIP normalization pipeline integration.
"""

import sys
from pathlib import Path

import pytest

# Add scripts directory to path
scripts_dir = Path(__file__).parent.parent.parent / "scripts" / "jp"
sys.path.insert(0, str(scripts_dir))

from normalize_geoip import (
    NormalizedGeoIP,
    NormalizationError,
    normalize_geoip,
    _standardize_dataframe_columns
)

import pandas as pd


class TestStandardizeColumns:
    """Test DataFrame column standardization."""
    
    def test_standardize_ip_range_columns(self):
        """Should convert ip_range_start/end to start_ip/end_ip."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255'],
            'country_code': ['JP', 'JP']
        })
        
        result = _standardize_dataframe_columns(df)
        
        assert 'start_ip' in result.columns
        assert 'end_ip' in result.columns
        assert 'ip_range_start' not in result.columns
        assert 'ip_range_end' not in result.columns
    
    def test_keep_standard_columns_unchanged(self):
        """Should keep start_ip/end_ip columns as-is."""
        df = pd.DataFrame({
            'start_ip': ['1.0.0.0', '2.0.0.0'],
            'end_ip': ['1.0.0.255', '2.0.0.255'],
            'country_code': ['JP', 'JP']
        })
        
        result = _standardize_dataframe_columns(df)
        
        assert 'start_ip' in result.columns
        assert 'end_ip' in result.columns
        # Should be unchanged
        assert list(result.columns) == list(df.columns)
    
    def test_preserve_other_columns(self):
        """Should preserve columns that don't need renaming."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0'],
            'ip_range_end': ['1.0.0.255'],
            'country_code': ['JP'],
            'extra_column': ['test']
        })
        
        result = _standardize_dataframe_columns(df)
        
        assert 'extra_column' in result.columns
        assert result['extra_column'].iloc[0] == 'test'


class TestNormalizeGeoIP:
    """Test the complete normalization pipeline."""
    
    def test_integration_with_real_database(self):
        """Integration test with real DB-IP database."""
        # Use the known local database
        input_path = Path(r"d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv")
        
        if not input_path.exists():
            pytest.skip(f"Database not found: {input_path}")
        
        # Create temporary output path
        output_path = Path(__file__).parent.parent.parent / "build" / "jp" / "normalized" / "test-output.txt"
        
        # Run normalization
        result = normalize_geoip(
            input_path=input_path,
            output_path=output_path,
            country_code="JP",
            validate=True
        )
        
        # Verify result structure
        assert isinstance(result, NormalizedGeoIP)
        assert result.country_code == "JP"
        assert result.total_input_entries > 0
        assert result.total_jp_entries > 0
        assert result.total_cidrs > 0
        assert result.validation_passed is True
        
        # Verify output file exists
        assert output_path.exists()
        
        # Verify output file has content
        content = output_path.read_text()
        lines = content.strip().split('\n')
        
        # Should have header + CIDR entries
        assert len(lines) > 4  # At least header + some entries
        
        # First few lines should be comments
        assert lines[0].startswith('#')
        assert 'JP IP Ranges' in lines[0]
        
        # Should have actual CIDR entries (not comments)
        cidr_lines = [line for line in lines if not line.startswith('#') and line.strip()]
        assert len(cidr_lines) == result.total_cidrs
        
        # Verify provenance information
        assert result.source_database == str(input_path)
        assert result.normalized_at is not None
        assert result.statistics is not None
        assert result.provenance is not None
        
        # Verify statistics structure
        assert 'pipeline' in result.statistics
        assert 'parse' in result.statistics
        assert 'filter' in result.statistics
        assert 'cidr_conversion' in result.statistics
        assert 'output' in result.statistics
        
        # Verify provenance structure
        assert 'source' in result.provenance
        assert 'pipeline' in result.provenance
        assert 'components' in result.provenance
        
        # Clean up test output
        if output_path.exists():
            output_path.unlink()
    
    def test_nonexistent_input_raises_error(self):
        """Should raise error for nonexistent input file."""
        input_path = Path("/nonexistent/database.csv")
        output_path = Path("/tmp/output.txt")
        
        with pytest.raises(Exception):  # Will be NormalizationError or ParseError
            normalize_geoip(
                input_path=input_path,
                output_path=output_path
            )
    
    def test_custom_provenance_parameters(self):
        """Should correctly handle custom provenance parameters."""
        input_path = Path(r"d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv")
        
        if not input_path.exists():
            pytest.skip(f"Database not found: {input_path}")
        
        output_path = Path(__file__).parent.parent.parent / "build" / "jp" / "normalized" / "test-provenance.txt"
        
        # Run with custom provenance
        result = normalize_geoip(
            input_path=input_path,
            output_path=output_path,
            country_code="JP",
            validate=True,
            source_checksum="abc123test",
            snapshot_date="2024-12"
        )
        
        # Verify custom provenance is recorded
        assert result.source_checksum == "abc123test"
        assert result.snapshot_date == "2024-12"
        assert result.provenance['source']['checksum'] == "abc123test"
        assert result.provenance['source']['snapshot_date'] == "2024-12"
        
        # Clean up
        if output_path.exists():
            output_path.unlink()


class TestNormalizedGeoIPDataclass:
    """Test NormalizedGeoIP dataclass structure."""
    
    def test_dataclass_creation(self):
        """Should create valid NormalizedGeoIP instance."""
        result = NormalizedGeoIP(
            output_file="/path/to/output.txt",
            total_input_entries=1000,
            total_jp_entries=100,
            total_cidrs=120,
            duplicates_removed=5,
            ipv6_rejected=10,
            country_code="JP",
            source_database="/path/to/source.csv",
            source_checksum="abc123",
            snapshot_date="2024-12",
            normalized_at="2024-12-14T13:00:00Z",
            validation_passed=True,
            statistics={'test': 'data'},
            provenance={'test': 'data'}
        )
        
        assert result.output_file == "/path/to/output.txt"
        assert result.country_code == "JP"
        assert result.total_input_entries == 1000
        assert result.total_jp_entries == 100
        assert result.total_cidrs == 120
        assert result.validation_passed is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
