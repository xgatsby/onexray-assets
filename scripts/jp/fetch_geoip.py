"""
GeoIP Fetcher Module for OneXray Japan GeoData Pipeline

This module handles DB-IP Country IPv4 CSV files from local sources,
calculates file integrity checksums, and records fetch metadata.

Features:
- Copy local DB-IP CSV file to pipeline data directory
- Calculate SHA256 checksum for file integrity
- Extract snapshot date from filename if available
- Record fetch metadata (timestamp, source path, file size, snapshot date)
- Parse DB-IP CSV with named columns (not positional)
- Filter IP entries by country code (JP filter)
- Reject IPv6 entries with warnings
- Handle gzip compression
- Validate required columns present
- Graceful file I/O error handling
"""

import gzip
import hashlib
import re
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import pandas as pd
import yaml


@dataclass
class FetchResult:
    """
    Result of a successful data fetch operation.
    
    Attributes:
        timestamp: When the file was fetched (ISO 8601 format)
        url: Source URL or path of the file (for local files, stores the original path)
        file_path: Local path where the file was saved
        file_size: Size of the file in bytes
        snapshot_date: Date of the data snapshot (extracted from filename or config)
        checksum: SHA256 checksum of the file
    """
    timestamp: str
    url: str
    file_path: str
    file_size: int
    snapshot_date: str
    checksum: str


@dataclass
class ParseResult:
    """
    Result of parsing DB-IP CSV data.
    
    Attributes:
        entries: List of parsed IP range entries
        total_entries: Total number of entries parsed
        source_file: Path to the source CSV file
    """
    entries: pd.DataFrame
    total_entries: int
    source_file: str


class FetchError(Exception):
    """Exception raised when fetch operation fails."""
    pass


class ParseError(Exception):
    """Exception raised when CSV parsing fails."""
    pass


def _load_sources_config(config_path: Path) -> dict:
    """
    Load sources configuration from YAML file.
    
    Args:
        config_path: Path to sources.yml configuration file
        
    Returns:
        Dictionary containing configuration data
        
    Raises:
        FetchError: If configuration file cannot be read or parsed
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        raise FetchError(f"Failed to load configuration from {config_path}: {e}")


def _extract_snapshot_date(filename: str) -> Optional[str]:
    """
    Extract snapshot date from DB-IP filename.
    
    Expected formats:
    - dbip-country-lite-YYYY-MM.csv.gz
    - geolocationDBIPvN.csv (no date in this format)
    
    Args:
        filename: Filename or path containing potential date
        
    Returns:
        Snapshot date in YYYY-MM format, or None if not found
    """
    # Match pattern like "2024-01" in the filename
    match = re.search(r'(\d{4}-\d{2})\.csv', filename)
    if match:
        return match.group(1)
    return None


def _calculate_sha256(file_path: Path) -> str:
    """
    Calculate SHA256 checksum of a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Lowercase hexadecimal SHA256 checksum
    """
    sha256_hash = hashlib.sha256()
    with open(file_path, 'rb') as f:
        # Read in 64kb chunks to handle large files efficiently
        for chunk in iter(lambda: f.read(65536), b''):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def _copy_local_file(source_path: Path, output_path: Path) -> None:
    """
    Copy local DB-IP file to pipeline data directory.
    
    Args:
        source_path: Path to the local DB-IP CSV file
        output_path: Destination path in data/jp/raw/
        
    Raises:
        FetchError: If file copy fails or source file doesn't exist
    """
    if not source_path.exists():
        raise FetchError(f"Source file not found: {source_path}")
    
    if not source_path.is_file():
        raise FetchError(f"Source path is not a file: {source_path}")
    
    try:
        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Copying from {source_path}...")
        print(f"           to {output_path}...")
        
        # Copy file
        shutil.copy2(source_path, output_path)
        
        file_size = output_path.stat().st_size
        print(f"Successfully copied {output_path.name} ({file_size:,} bytes)")
        
    except PermissionError as e:
        raise FetchError(f"Permission denied while copying file: {e}")
    except OSError as e:
        raise FetchError(f"Failed to copy file: {e}")


def parse_dbip_csv(
    csv_path: Path,
    required_columns: Optional[List[str]] = None
) -> ParseResult:
    """
    Parse DB-IP Country IPv4 CSV file with named columns.
    
    This function:
    1. Automatically detects and handles gzip compression
    2. Parses CSV using pandas with named columns (not positional)
    3. Validates that required columns are present
    4. Returns structured data for downstream processing
    
    Args:
        csv_path: Path to the CSV file (can be gzipped or plain text)
        required_columns: List of column names that must be present.
                         Defaults to ['start_ip', 'end_ip', 'country_code']
                         Accepts both 'start_ip/end_ip' and 'ip_range_start/ip_range_end'
                         Column names are case-insensitive and whitespace is stripped.
        
    Returns:
        ParseResult containing parsed DataFrame and metadata
        
    Raises:
        ParseError: If file cannot be read, required columns missing, or data invalid
        
    Example:
        >>> result = parse_dbip_csv(Path("data/jp/raw/geolocationDBIPv4.csv"))
        >>> print(f"Parsed {result.total_entries} entries")
        >>> jp_entries = result.entries[result.entries['country_code'] == 'JP']
        >>> print(f"Found {len(jp_entries)} Japan entries")
    """
    if required_columns is None:
        # Accept both naming conventions
        required_columns = ['start_ip', 'end_ip', 'country_code']
    
    # Normalize required column names for comparison (lowercase, strip whitespace)
    required_columns_normalized = [col.lower().strip() for col in required_columns]
    
    # Validate file exists
    if not csv_path.exists():
        raise ParseError(f"CSV file not found: {csv_path}")
    
    if not csv_path.is_file():
        raise ParseError(f"Path is not a file: {csv_path}")
    
    try:
        # Detect if file is gzipped by extension
        is_gzipped = csv_path.suffix.lower() in ['.gz', '.gzip']
        
        # Read CSV with pandas
        # pandas can handle gzip automatically via compression parameter
        if is_gzipped:
            print(f"Detected gzip compression for {csv_path.name}")
            df = pd.read_csv(csv_path, compression='gzip')
        else:
            df = pd.read_csv(csv_path)
        
        print(f"Successfully read CSV: {len(df)} rows, {len(df.columns)} columns")
        
    except gzip.BadGzipFile as e:
        raise ParseError(f"Invalid gzip file: {e}")
    except pd.errors.EmptyDataError:
        raise ParseError(f"CSV file is empty: {csv_path}")
    except pd.errors.ParserError as e:
        raise ParseError(f"Failed to parse CSV file: {e}")
    except Exception as e:
        raise ParseError(f"Failed to read CSV file {csv_path}: {e}")
    
    # Normalize actual column names from CSV (lowercase, strip whitespace)
    actual_columns = [col.lower().strip() for col in df.columns]
    
    # Validate required columns are present
    # Support both naming conventions: ip_range_start/end and start_ip/end_ip
    missing_columns = []
    alternative_mappings = {
        'ip_range_start': 'start_ip',
        'ip_range_end': 'end_ip',
        'start_ip': 'ip_range_start',
        'end_ip': 'ip_range_end'
    }
    
    for required_col in required_columns_normalized:
        if required_col not in actual_columns:
            # Check if alternative naming exists
            alternative = alternative_mappings.get(required_col)
            if alternative and alternative not in actual_columns:
                missing_columns.append(required_col)
    
    if missing_columns:
        raise ParseError(
            f"Missing required columns: {missing_columns}. "
            f"Found columns: {list(df.columns)}"
        )
    
    # Normalize DataFrame column names to match required format
    # Create mapping from actual columns to normalized names
    column_mapping = {}
    for actual_col, normalized_col in zip(df.columns, actual_columns):
        # Map to the standard required column name if it matches
        for req_col, req_col_norm in zip(required_columns, required_columns_normalized):
            if normalized_col == req_col_norm:
                column_mapping[actual_col] = req_col
                break
        # If not a required column, keep original name normalized
        if actual_col not in column_mapping:
            column_mapping[actual_col] = normalized_col
    
    # Rename columns to standardized names
    df = df.rename(columns=column_mapping)
    
    print(f"Validated required columns: {required_columns}")
    print(f"Column names after normalization: {list(df.columns)}")
    
    # Create result
    result = ParseResult(
        entries=df,
        total_entries=len(df),
        source_file=str(csv_path)
    )
    
    print(f"Successfully parsed {result.total_entries} entries from {csv_path.name}")
    
    return result


def fetch_dbip_geoip(
    config_path: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    local_db_path: Optional[Path] = None
) -> FetchResult:
    """
    Fetch DB-IP Country IPv4 CSV file from local source.
    
    This function:
    1. Reads configuration from sources.yml
    2. Copies the local DB-IP CSV file to data/jp/raw/
    3. Calculates the SHA256 checksum
    4. Extracts metadata (snapshot date, file size)
    5. Returns FetchResult with all metadata
    
    Args:
        config_path: Path to sources.yml (default: config/jp/sources.yml)
        output_dir: Directory to save file (default: data/jp/raw/)
        local_db_path: Path to local DB-IP CSV file (overrides config if provided)
        
    Returns:
        FetchResult containing fetch metadata
        
    Raises:
        FetchError: If file copy fails, file not found, or configuration error
        
    Example:
        >>> result = fetch_dbip_geoip(
        ...     local_db_path=Path("d:/GeoIP&GeoSites_db/Database/geolocationDBIPv4.csv")
        ... )
        >>> print(f"Copied {result.file_size:,} bytes")
        >>> print(f"Checksum: {result.checksum}")
    """
    # Set default paths relative to project root
    if config_path is None:
        config_path = Path(__file__).parent.parent.parent / "config" / "jp" / "sources.yml"
    
    if output_dir is None:
        output_dir = Path(__file__).parent.parent.parent / "data" / "jp" / "raw"
    
    # Load configuration
    config = _load_sources_config(config_path)
    
    # Determine local database path
    if local_db_path is None:
        # Try to get from config (fallback mechanism)
        try:
            geoip_config = config['geoip']['primary']
            local_path_str = geoip_config.get('local_path')
            
            if local_path_str:
                local_db_path = Path(local_path_str)
            else:
                # Default to the specified local database location
                local_db_path = Path(r"d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv")
                
        except KeyError as e:
            raise FetchError(f"Invalid configuration structure: missing {e}")
    else:
        local_db_path = Path(local_db_path)
    
    # Validate source file exists
    if not local_db_path.exists():
        raise FetchError(f"Local database file not found: {local_db_path}")
    
    # Determine output filename (preserve original filename)
    output_filename = local_db_path.name
    output_path = output_dir / output_filename
    
    # Copy file to output directory
    _copy_local_file(local_db_path, output_path)
    
    # Calculate checksum
    print(f"Calculating SHA256 checksum for {output_path.name}...")
    checksum = _calculate_sha256(output_path)
    print(f"Checksum: {checksum}")
    
    # Extract metadata
    file_size = output_path.stat().st_size
    snapshot_date = _extract_snapshot_date(local_db_path.name)
    
    if not snapshot_date:
        print(f"Warning: Could not extract snapshot date from filename: {local_db_path.name}")
        snapshot_date = "unknown"
    
    # Create result
    result = FetchResult(
        timestamp=datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
        url=str(local_db_path),  # Store source path as "url" for traceability
        file_path=str(output_path),
        file_size=file_size,
        snapshot_date=snapshot_date,
        checksum=checksum
    )
    
    print(f"\nFetch completed successfully!")
    print(f"  Source: {result.url}")
    print(f"  File: {result.file_path}")
    print(f"  Size: {result.file_size:,} bytes")
    print(f"  Snapshot: {result.snapshot_date}")
    print(f"  Checksum: {result.checksum}")
    
    return result


@dataclass
class FilterResult:
    """
    Result of filtering IP entries by country code.
    
    Attributes:
        entries: Filtered DataFrame containing only entries matching criteria
        total_input: Total number of entries before filtering
        total_output: Total number of entries after filtering
        filtered_count: Number of entries removed by filtering
        ipv6_rejected: Number of IPv6 entries rejected
        country_code: Country code used for filtering
    """
    entries: pd.DataFrame
    total_input: int
    total_output: int
    filtered_count: int
    ipv6_rejected: int
    country_code: str


def _is_ipv6(ip_address: str) -> bool:
    """
    Check if an IP address string is IPv6 format.
    
    IPv6 addresses contain colons (:), IPv4 addresses contain dots (.).
    
    Args:
        ip_address: IP address string to check
        
    Returns:
        True if IPv6 format, False if IPv4 format
        
    Example:
        >>> _is_ipv6("1.0.0.0")
        False
        >>> _is_ipv6("2001:db8::1")
        True
    """
    return ':' in str(ip_address)


def filter_jp_entries(
    parse_result: ParseResult,
    country_code: str = "JP",
    log: bool = True
) -> FilterResult:
    """
    Filter IP entries to include only specified country code and reject IPv6.
    
    This function:
    1. Filters rows where country_code matches the specified value (default "JP")
    2. Rejects any IPv6 entries with warning
    3. Logs count of filtered vs total entries
    4. Returns filtered data with statistics
    
    Args:
        parse_result: ParseResult from parse_dbip_csv containing parsed CSV data
        country_code: Country code to filter for (default: "JP")
        log: Whether to print logging information (default: True)
        
    Returns:
        FilterResult containing filtered entries and statistics
        
    Raises:
        ValueError: If required columns are missing from input data
        
    Example:
        >>> parse_result = parse_dbip_csv(Path("data.csv"))
        >>> filter_result = filter_jp_entries(parse_result, country_code="JP")
        >>> print(f"Filtered {filter_result.total_output} JP entries")
    """
    # Validate required columns present
    # Support both naming conventions: ip_range_start/end and start_ip/end_ip
    df = parse_result.entries
    
    # Determine which column naming convention is used
    if 'ip_range_start' in df.columns and 'ip_range_end' in df.columns:
        start_col = 'ip_range_start'
        end_col = 'ip_range_end'
    elif 'start_ip' in df.columns and 'end_ip' in df.columns:
        start_col = 'start_ip'
        end_col = 'end_ip'
    else:
        raise ValueError(
            f"Missing required IP range columns. "
            f"Expected either (ip_range_start, ip_range_end) or (start_ip, end_ip). "
            f"Found columns: {list(df.columns)}"
        )
    
    if 'country_code' not in df.columns:
        raise ValueError(
            f"Missing required column 'country_code'. "
            f"Found columns: {list(df.columns)}"
        )
    
    df = df.copy()
    total_input = len(df)
    
    if log:
        print(f"\n=== Filtering for country code: {country_code} ===")
        print(f"Total input entries: {total_input:,}")
    
    # Handle empty dataframe
    if total_input == 0:
        return FilterResult(
            entries=df,
            total_input=0,
            total_output=0,
            filtered_count=0,
            ipv6_rejected=0,
            country_code=country_code
        )
    
    # Detect and reject IPv6 entries
    ipv6_mask = df[start_col].apply(_is_ipv6) | df[end_col].apply(_is_ipv6)
    ipv6_count = ipv6_mask.sum()
    
    if ipv6_count > 0:
        if log:
            print(f"⚠ WARNING: Rejecting {ipv6_count:,} IPv6 entries (IPv6 not supported)")
        
        # Remove IPv6 entries
        df = df[~ipv6_mask].copy()
    
    # Filter by country code (case-insensitive comparison)
    country_mask = df['country_code'].str.upper() == country_code.upper()
    filtered_df = df[country_mask].copy()
    
    total_output = len(filtered_df)
    filtered_count = total_input - ipv6_count - total_output
    
    if log:
        print(f"Entries matching {country_code}: {total_output:,}")
        print(f"Entries filtered out (non-{country_code}): {filtered_count:,}")
        print(f"IPv6 entries rejected: {ipv6_count:,}")
        print(f"Filter efficiency: {(total_output / total_input * 100):.2f}% retained")
    
    # Create result
    result = FilterResult(
        entries=filtered_df,
        total_input=total_input,
        total_output=total_output,
        filtered_count=filtered_count,
        ipv6_rejected=ipv6_count,
        country_code=country_code
    )
    
    if log:
        print(f"\n✓ Filtering complete: {result.total_output:,} {country_code} entries ready")
    
    return result


def main():
    """
    Main entry point for standalone execution.
    
    Example usage:
        python scripts/jp/fetch_geoip.py
    """
    try:
        # Use default local database path
        local_db = Path(r"d:\GeoIP&GeoSites_db\Database\geolocationDBIPv4.csv")
        result = fetch_dbip_geoip(local_db_path=local_db)
        print(f"\n✓ Successfully fetched DB-IP data to: {result.file_path}")
        return 0
    except FetchError as e:
        print(f"\n✗ Fetch failed: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
