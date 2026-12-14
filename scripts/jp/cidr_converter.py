"""
CIDR Converter Module for OneXray Japan GeoData Pipeline

This module converts inclusive IP ranges (start, end) to minimal CIDR notation blocks.

Features:
- Convert IP ranges to minimal CIDR list using ipaddress.summarize_address_range()
- Validate no address expansion beyond original range
- Validate no address gaps within range
- Sort CIDRs by network address
- Comprehensive error handling and validation
- Logging of conversion statistics

Task: 1.4.3 - Implement range-to-CIDR converter
Dependencies: 1.1.2 (Python environment)
"""

import ipaddress
import logging
from dataclasses import dataclass
from typing import List, Tuple

import pandas as pd

# Configure module logger
logger = logging.getLogger(__name__)


@dataclass
class CIDRConversionResult:
    """
    Result of converting IP ranges to CIDR notation.
    
    Attributes:
        cidrs: List of CIDR strings in sorted order
        total_ranges_input: Number of input IP ranges
        total_cidrs_output: Number of CIDR blocks generated
        source_country: Country code of the data
        validation_passed: Whether all validation checks passed
        statistics: Dictionary of conversion statistics
    """
    cidrs: List[str]
    total_ranges_input: int
    total_cidrs_output: int
    source_country: str
    validation_passed: bool
    statistics: dict


class CIDRConversionError(Exception):
    """Exception raised when CIDR conversion fails."""
    pass


class ValidationError(Exception):
    """Exception raised when validation checks fail."""
    pass


def _validate_ip_range(start_ip: str, end_ip: str) -> Tuple[ipaddress.IPv4Address, ipaddress.IPv4Address]:
    """
    Validate IP range and convert to IPv4Address objects.
    
    Args:
        start_ip: Starting IP address string
        end_ip: Ending IP address string
        
    Returns:
        Tuple of (start_address, end_address) as IPv4Address objects
        
    Raises:
        ValidationError: If IPs are invalid or range is invalid
    """
    try:
        start_addr = ipaddress.IPv4Address(start_ip)
    except ipaddress.AddressValueError as e:
        raise ValidationError(f"Invalid start IP address '{start_ip}': {e}")
    
    try:
        end_addr = ipaddress.IPv4Address(end_ip)
    except ipaddress.AddressValueError as e:
        raise ValidationError(f"Invalid end IP address '{end_ip}': {e}")
    
    # Validate start <= end
    if start_addr > end_addr:
        raise ValidationError(
            f"Invalid range: start IP {start_ip} is greater than end IP {end_ip}"
        )
    
    return start_addr, end_addr


def _range_to_cidr_blocks(start_ip: str, end_ip: str) -> List[ipaddress.IPv4Network]:
    """
    Convert inclusive IP range to minimal set of CIDR blocks.
    
    Uses ipaddress.summarize_address_range() to generate the minimal CIDR
    representation that covers exactly the range [start_ip, end_ip].
    
    Args:
        start_ip: Starting IP address string (e.g., "1.0.16.0")
        end_ip: Ending IP address string (e.g., "1.0.31.255")
        
    Returns:
        List of IPv4Network objects representing the CIDR blocks
        
    Raises:
        ValidationError: If IP range is invalid
        
    Example:
        >>> blocks = _range_to_cidr_blocks("1.0.16.0", "1.0.31.255")
        >>> [str(block) for block in blocks]
        ['1.0.16.0/20']
    """
    # Validate and convert to IPv4Address objects
    start_addr, end_addr = _validate_ip_range(start_ip, end_ip)
    
    # Generate minimal CIDR blocks
    # summarize_address_range returns an iterator of IPv4Network objects
    cidr_blocks = list(ipaddress.summarize_address_range(start_addr, end_addr))
    
    return cidr_blocks


def _validate_cidr_coverage(start_ip: str, end_ip: str, cidr_blocks: List[ipaddress.IPv4Network]) -> bool:
    """
    Validate that CIDR blocks cover exactly the original range with no expansion or gaps.
    
    This verification ensures:
    1. The first CIDR block starts at start_ip
    2. The last CIDR block ends at end_ip
    3. No gaps between consecutive CIDR blocks
    4. No expansion beyond the original range
    
    Args:
        start_ip: Original starting IP address
        end_ip: Original ending IP address
        cidr_blocks: List of CIDR blocks to validate
        
    Returns:
        True if validation passes
        
    Raises:
        ValidationError: If coverage validation fails
    """
    if not cidr_blocks:
        raise ValidationError("No CIDR blocks to validate")
    
    start_addr = ipaddress.IPv4Address(start_ip)
    end_addr = ipaddress.IPv4Address(end_ip)
    
    # Check first CIDR starts at start_ip
    first_cidr = cidr_blocks[0]
    if first_cidr.network_address != start_addr:
        raise ValidationError(
            f"CIDR coverage error: First CIDR {first_cidr} starts at "
            f"{first_cidr.network_address}, but original range starts at {start_addr}"
        )
    
    # Check last CIDR ends at end_ip
    last_cidr = cidr_blocks[-1]
    if last_cidr.broadcast_address != end_addr:
        raise ValidationError(
            f"CIDR coverage error: Last CIDR {last_cidr} ends at "
            f"{last_cidr.broadcast_address}, but original range ends at {end_addr}"
        )
    
    # Check no gaps between consecutive CIDRs
    for i in range(len(cidr_blocks) - 1):
        current_cidr = cidr_blocks[i]
        next_cidr = cidr_blocks[i + 1]
        
        # Next CIDR should start exactly one address after current CIDR ends
        expected_next_start = current_cidr.broadcast_address + 1
        
        if next_cidr.network_address != expected_next_start:
            raise ValidationError(
                f"CIDR gap detected: {current_cidr} ends at {current_cidr.broadcast_address}, "
                f"but next CIDR {next_cidr} starts at {next_cidr.network_address}. "
                f"Expected next start: {expected_next_start}"
            )
    
    logger.debug(f"✓ Validated coverage: {len(cidr_blocks)} CIDR(s) exactly cover [{start_ip}, {end_ip}]")
    return True


def convert_range_to_cidr(start_ip: str, end_ip: str, validate: bool = True) -> List[str]:
    """
    Convert a single IP range to minimal CIDR notation with validation.
    
    Args:
        start_ip: Starting IP address string
        end_ip: Ending IP address string
        validate: Whether to perform coverage validation (default: True)
        
    Returns:
        List of CIDR strings sorted by network address
        
    Raises:
        CIDRConversionError: If conversion fails
        ValidationError: If validation fails
        
    Example:
        >>> convert_range_to_cidr("1.0.16.0", "1.0.31.255")
        ['1.0.16.0/20']
        
        >>> convert_range_to_cidr("192.168.1.0", "192.168.1.255")
        ['192.168.1.0/24']
        
        >>> convert_range_to_cidr("10.0.0.0", "10.0.0.3")
        ['10.0.0.0/30']
    """
    try:
        # Convert range to CIDR blocks
        cidr_blocks = _range_to_cidr_blocks(start_ip, end_ip)
        
        # Validate coverage if requested
        if validate:
            _validate_cidr_coverage(start_ip, end_ip, cidr_blocks)
        
        # Sort by network address first (before converting to strings)
        cidr_blocks_sorted = sorted(cidr_blocks, key=lambda block: block.network_address)
        
        # Convert to strings
        cidr_strings = [str(block) for block in cidr_blocks_sorted]
        
        return cidr_strings
        
    except ValidationError:
        raise  # Re-raise validation errors as-is
    except Exception as e:
        raise CIDRConversionError(f"Failed to convert range [{start_ip}, {end_ip}] to CIDR: {e}")


def convert_ranges_to_cidrs(
    df: pd.DataFrame,
    start_col: str = 'start_ip',
    end_col: str = 'end_ip',
    country_code: str = 'JP',
    validate: bool = True,
    log: bool = True
) -> CIDRConversionResult:
    """
    Convert DataFrame of IP ranges to CIDR notation.
    
    Takes a DataFrame containing IP ranges (from filter_jp_entries or similar)
    and converts all ranges to minimal CIDR notation blocks.
    
    Args:
        df: DataFrame containing IP ranges
        start_col: Name of column containing start IP addresses (default: 'start_ip')
        end_col: Name of column containing end IP addresses (default: 'end_ip')
        country_code: Country code for metadata (default: 'JP')
        validate: Whether to validate CIDR coverage for each range (default: True)
        log: Whether to log conversion progress (default: True)
        
    Returns:
        CIDRConversionResult containing converted CIDRs and statistics
        
    Raises:
        CIDRConversionError: If conversion fails
        ValidationError: If required columns are missing
        
    Example:
        >>> # After filtering JP entries
        >>> filter_result = filter_jp_entries(parse_result, "JP")
        >>> cidr_result = convert_ranges_to_cidrs(
        ...     filter_result.entries,
        ...     country_code="JP"
        ... )
        >>> print(f"Converted {cidr_result.total_ranges_input} ranges to {cidr_result.total_cidrs_output} CIDRs")
        >>> print(f"First 5 CIDRs: {cidr_result.cidrs[:5]}")
    """
    # Validate required columns exist
    if start_col not in df.columns:
        raise ValidationError(f"Required column '{start_col}' not found in DataFrame")
    
    if end_col not in df.columns:
        raise ValidationError(f"Required column '{end_col}' not found in DataFrame")
    
    if len(df) == 0:
        raise ValidationError("DataFrame is empty - no ranges to convert")
    
    if log:
        logger.info(f"Starting CIDR conversion for {len(df):,} IP ranges ({country_code})")
    
    all_cidrs = []
    errors = []
    skipped_ranges = 0
    total_input = len(df)
    
    # Statistics tracking
    min_cidrs_per_range = float('inf')
    max_cidrs_per_range = 0
    total_cidr_count = 0
    
    # Convert each range to CIDR blocks
    for idx, row in df.iterrows():
        start_ip = row[start_col]
        end_ip = row[end_col]
        
        try:
            # Convert this range to CIDR blocks
            cidrs = convert_range_to_cidr(start_ip, end_ip, validate=validate)
            all_cidrs.extend(cidrs)
            
            # Update statistics
            cidr_count = len(cidrs)
            total_cidr_count += cidr_count
            min_cidrs_per_range = min(min_cidrs_per_range, cidr_count)
            max_cidrs_per_range = max(max_cidrs_per_range, cidr_count)
            
            # Log progress periodically
            if log and (idx + 1) % 1000 == 0:
                logger.info(f"  Processed {idx + 1:,} / {total_input:,} ranges...")
                
        except (CIDRConversionError, ValidationError) as e:
            error_msg = f"Row {idx}: {e}"
            errors.append(error_msg)
            skipped_ranges += 1
            
            if log:
                logger.warning(error_msg)
            
            # Continue processing remaining ranges
            continue
    
    # Check if we got any valid CIDRs
    if len(all_cidrs) == 0:
        raise CIDRConversionError(
            f"No valid CIDRs generated from {total_input} input ranges. "
            f"Errors: {len(errors)}"
        )
    
    # Sort all CIDRs by network address
    # Convert to IPv4Network for proper sorting, then back to strings
    try:
        sorted_cidrs = sorted(
            all_cidrs,
            key=lambda cidr: ipaddress.IPv4Network(cidr).network_address
        )
    except Exception as e:
        raise CIDRConversionError(f"Failed to sort CIDR blocks: {e}")
    
    # Remove duplicates while preserving order
    unique_cidrs = []
    seen = set()
    for cidr in sorted_cidrs:
        if cidr not in seen:
            unique_cidrs.append(cidr)
            seen.add(cidr)
    
    duplicates_removed = len(sorted_cidrs) - len(unique_cidrs)
    
    # Build statistics
    statistics = {
        'input_ranges': total_input,
        'output_cidrs': len(unique_cidrs),
        'skipped_ranges': skipped_ranges,
        'duplicates_removed': duplicates_removed,
        'min_cidrs_per_range': min_cidrs_per_range if min_cidrs_per_range != float('inf') else 0,
        'max_cidrs_per_range': max_cidrs_per_range,
        'avg_cidrs_per_range': total_cidr_count / (total_input - skipped_ranges) if (total_input - skipped_ranges) > 0 else 0,
        'errors': len(errors),
        'validation_enabled': validate
    }
    
    # Validation passed if no errors
    validation_passed = len(errors) == 0
    
    if log:
        logger.info("=" * 70)
        logger.info("CIDR CONVERSION SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Country Code:         {country_code}")
        logger.info(f"Input Ranges:         {statistics['input_ranges']:,}")
        logger.info(f"Output CIDRs:         {statistics['output_cidrs']:,}")
        logger.info(f"Duplicates Removed:   {statistics['duplicates_removed']:,}")
        logger.info(f"Skipped Ranges:       {statistics['skipped_ranges']:,}")
        logger.info(f"Min CIDRs/Range:      {statistics['min_cidrs_per_range']}")
        logger.info(f"Max CIDRs/Range:      {statistics['max_cidrs_per_range']}")
        logger.info(f"Avg CIDRs/Range:      {statistics['avg_cidrs_per_range']:.2f}")
        logger.info(f"Validation Passed:    {validation_passed}")
        logger.info("=" * 70)
        
        if errors:
            logger.warning(f"⚠️  {len(errors)} error(s) occurred during conversion")
    
    # Create result
    result = CIDRConversionResult(
        cidrs=unique_cidrs,
        total_ranges_input=total_input,
        total_cidrs_output=len(unique_cidrs),
        source_country=country_code,
        validation_passed=validation_passed,
        statistics=statistics
    )
    
    return result


def save_cidrs_to_file(
    cidrs: List[str],
    output_path: str,
    country_code: str = 'JP',
    add_header: bool = True
) -> None:
    """
    Save CIDR list to text file, one CIDR per line.
    
    Args:
        cidrs: List of CIDR strings
        output_path: Path to output file
        country_code: Country code for header comment (default: 'JP')
        add_header: Whether to add header comment (default: True)
        
    Raises:
        CIDRConversionError: If file write fails
        
    Example:
        >>> save_cidrs_to_file(
        ...     cidr_result.cidrs,
        ...     'data/jp/normalized/jp-cidrs.txt',
        ...     country_code='JP'
        ... )
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            if add_header:
                f.write(f"# {country_code} IP Ranges in CIDR Notation\n")
                f.write(f"# Total CIDRs: {len(cidrs)}\n")
                f.write(f"# Generated: {pd.Timestamp.now(tz='UTC').isoformat()}\n")
                f.write("#\n")
            
            for cidr in cidrs:
                f.write(f"{cidr}\n")
        
        logger.info(f"✓ Saved {len(cidrs):,} CIDRs to {output_path}")
        
    except Exception as e:
        raise CIDRConversionError(f"Failed to save CIDRs to file {output_path}: {e}")


# Configure logging when module is imported
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
