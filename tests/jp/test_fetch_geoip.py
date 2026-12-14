"""
Unit tests for DB-IP GeoIP fetcher module (local file version).

Tests cover:
- Configuration loading
- Snapshot date extraction
- SHA256 checksum calculation
- Local file copying
- FetchResult creation
- Main fetch function integration
"""

import hashlib
import gzip
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, mock_open, MagicMock
import os

import pandas as pd
import pytest

from scripts.jp.fetch_geoip import (
    FetchResult,
    FetchError,
    ParseError,
    ParseResult,
    FilterResult,
    _load_sources_config,
    _extract_snapshot_date,
    _calculate_sha256,
    _copy_local_file,
    _is_ipv6,
    parse_dbip_csv,
    filter_jp_entries,
    fetch_dbip_geoip
)


class TestSnapshotDateExtraction:
    """Test snapshot date extraction from DB-IP filenames."""
    
    def test_extract_valid_snapshot_date(self):
        """Should extract YYYY-MM format from standard DB-IP filename."""
        filename = "dbip-country-lite-2024-01.csv.gz"
        result = _extract_snapshot_date(filename)
        assert result == "2024-01"
    
    def test_extract_different_months(self):
        """Should extract dates from different months."""
        filenames_and_dates = [
            ("dbip-country-lite-2024-12.csv.gz", "2024-12"),
            ("dbip-country-lite-2023-06.csv", "2023-06"),
            ("dbip-country-lite-2025-03.csv.gz", "2025-03"),
        ]
        for filename, expected_date in filenames_and_dates:
            assert _extract_snapshot_date(filename) == expected_date
    
    def test_extract_no_date_in_filename(self):
        """Should return None if no date pattern found."""
        filename = "geolocationDBIPv4.csv"
        result = _extract_snapshot_date(filename)
        assert result is None
    
    def test_extract_malformed_date(self):
        """Should return None if date format is incorrect."""
        filename = "dbip-country-lite-24-01.csv"
        result = _extract_snapshot_date(filename)
        assert result is None
    
    def test_extract_with_path(self):
        """Should extract date from full path."""
        filepath = "/some/path/dbip-country-lite-2024-05.csv"
        result = _extract_snapshot_date(filepath)
        assert result == "2024-05"
    
    def test_extract_no_csv_extension(self):
        """Should return None if pattern exists but not in .csv file."""
        filename = "dbip-2024-01.txt"
        result = _extract_snapshot_date(filename)
        assert result is None


class TestChecksumCalculation:
    """Test SHA256 checksum calculation."""
    
    def test_calculate_checksum_simple_file(self):
        """Should calculate correct SHA256 for simple file."""
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            test_data = b"Hello, World!"
            f.write(test_data)
            temp_path = Path(f.name)
        
        try:
            # Calculate expected checksum
            expected = hashlib.sha256(test_data).hexdigest()
            
            # Test function
            result = _calculate_sha256(temp_path)
            
            assert result == expected
            assert len(result) == 64  # SHA256 is 64 hex characters
            assert result == result.lower()  # Should be lowercase
        finally:
            temp_path.unlink()
    
    def test_calculate_checksum_empty_file(self):
        """Should handle empty file correctly."""
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            temp_path = Path(f.name)
        
        try:
            expected = hashlib.sha256(b"").hexdigest()
            result = _calculate_sha256(temp_path)
            assert result == expected
        finally:
            temp_path.unlink()
    
    def test_calculate_checksum_large_file(self):
        """Should handle large files with chunked reading."""
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            # Create a file larger than read buffer (65536 bytes)
            test_data = b"X" * 100000
            f.write(test_data)
            temp_path = Path(f.name)
        
        try:
            expected = hashlib.sha256(test_data).hexdigest()
            result = _calculate_sha256(temp_path)
            assert result == expected
        finally:
            temp_path.unlink()
    
    def test_calculate_checksum_binary_data(self):
        """Should handle binary data correctly."""
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            # Write various binary data
            test_data = bytes(range(256))
            f.write(test_data)
            temp_path = Path(f.name)
        
        try:
            expected = hashlib.sha256(test_data).hexdigest()
            result = _calculate_sha256(temp_path)
            assert result == expected
        finally:
            temp_path.unlink()
    
    def test_calculate_checksum_csv_like_data(self):
        """Should handle CSV-like data correctly."""
        with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
            test_data = b"start_ip,end_ip,country\n1.0.0.0,1.0.0.255,JP\n"
            f.write(test_data)
            temp_path = Path(f.name)
        
        try:
            expected = hashlib.sha256(test_data).hexdigest()
            result = _calculate_sha256(temp_path)
            assert result == expected
        finally:
            temp_path.unlink()


class TestLocalFileCopy:
    """Test local file copying functionality."""
    
    def test_copy_file_success(self):
        """Should successfully copy file to output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file
            source_path = Path(tmpdir) / "source.csv"
            source_path.write_text("test,data\n1,2\n")
            
            # Define output path
            output_path = Path(tmpdir) / "output" / "destination.csv"
            
            # Copy file
            _copy_local_file(source_path, output_path)
            
            # Verify
            assert output_path.exists()
            assert output_path.read_text() == "test,data\n1,2\n"
            assert output_path.stat().st_size == source_path.stat().st_size
    
    def test_copy_file_creates_parent_directory(self):
        """Should create parent directories if they don't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file
            source_path = Path(tmpdir) / "source.csv"
            source_path.write_bytes(b"test data")
            
            # Define output path with nested directories
            output_path = Path(tmpdir) / "level1" / "level2" / "level3" / "file.csv"
            
            # Copy file
            _copy_local_file(source_path, output_path)
            
            # Verify
            assert output_path.exists()
            assert output_path.parent.exists()
            assert output_path.read_bytes() == b"test data"
    
    def test_copy_file_source_not_found(self):
        """Should raise FetchError if source file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source_path = Path(tmpdir) / "nonexistent.csv"
            output_path = Path(tmpdir) / "output.csv"
            
            with pytest.raises(FetchError, match="Source file not found"):
                _copy_local_file(source_path, output_path)
    
    def test_copy_file_source_is_directory(self):
        """Should raise FetchError if source path is a directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source_path = Path(tmpdir) / "source_dir"
            source_path.mkdir()
            output_path = Path(tmpdir) / "output.csv"
            
            with pytest.raises(FetchError, match="Source path is not a file"):
                _copy_local_file(source_path, output_path)
    
    def test_copy_file_preserves_metadata(self):
        """Should preserve file metadata during copy."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file
            source_path = Path(tmpdir) / "source.csv"
            source_path.write_bytes(b"test data")
            
            # Get original modification time
            original_mtime = source_path.stat().st_mtime
            
            # Define output path
            output_path = Path(tmpdir) / "output.csv"
            
            # Copy file
            _copy_local_file(source_path, output_path)
            
            # Verify metadata preserved (copy2 preserves metadata)
            assert abs(output_path.stat().st_mtime - original_mtime) < 1.0
    
    def test_copy_file_large_file(self):
        """Should handle large file copy."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create large source file (1 MB)
            source_path = Path(tmpdir) / "large.csv"
            test_data = b"X" * (1024 * 1024)
            source_path.write_bytes(test_data)
            
            output_path = Path(tmpdir) / "output" / "large.csv"
            
            # Copy file
            _copy_local_file(source_path, output_path)
            
            # Verify
            assert output_path.exists()
            assert output_path.stat().st_size == len(test_data)
            assert output_path.read_bytes() == test_data
    
    @patch('scripts.jp.fetch_geoip.shutil.copy2')
    def test_copy_file_permission_error(self, mock_copy):
        """Should raise FetchError on permission denied."""
        mock_copy.side_effect = PermissionError("Permission denied")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            source_path = Path(tmpdir) / "source.csv"
            source_path.write_text("test")
            output_path = Path(tmpdir) / "output.csv"
            
            with pytest.raises(FetchError, match="Permission denied while copying file"):
                _copy_local_file(source_path, output_path)
    
    @patch('scripts.jp.fetch_geoip.shutil.copy2')
    def test_copy_file_os_error(self, mock_copy):
        """Should raise FetchError on OS error."""
        mock_copy.side_effect = OSError("Disk full")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            source_path = Path(tmpdir) / "source.csv"
            source_path.write_text("test")
            output_path = Path(tmpdir) / "output.csv"
            
            with pytest.raises(FetchError, match="Failed to copy file"):
                _copy_local_file(source_path, output_path)


class TestConfigurationLoading:
    """Test configuration file loading."""
    
    def test_load_valid_config(self):
        """Should load valid YAML configuration."""
        config_yaml = """
version: "1.0"
geoip:
  primary:
    name: "DB-IP"
    local_path: "d:/Database/geolocationDBIPv4.csv"
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False, encoding='utf-8') as f:
            f.write(config_yaml)
            temp_path = Path(f.name)
        
        try:
            config = _load_sources_config(temp_path)
            assert config['version'] == "1.0"
            assert config['geoip']['primary']['name'] == "DB-IP"
            assert 'geolocationDBIPv4.csv' in config['geoip']['primary']['local_path']
        finally:
            temp_path.unlink()
    
    def test_load_config_with_nested_structure(self):
        """Should load complex nested YAML configuration."""
        config_yaml = """
version: "1.0"
geoip:
  primary:
    name: "DB-IP"
    local_path: "/path/to/db.csv"
  validators:
    - name: "IP66"
      path: "/path/to/ip66.mmdb"
    - name: "GeoLite2"
      path: "/path/to/geolite2.mmdb"
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False, encoding='utf-8') as f:
            f.write(config_yaml)
            temp_path = Path(f.name)
        
        try:
            config = _load_sources_config(temp_path)
            assert len(config['geoip']['validators']) == 2
            assert config['geoip']['validators'][0]['name'] == "IP66"
        finally:
            temp_path.unlink()
    
    def test_load_nonexistent_config(self):
        """Should raise FetchError if config file doesn't exist."""
        with pytest.raises(FetchError, match="Failed to load configuration"):
            _load_sources_config(Path("/nonexistent/path/config.yml"))
    
    def test_load_invalid_yaml(self):
        """Should raise FetchError if YAML is malformed."""
        config_yaml = """
version: "1.0"
geoip:
  primary:
    name: "DB-IP
    # Missing closing quote - invalid YAML
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False, encoding='utf-8') as f:
            f.write(config_yaml)
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(FetchError, match="Failed to load configuration"):
                _load_sources_config(temp_path)
        finally:
            temp_path.unlink()
    
    def test_load_empty_config(self):
        """Should load empty YAML file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False, encoding='utf-8') as f:
            f.write("")
            temp_path = Path(f.name)
        
        try:
            config = _load_sources_config(temp_path)
            assert config is None  # Empty YAML returns None
        finally:
            temp_path.unlink()
    
    @patch('builtins.open', side_effect=PermissionError("Access denied"))
    def test_load_config_permission_error(self, mock_open_func):
        """Should raise FetchError on permission error."""
        with pytest.raises(FetchError, match="Failed to load configuration"):
            _load_sources_config(Path("/some/path/config.yml"))


class TestFetchResult:
    """Test FetchResult dataclass."""
    
    def test_fetch_result_creation(self):
        """Should create FetchResult with all required fields."""
        result = FetchResult(
            timestamp="2024-01-15T10:30:00Z",
            url="d:/Database/geolocationDBIPv4.csv",
            file_path="/output/geolocationDBIPv4.csv",
            file_size=1024,
            snapshot_date="2024-01",
            checksum="a" * 64
        )
        
        assert result.timestamp == "2024-01-15T10:30:00Z"
        assert result.url == "d:/Database/geolocationDBIPv4.csv"
        assert result.file_path == "/output/geolocationDBIPv4.csv"
        assert result.file_size == 1024
        assert result.snapshot_date == "2024-01"
        assert result.checksum == "a" * 64
    
    def test_fetch_result_with_unknown_snapshot(self):
        """Should handle unknown snapshot date."""
        result = FetchResult(
            timestamp="2024-01-15T10:30:00Z",
            url="d:/Database/geolocationDBIPv4.csv",
            file_path="/output/geolocationDBIPv4.csv",
            file_size=2048,
            snapshot_date="unknown",
            checksum="b" * 64
        )
        
        assert result.snapshot_date == "unknown"
    
    def test_fetch_result_field_types(self):
        """Should maintain correct field types."""
        result = FetchResult(
            timestamp="2024-01-15T10:30:00Z",
            url="file://local/path.csv",
            file_path="/output/path.csv",
            file_size=12345,
            snapshot_date="2024-01",
            checksum="c" * 64
        )
        
        assert isinstance(result.timestamp, str)
        assert isinstance(result.url, str)
        assert isinstance(result.file_path, str)
        assert isinstance(result.file_size, int)
        assert isinstance(result.snapshot_date, str)
        assert isinstance(result.checksum, str)


class TestFetchDbipGeoip:
    """Integration tests for the main fetch function."""
    
    def test_fetch_success_with_explicit_path(self):
        """Should successfully fetch when local_db_path is provided."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file
            source_file = Path(tmpdir) / "dbip-country-lite-2024-01.csv"
            test_data = b"start_ip,end_ip,country\n1.0.0.0,1.0.0.255,JP\n"
            source_file.write_bytes(test_data)
            
            # Create config
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("version: '1.0'\ngeoip:\n  primary:\n    name: 'DB-IP'\n")
            
            # Define output directory
            output_dir = Path(tmpdir) / "output"
            
            # Execute fetch
            result = fetch_dbip_geoip(
                config_path=config_path,
                output_dir=output_dir,
                local_db_path=source_file
            )
            
            # Verify result
            assert isinstance(result, FetchResult)
            assert result.snapshot_date == "2024-01"
            assert result.file_size == len(test_data)
            assert len(result.checksum) == 64
            assert str(source_file) in result.url
            assert "2024-01.csv" in result.file_path
            assert Path(result.file_path).exists()
    
    def test_fetch_success_with_config_path(self):
        """Should successfully fetch using path from config."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file
            source_file = Path(tmpdir) / "geolocationDBIPv4.csv"
            test_data = b"start_ip,end_ip,country\n2.0.0.0,2.0.0.255,JP\n"
            source_file.write_bytes(test_data)
            
            # Create config with local_path
            config_path = Path(tmpdir) / "sources.yml"
            config_yaml = f"""
version: "1.0"
geoip:
  primary:
    name: "DB-IP"
    local_path: "{str(source_file).replace(chr(92), '/')}"
"""
            config_path.write_text(config_yaml, encoding='utf-8')
            
            # Define output directory
            output_dir = Path(tmpdir) / "output"
            
            # Execute fetch
            result = fetch_dbip_geoip(
                config_path=config_path,
                output_dir=output_dir
            )
            
            # Verify result
            assert isinstance(result, FetchResult)
            assert result.snapshot_date == "unknown"  # No date in filename
            assert result.file_size == len(test_data)
            assert Path(result.file_path).exists()
    
    def test_fetch_missing_source_file(self):
        """Should raise FetchError if source file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("version: '1.0'\ngeoip:\n  primary:\n    name: 'DB-IP'\n")
            
            nonexistent_file = Path(tmpdir) / "nonexistent.csv"
            
            with pytest.raises(FetchError, match="Local database file not found"):
                fetch_dbip_geoip(
                    config_path=config_path,
                    local_db_path=nonexistent_file
                )
    
    def test_fetch_invalid_config(self):
        """Should raise FetchError if config is invalid."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("invalid: yaml: structure")
            
            source_file = Path(tmpdir) / "test.csv"
            source_file.write_text("test")
            
            with pytest.raises(FetchError, match="Failed to load configuration"):
                fetch_dbip_geoip(
                    config_path=config_path,
                    local_db_path=source_file
                )
    
    def test_fetch_calculates_correct_checksum(self):
        """Should calculate correct checksum for fetched file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file
            source_file = Path(tmpdir) / "test.csv"
            test_data = b"test data for checksum"
            source_file.write_bytes(test_data)
            
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("version: '1.0'\ngeoip:\n  primary:\n    name: 'DB-IP'\n")
            
            output_dir = Path(tmpdir) / "output"
            
            # Execute fetch
            result = fetch_dbip_geoip(
                config_path=config_path,
                output_dir=output_dir,
                local_db_path=source_file
            )
            
            # Calculate expected checksum
            expected_checksum = hashlib.sha256(test_data).hexdigest()
            
            # Verify checksum matches
            assert result.checksum == expected_checksum
    
    def test_fetch_preserves_filename(self):
        """Should preserve original filename in output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source file with specific name
            source_file = Path(tmpdir) / "dbip-country-lite-2024-06.csv.gz"
            source_file.write_bytes(b"test data")
            
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("version: '1.0'\ngeoip:\n  primary:\n    name: 'DB-IP'\n")
            
            output_dir = Path(tmpdir) / "output"
            
            # Execute fetch
            result = fetch_dbip_geoip(
                config_path=config_path,
                output_dir=output_dir,
                local_db_path=source_file
            )
            
            # Verify filename preserved
            assert "dbip-country-lite-2024-06.csv.gz" in result.file_path
            assert Path(result.file_path).name == "dbip-country-lite-2024-06.csv.gz"
    
    def test_fetch_timestamp_format(self):
        """Should generate timestamp in ISO 8601 format with Z suffix."""
        with tempfile.TemporaryDirectory() as tmpdir:
            source_file = Path(tmpdir) / "test.csv"
            source_file.write_bytes(b"test")
            
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("version: '1.0'\ngeoip:\n  primary:\n    name: 'DB-IP'\n")
            
            output_dir = Path(tmpdir) / "output"
            
            result = fetch_dbip_geoip(
                config_path=config_path,
                output_dir=output_dir,
                local_db_path=source_file
            )
            
            # Verify timestamp format
            assert result.timestamp.endswith('Z')
            assert 'T' in result.timestamp
            # Basic ISO 8601 format check
            assert len(result.timestamp) >= 20
    
    @patch('scripts.jp.fetch_geoip._copy_local_file')
    def test_fetch_handles_copy_failure(self, mock_copy):
        """Should propagate FetchError from copy operation."""
        mock_copy.side_effect = FetchError("Copy failed")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            source_file = Path(tmpdir) / "test.csv"
            source_file.write_bytes(b"test")
            
            config_path = Path(tmpdir) / "sources.yml"
            config_path.write_text("version: '1.0'\ngeoip:\n  primary:\n    name: 'DB-IP'\n")
            
            with pytest.raises(FetchError, match="Copy failed"):
                fetch_dbip_geoip(
                    config_path=config_path,
                    local_db_path=source_file
                )



class TestParseDbipCsv:
    """Test CSV parsing functionality."""
    
    def test_parse_simple_csv(self):
        """Should successfully parse a simple CSV file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("2.0.0.0,2.0.0.255,US\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert isinstance(result, ParseResult)
            assert result.total_entries == 2
            assert len(result.entries) == 2
            assert 'ip_range_start' in result.entries.columns
            assert 'ip_range_end' in result.entries.columns
            assert 'country_code' in result.entries.columns
            assert result.entries['country_code'].iloc[0] == 'JP'
            assert result.entries['country_code'].iloc[1] == 'US'
            assert str(temp_path) in result.source_file
        finally:
            temp_path.unlink()
    
    def test_parse_csv_with_whitespace_columns(self):
        """Should handle column names with leading/trailing whitespace."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write(" ip_range_start , ip_range_end , country_code \n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert result.total_entries == 1
            # Columns should be normalized (whitespace stripped)
            assert 'ip_range_start' in result.entries.columns
            assert 'ip_range_end' in result.entries.columns
            assert 'country_code' in result.entries.columns
        finally:
            temp_path.unlink()
    
    def test_parse_csv_case_insensitive_columns(self):
        """Should handle different case variations of column names."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("IP_RANGE_START,IP_RANGE_END,COUNTRY_CODE\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert result.total_entries == 1
            # Columns should be normalized to lowercase
            assert 'ip_range_start' in result.entries.columns
            assert 'ip_range_end' in result.entries.columns
            assert 'country_code' in result.entries.columns
        finally:
            temp_path.unlink()
    
    def test_parse_csv_with_extra_columns(self):
        """Should handle CSV with additional columns beyond required ones."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code,city,region\n")
            f.write("1.0.0.0,1.0.0.255,JP,Tokyo,Kanto\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert result.total_entries == 1
            # Required columns should be present
            assert 'ip_range_start' in result.entries.columns
            assert 'ip_range_end' in result.entries.columns
            assert 'country_code' in result.entries.columns
            # Extra columns should also be present
            assert 'city' in result.entries.columns
            assert 'region' in result.entries.columns
        finally:
            temp_path.unlink()
    
    def test_parse_gzipped_csv(self):
        """Should automatically handle gzip-compressed CSV files."""
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.csv.gz', delete=False) as f:
            csv_content = b"ip_range_start,ip_range_end,country_code\n1.0.0.0,1.0.0.255,JP\n"
            f.write(gzip.compress(csv_content))
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert result.total_entries == 1
            assert 'ip_range_start' in result.entries.columns
            assert result.entries['country_code'].iloc[0] == 'JP'
        finally:
            temp_path.unlink()
    
    def test_parse_csv_missing_required_column(self):
        """Should raise ParseError if required columns are missing."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            # Missing 'country_code' column
            f.write("ip_range_start,ip_range_end\n")
            f.write("1.0.0.0,1.0.0.255\n")
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ParseError, match="Missing required columns"):
                parse_dbip_csv(temp_path)
        finally:
            temp_path.unlink()
    
    def test_parse_csv_missing_multiple_columns(self):
        """Should list all missing required columns in error."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            # Only has country_code
            f.write("country_code\n")
            f.write("JP\n")
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ParseError) as exc_info:
                parse_dbip_csv(temp_path)
            
            error_msg = str(exc_info.value)
            assert "Missing required columns" in error_msg
            assert "ip_range_start" in error_msg
            assert "ip_range_end" in error_msg
        finally:
            temp_path.unlink()
    
    def test_parse_csv_custom_required_columns(self):
        """Should validate custom required columns when specified."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("start_ip,end_ip,country\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            # Specify custom required columns
            result = parse_dbip_csv(
                temp_path,
                required_columns=['start_ip', 'end_ip', 'country']
            )
            
            assert result.total_entries == 1
            assert 'start_ip' in result.entries.columns
            assert 'end_ip' in result.entries.columns
            assert 'country' in result.entries.columns
        finally:
            temp_path.unlink()
    
    def test_parse_csv_file_not_found(self):
        """Should raise ParseError if CSV file doesn't exist."""
        nonexistent_path = Path("/nonexistent/file.csv")
        
        with pytest.raises(ParseError, match="CSV file not found"):
            parse_dbip_csv(nonexistent_path)
    
    def test_parse_csv_path_is_directory(self):
        """Should raise ParseError if path is a directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dir_path = Path(tmpdir)
            
            with pytest.raises(ParseError, match="Path is not a file"):
                parse_dbip_csv(dir_path)
    
    def test_parse_empty_csv(self):
        """Should raise ParseError if CSV file is empty."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            # Write nothing
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ParseError, match="CSV file is empty"):
                parse_dbip_csv(temp_path)
        finally:
            temp_path.unlink()
    
    def test_parse_csv_only_header(self):
        """Should handle CSV with only header row (no data)."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert result.total_entries == 0
            assert len(result.entries) == 0
            assert 'ip_range_start' in result.entries.columns
        finally:
            temp_path.unlink()
    
    def test_parse_csv_malformed_data(self):
        """Should raise ParseError for malformed CSV data with inconsistent columns."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            # Inconsistent number of columns
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255\n")  # Missing country_code
            f.write("2.0.0.0,2.0.0.255,US,extra_field\n")  # Extra field
            temp_path = Path(f.name)
        
        try:
            # pandas will raise ParserError for inconsistent column counts
            with pytest.raises(ParseError, match="Failed to parse CSV file"):
                parse_dbip_csv(temp_path)
        finally:
            temp_path.unlink()
    
    def test_parse_invalid_gzip_file(self):
        """Should raise ParseError for invalid gzip file."""
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.csv.gz', delete=False) as f:
            # Write plain text instead of gzipped data
            f.write(b"ip_range_start,ip_range_end,country_code\n")
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ParseError, match="Invalid gzip file|Failed to read CSV file"):
                parse_dbip_csv(temp_path)
        finally:
            temp_path.unlink()
    
    def test_parse_csv_large_file(self):
        """Should handle larger CSV files efficiently."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            # Write 1000 entries
            for i in range(1000):
                f.write(f"{i}.0.0.0,{i}.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert result.total_entries == 1000
            assert len(result.entries) == 1000
            assert all(result.entries['country_code'] == 'JP')
        finally:
            temp_path.unlink()
    
    def test_parse_csv_dataframe_access(self):
        """Should provide access to parsed data as pandas DataFrame."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            f.write("2.0.0.0,2.0.0.255,US\n")
            f.write("3.0.0.0,3.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            # Should be able to filter and query the DataFrame
            jp_entries = result.entries[result.entries['country_code'] == 'JP']
            assert len(jp_entries) == 2
            
            us_entries = result.entries[result.entries['country_code'] == 'US']
            assert len(us_entries) == 1
            
            # Verify DataFrame operations work
            assert isinstance(result.entries, pd.DataFrame)
            assert result.entries.shape == (3, 3)
        finally:
            temp_path.unlink()
    
    def test_parse_csv_mixed_case_data(self):
        """Should preserve data values (not normalize them)."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,jp\n")  # lowercase country code
            f.write("2.0.0.0,2.0.0.255,JP\n")  # uppercase country code
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            # Data values should be preserved as-is
            assert result.entries['country_code'].iloc[0] == 'jp'
            assert result.entries['country_code'].iloc[1] == 'JP'
        finally:
            temp_path.unlink()
    
    def test_parse_result_dataclass(self):
        """Should create ParseResult with correct attributes."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            f.write("ip_range_start,ip_range_end,country_code\n")
            f.write("1.0.0.0,1.0.0.255,JP\n")
            temp_path = Path(f.name)
        
        try:
            result = parse_dbip_csv(temp_path)
            
            assert isinstance(result, ParseResult)
            assert hasattr(result, 'entries')
            assert hasattr(result, 'total_entries')
            assert hasattr(result, 'source_file')
            assert isinstance(result.entries, pd.DataFrame)
            assert isinstance(result.total_entries, int)
            assert isinstance(result.source_file, str)
        finally:
            temp_path.unlink()



class TestCsvParserIntegration:
    """Integration tests for CSV parser with realistic data."""
    
    def test_parse_sample_dbip_csv(self):
        """Should parse sample DB-IP CSV file successfully."""
        # Use the sample fixture file
        fixture_path = Path(__file__).parent / "fixtures" / "sample_dbip.csv"
        
        result = parse_dbip_csv(fixture_path)
        
        assert result.total_entries == 5
        assert len(result.entries) == 5
        
        # Verify all required columns present
        assert 'ip_range_start' in result.entries.columns
        assert 'ip_range_end' in result.entries.columns
        assert 'country_code' in result.entries.columns
        
        # Filter for Japan entries
        jp_entries = result.entries[result.entries['country_code'] == 'JP']
        assert len(jp_entries) == 3
        
        # Verify specific Japan IPs
        jp_starts = jp_entries['ip_range_start'].tolist()
        assert '1.0.0.0' in jp_starts
        assert '1.0.2.0' in jp_starts
        assert '133.1.0.0' in jp_starts
    
    def test_parse_and_filter_japan_entries(self):
        """Should successfully filter Japan entries from parsed CSV."""
        fixture_path = Path(__file__).parent / "fixtures" / "sample_dbip.csv"
        
        result = parse_dbip_csv(fixture_path)
        
        # Filter for JP country code
        jp_df = result.entries[result.entries['country_code'] == 'JP']
        
        # Verify we can access IP range data
        assert len(jp_df) == 3
        for _, row in jp_df.iterrows():
            assert row['country_code'] == 'JP'
            assert isinstance(row['ip_range_start'], str)
            assert isinstance(row['ip_range_end'], str)
            # Basic IP format check
            assert '.' in row['ip_range_start']
            assert '.' in row['ip_range_end']
    
    def test_parse_gzipped_sample_dbip(self):
        """Should parse gzipped sample DB-IP CSV file successfully."""
        fixture_path = Path(__file__).parent / "fixtures" / "sample_dbip.csv.gz"
        
        # Skip test if gzipped file doesn't exist
        if not fixture_path.exists():
            pytest.skip("Gzipped sample file not found")
        
        result = parse_dbip_csv(fixture_path)
        
        # Should have same results as uncompressed version
        assert result.total_entries == 5
        
        jp_entries = result.entries[result.entries['country_code'] == 'JP']
        assert len(jp_entries) == 3


class TestIsIPv6:
    """Test IPv6 detection helper function."""
    
    def test_ipv4_format(self):
        """Should return False for IPv4 addresses."""
        ipv4_addresses = [
            "1.0.0.0",
            "192.168.1.1",
            "10.0.0.1",
            "255.255.255.255",
            "8.8.8.8"
        ]
        for ip in ipv4_addresses:
            assert _is_ipv6(ip) is False, f"Expected {ip} to be identified as IPv4"
    
    def test_ipv6_format(self):
        """Should return True for IPv6 addresses."""
        ipv6_addresses = [
            "2001:db8::1",
            "::1",
            "fe80::1",
            "2001:0db8:0000:0000:0000:0000:0000:0001",
            "2001:db8:85a3::8a2e:370:7334"
        ]
        for ip in ipv6_addresses:
            assert _is_ipv6(ip) is True, f"Expected {ip} to be identified as IPv6"
    
    def test_empty_string(self):
        """Should return False for empty string (no colons)."""
        assert _is_ipv6("") is False
    
    def test_malformed_addresses(self):
        """Should handle malformed addresses based on presence of colon."""
        # Contains colon -> treated as IPv6
        assert _is_ipv6("not:an:ip") is True
        # No colon -> treated as IPv4
        assert _is_ipv6("not.an.ip") is False


class TestFilterJpEntries:
    """Test JP country code filtering functionality."""
    
    def test_filter_jp_only(self):
        """Should filter to include only JP entries."""
        # Create test data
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
        
        # Execute filter
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Verify results
        assert filter_result.total_input == 3
        assert filter_result.total_output == 2
        assert filter_result.filtered_count == 1
        assert filter_result.ipv6_rejected == 0
        assert filter_result.country_code == "JP"
        assert len(filter_result.entries) == 2
        assert all(filter_result.entries['country_code'] == 'JP')
    
    def test_filter_case_insensitive(self):
        """Should handle country codes case-insensitively."""
        # Create test data with mixed case
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '3.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255', '3.0.0.255'],
            'country_code': ['jp', 'JP', 'Us']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Execute filter with uppercase
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Should match both 'jp' and 'JP'
        assert filter_result.total_output == 2
        assert filter_result.filtered_count == 1
    
    def test_filter_different_country(self):
        """Should filter for different country codes."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '3.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255', '3.0.0.255'],
            'country_code': ['JP', 'US', 'CN']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Filter for US
        filter_result = filter_jp_entries(parse_result, country_code="US", log=False)
        
        assert filter_result.total_output == 1
        assert filter_result.country_code == "US"
        assert filter_result.entries['country_code'].iloc[0] == 'US'
    
    def test_reject_ipv6_entries(self):
        """Should reject IPv6 entries with warning."""
        # Create test data with IPv6 entries
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2001:db8::1', '3.0.0.0', '::1'],
            'ip_range_end': ['1.0.0.255', '2001:db8::ffff', '3.0.0.255', '::ffff'],
            'country_code': ['JP', 'JP', 'JP', 'JP']  # All JP entries
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=4,
            source_file="test.csv"
        )
        
        # Execute filter
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Should reject 2 IPv6 entries
        assert filter_result.ipv6_rejected == 2
        assert filter_result.total_output == 2  # 2 IPv4 JP entries
        assert filter_result.total_input == 4
        assert filter_result.filtered_count == 0  # All remaining were JP
        # Verify no IPv6 addresses in output
        for ip in filter_result.entries['ip_range_start']:
            assert ':' not in ip
        for ip in filter_result.entries['ip_range_end']:
            assert ':' not in ip
    
    def test_reject_ipv6_mixed_ranges(self):
        """Should reject entries where start OR end is IPv6."""
        # Create test data with mixed IPv4/IPv6 ranges
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '2001:db8::1'],
            'ip_range_end': ['1.0.0.255', '2001:db8::ffff', '3.0.0.255'],
            'country_code': ['JP', 'JP', 'JP']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Execute filter
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Both entries with any IPv6 component should be rejected
        assert filter_result.ipv6_rejected == 2
        assert filter_result.total_output == 1
        assert filter_result.entries['ip_range_start'].iloc[0] == '1.0.0.0'
    
    def test_filter_no_matches(self):
        """Should handle case where no entries match."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255'],
            'country_code': ['US', 'CN']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=2,
            source_file="test.csv"
        )
        
        # Filter for JP (no matches)
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.total_output == 0
        assert filter_result.filtered_count == 2
        assert len(filter_result.entries) == 0
    
    def test_filter_all_matches(self):
        """Should handle case where all entries match."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '3.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255', '3.0.0.255'],
            'country_code': ['JP', 'JP', 'JP']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Filter for JP (all match)
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.total_output == 3
        assert filter_result.filtered_count == 0
        assert filter_result.ipv6_rejected == 0
        assert len(filter_result.entries) == 3
    
    def test_filter_all_ipv6_rejected(self):
        """Should handle case where all entries are IPv6."""
        df = pd.DataFrame({
            'ip_range_start': ['2001:db8::1', '::1', 'fe80::1'],
            'ip_range_end': ['2001:db8::ffff', '::ffff', 'fe80::ffff'],
            'country_code': ['JP', 'JP', 'JP']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Filter for JP
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.ipv6_rejected == 3
        assert filter_result.total_output == 0
        assert len(filter_result.entries) == 0
    
    def test_filter_missing_required_columns(self):
        """Should raise ValueError if required columns are missing."""
        # Missing 'country_code' column
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0'],
            'ip_range_end': ['1.0.0.255']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=1,
            source_file="test.csv"
        )
        
        with pytest.raises(ValueError, match="Missing required column"):
            filter_jp_entries(parse_result, country_code="JP", log=False)
    
    def test_filter_missing_multiple_columns(self):
        """Should list all missing columns in error."""
        # Only has country_code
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
        assert "ip_range_start" in error_msg
        assert "ip_range_end" in error_msg
    
    def test_filter_preserves_extra_columns(self):
        """Should preserve additional columns in filtered output."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255'],
            'country_code': ['JP', 'US'],
            'city': ['Tokyo', 'New York'],
            'region': ['Kanto', 'NY']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=2,
            source_file="test.csv"
        )
        
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.total_output == 1
        assert 'city' in filter_result.entries.columns
        assert 'region' in filter_result.entries.columns
        assert filter_result.entries['city'].iloc[0] == 'Tokyo'
        assert filter_result.entries['region'].iloc[0] == 'Kanto'
    
    def test_filter_empty_dataframe(self):
        """Should handle empty input gracefully."""
        df = pd.DataFrame({
            'ip_range_start': [],
            'ip_range_end': [],
            'country_code': []
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=0,
            source_file="test.csv"
        )
        
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        assert filter_result.total_input == 0
        assert filter_result.total_output == 0
        assert filter_result.filtered_count == 0
        assert filter_result.ipv6_rejected == 0
    
    def test_filter_logging_enabled(self, capsys):
        """Should log filtering statistics when log=True."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '2001:db8::1'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255', '2001:db8::ffff'],
            'country_code': ['JP', 'US', 'JP']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=3,
            source_file="test.csv"
        )
        
        # Execute with logging enabled
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=True)
        
        # Capture output
        captured = capsys.readouterr()
        
        # Verify log messages
        assert "Filtering for country code: JP" in captured.out
        assert "Total input entries: 3" in captured.out
        assert "WARNING: Rejecting" in captured.out
        assert "IPv6" in captured.out
        assert "Entries matching JP:" in captured.out
        assert "Filtering complete" in captured.out
    
    def test_filter_logging_disabled(self, capsys):
        """Should not log when log=False."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255'],
            'country_code': ['JP', 'US']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=2,
            source_file="test.csv"
        )
        
        # Execute with logging disabled
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Capture output
        captured = capsys.readouterr()
        
        # Should be no output
        assert captured.out == ""
    
    def test_filter_dataframe_copy(self):
        """Should not modify original ParseResult dataframe."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255'],
            'country_code': ['JP', 'US']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=2,
            source_file="test.csv"
        )
        
        # Store original length
        original_len = len(parse_result.entries)
        
        # Execute filter
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Verify original unchanged
        assert len(parse_result.entries) == original_len
        assert len(parse_result.entries) == 2  # Still has both entries
    
    def test_filter_statistics_accuracy(self):
        """Should calculate statistics accurately."""
        df = pd.DataFrame({
            'ip_range_start': ['1.0.0.0', '2.0.0.0', '3.0.0.0', '2001:db8::1', '4.0.0.0'],
            'ip_range_end': ['1.0.0.255', '2.0.0.255', '3.0.0.255', '2001:db8::ffff', '4.0.0.255'],
            'country_code': ['JP', 'US', 'JP', 'JP', 'CN']
        })
        parse_result = ParseResult(
            entries=df,
            total_entries=5,
            source_file="test.csv"
        )
        
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=False)
        
        # Verify counts
        assert filter_result.total_input == 5
        assert filter_result.ipv6_rejected == 1  # One IPv6 entry
        assert filter_result.total_output == 2  # Two IPv4 JP entries
        assert filter_result.filtered_count == 2  # US and CN filtered out
        
        # Verify total_input = total_output + filtered_count + ipv6_rejected
        assert filter_result.total_input == (
            filter_result.total_output + 
            filter_result.filtered_count + 
            filter_result.ipv6_rejected
        )


class TestFilterResult:
    """Test FilterResult dataclass."""
    
    def test_filter_result_creation(self):
        """Should create FilterResult with all required fields."""
        df = pd.DataFrame({'test': [1, 2, 3]})
        result = FilterResult(
            entries=df,
            total_input=100,
            total_output=50,
            filtered_count=45,
            ipv6_rejected=5,
            country_code="JP"
        )
        
        assert len(result.entries) == 3
        assert result.total_input == 100
        assert result.total_output == 50
        assert result.filtered_count == 45
        assert result.ipv6_rejected == 5
        assert result.country_code == "JP"
    
    def test_filter_result_field_types(self):
        """Should maintain correct field types."""
        df = pd.DataFrame()
        result = FilterResult(
            entries=df,
            total_input=10,
            total_output=5,
            filtered_count=4,
            ipv6_rejected=1,
            country_code="US"
        )
        
        assert isinstance(result.entries, pd.DataFrame)
        assert isinstance(result.total_input, int)
        assert isinstance(result.total_output, int)
        assert isinstance(result.filtered_count, int)
        assert isinstance(result.ipv6_rejected, int)
        assert isinstance(result.country_code, str)
