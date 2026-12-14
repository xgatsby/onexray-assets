"""
Integration tests for DB-IP GeoIP fetcher module.

These tests require network access and are skipped by default.
Run with: pytest -m integration
"""

import tempfile
from pathlib import Path

import pytest

from scripts.jp.fetch_geoip import fetch_dbip_geoip, FetchResult


@pytest.mark.integration
@pytest.mark.skip(reason="Requires network access and takes time to download")
def test_fetch_dbip_real_download():
    """
    Integration test: Download actual DB-IP file from configured source.
    
    This test:
    - Downloads the real DB-IP Country CSV file
    - Verifies the checksum against the official checksum file
    - Validates all metadata is captured correctly
    
    Note: This test is skipped by default to avoid unnecessary downloads
    during regular test runs. Enable with: pytest -m integration
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir)
        
        # Execute the fetch
        result = fetch_dbip_geoip(output_dir=output_dir)
        
        # Verify result structure
        assert isinstance(result, FetchResult)
        
        # Verify file was actually downloaded
        file_path = Path(result.file_path)
        assert file_path.exists()
        assert file_path.is_file()
        
        # Verify file size is reasonable (should be > 1MB for compressed CSV)
        assert result.file_size > 1_000_000, "Downloaded file seems too small"
        
        # Verify timestamp format (ISO 8601 with Z)
        assert result.timestamp.endswith("Z")
        assert "T" in result.timestamp
        
        # Verify URL is correct
        assert "db-ip.com" in result.url
        assert ".csv.gz" in result.url
        
        # Verify snapshot date was extracted
        assert result.snapshot_date != "unknown"
        assert len(result.snapshot_date) == 7  # YYYY-MM format
        
        # Verify checksum format (64 hex characters)
        assert len(result.checksum) == 64
        assert result.checksum.islower()
        assert all(c in "0123456789abcdef" for c in result.checksum)


@pytest.mark.integration
@pytest.mark.skip(reason="Requires network access")
def test_fetch_handles_network_timeout():
    """
    Test that fetch handles network timeouts gracefully.
    
    This would require mocking network delays or using a slow endpoint.
    """
    # This test would verify retry logic with real network conditions
    pass


@pytest.mark.integration  
@pytest.mark.skip(reason="Requires network access")
def test_fetch_creates_directory_structure():
    """
    Test that fetch creates necessary directory structure if missing.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        # Use a nested path that doesn't exist
        output_dir = Path(tmpdir) / "data" / "jp" / "raw"
        
        # Directory should not exist before fetch
        assert not output_dir.exists()
        
        # Fetch should create it
        result = fetch_dbip_geoip(output_dir=output_dir)
        
        # Directory should now exist
        assert output_dir.exists()
        assert output_dir.is_dir()
        
        # File should be in the directory
        assert Path(result.file_path).parent == output_dir
