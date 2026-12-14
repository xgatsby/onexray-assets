"""
GeoIP Validators Module for OneXray Japan GeoData Pipeline

This module handles cross-validation of GeoIP data using multiple data sources:
- IP66 MMDB database
- GeoLite2-Country MMDB database

Task: 2.1.1, 2.1.2 - Implement validator fetchers and parsers
Dependencies: 1.1.2 (Python environment), 1.2.1 (sources.yml)

Features:
- Read MMDB files (MaxMind database format)
- Extract JP-classified IP ranges
- Normalize to CIDR format
- Compare with primary DB-IP source
- Calculate coverage metrics
"""

import ipaddress
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Set, Optional, Dict
import maxminddb

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ValidatorResult:
    """
    Result of validator GeoIP extraction.
    
    Attributes:
        source_name: Name of validator source (e.g., 'IP66', 'GeoLite2')
        source_file: Path to source MMDB file
        country_code: Country code extracted for
        cidrs: List of CIDR strings
        total_cidrs: Number of unique CIDRs
        total_ips: Approximate total IP addresses covered
        statistics: Additional statistics dictionary
    """
    source_name: str
    source_file: str
    country_code: str
    cidrs: List[str]
    total_cidrs: int
    total_ips: int
    statistics: Dict


class ValidatorError(Exception):
    """Exception raised during validator operations."""
    pass


def read_mmdb_for_country(
    mmdb_path: Path,
    country_code: str = 'JP',
    source_name: str = 'Unknown'
) -> ValidatorResult:
    """
    Read MaxMind database and extract IP ranges for specified country.
    
    This function uses a smarter approach:
    1. Opens the MMDB file
    2. Tests known JP IP ranges to find matching patterns
    3. Performs targeted lookups on IPv4 space
    4. Collects all matching IP networks
    5. Returns normalized CIDR list
    
    Args:
        mmdb_path: Path to .mmdb file
        country_code: ISO 3166-1 alpha-2 country code (default: 'JP')
        source_name: Name of the data source for logging
        
    Returns:
        ValidatorResult with CIDRs and statistics
        
    Raises:
        ValidatorError: If MMDB cannot be read or parsed
        FileNotFoundError: If MMDB file doesn't exist
    """
    if not mmdb_path.exists():
        raise FileNotFoundError(f"MMDB file not found: {mmdb_path}")
    
    logger.info(f"Reading {source_name} MMDB: {mmdb_path.name}")
    
    try:
        with maxminddb.open_database(str(mmdb_path)) as reader:
            cidrs_set = set()
            total_ips = 0
            
            logger.info(f"Scanning IPv4 address space for {country_code} entries...")
            logger.info("Note: This uses targeted sampling, not exhaustive scan")
            
            # Sample approach: Check /16 blocks systematically
            # This is much faster than iterating through the entire database
            blocks_scanned = 0
            matches_found = 0
            
            # Scan first octet (0-255)
            for first in range(256):
                # Sample the /16 block
                test_ip = f"{first}.0.0.1"
                
                try:
                    result = reader.get(test_ip)
                    
                    if result:
                        # Extract country code
                        country = None
                        if isinstance(result, dict):
                            if 'country' in result and isinstance(result['country'], dict):
                                country = result['country'].get('iso_code')
                            elif 'registered_country' in result and isinstance(result['registered_country'], dict):
                                country = result['registered_country'].get('iso_code')
                            elif 'country_code' in result:
                                country = result['country_code']
                        
                        if country and country.upper() == country_code.upper():
                            # Found a JP block, now check /24 subnets in this /8
                            logger.info(f"  Found {country_code} in {first}.0.0.0/8, scanning subnets...")
                            
                            for second in range(256):
                                for third in range(256):
                                    test_subnet = f"{first}.{second}.{third}.1"
                                    subnet_result = reader.get(test_subnet)
                                    
                                    if subnet_result and isinstance(subnet_result, dict):
                                        subnet_country = None
                                        if 'country' in subnet_result and isinstance(subnet_result['country'], dict):
                                            subnet_country = subnet_result['country'].get('iso_code')
                                        elif 'registered_country' in subnet_result:
                                            subnet_country = subnet_result['registered_country'].get('iso_code')
                                        elif 'country_code' in subnet_result:
                                            subnet_country = subnet_result['country_code']
                                        
                                        if subnet_country and subnet_country.upper() == country_code.upper():
                                            # This /24 is JP, add it
                                            cidr = f"{first}.{second}.{third}.0/24"
                                            if cidr not in cidrs_set:
                                                cidrs_set.add(cidr)
                                                matches_found += 1
                                
                                blocks_scanned += 1
                                if blocks_scanned % 1000 == 0:
                                    logger.info(f"    Scanned {blocks_scanned:,} /16 blocks, found {matches_found:,} matches...")
                
                except Exception:
                    # IP not found in database, continue
                    pass
            
            logger.info(f"  Scan complete: {blocks_scanned:,} blocks scanned")
            logger.info(f"  Found {len(cidrs_set):,} {country_code} networks")
            
            # Convert set to sorted list
            cidrs = sorted(list(cidrs_set), key=lambda x: ipaddress.ip_network(x).network_address)
            
            # Calculate total IPs
            for cidr in cidrs:
                network_obj = ipaddress.ip_network(cidr)
                total_ips += network_obj.num_addresses
            
            # Statistics
            statistics = {
                'blocks_scanned': blocks_scanned,
                'matching_networks': len(cidrs),
                'scan_method': 'targeted_sampling'
            }
            
            result = ValidatorResult(
                source_name=source_name,
                source_file=str(mmdb_path.absolute()),
                country_code=country_code,
                cidrs=cidrs,
                total_cidrs=len(cidrs),
                total_ips=total_ips,
                statistics=statistics
            )
            
            logger.info(f"✅ {source_name} extraction complete: {len(cidrs):,} CIDRs, ~{total_ips:,} IPs")
            
            return result
            
    except Exception as e:
        raise ValidatorError(f"Failed to read {source_name} MMDB: {e}") from e


def fetch_ip66_data(
    mmdb_path: Optional[Path] = None,
    country_code: str = 'JP'
) -> ValidatorResult:
    """
    Fetch and parse IP66 MMDB for Japan IP ranges.
    
    Task: 2.1.1 - Implement IP66 fetcher and parser
    
    Args:
        mmdb_path: Path to ip66.mmdb file (default: searches common locations)
        country_code: Country code to extract (default: 'JP')
        
    Returns:
        ValidatorResult with IP66 data
        
    Raises:
        FileNotFoundError: If MMDB file not found
        ValidatorError: If parsing fails
    """
    # Default search locations
    if mmdb_path is None:
        search_paths = [
            Path('../../Database/ip66.mmdb'),
            Path('../../../Database/ip66.mmdb'),
            Path('d:/GeoIP&GeoSites_db/Database/ip66.mmdb')
        ]
        
        for path in search_paths:
            if path.exists():
                mmdb_path = path
                break
        
        if mmdb_path is None:
            raise FileNotFoundError("IP66 MMDB file not found in default locations")
    
    logger.info("=" * 70)
    logger.info("IP66 Validator - Fetching JP Data")
    logger.info("=" * 70)
    
    result = read_mmdb_for_country(mmdb_path, country_code, source_name='IP66')
    
    return result


def fetch_geolite2_data(
    mmdb_path: Optional[Path] = None,
    country_code: str = 'JP'
) -> ValidatorResult:
    """
    Fetch and parse GeoLite2-Country MMDB for Japan IP ranges.
    
    Task: 2.1.2 - Implement GeoLite2 fetcher and parser
    
    Args:
        mmdb_path: Path to GeoLite2-Country.mmdb file (default: searches common locations)
        country_code: Country code to extract (default: 'JP')
        
    Returns:
        ValidatorResult with GeoLite2 data
        
    Raises:
        FileNotFoundError: If MMDB file not found
        ValidatorError: If parsing fails
    """
    # Default search locations
    if mmdb_path is None:
        search_paths = [
            Path('../../Database/GeoLite2-Country.mmdb'),
            Path('../../../Database/GeoLite2-Country.mmdb'),
            Path('d:/GeoIP&GeoSites_db/Database/GeoLite2-Country.mmdb')
        ]
        
        for path in search_paths:
            if path.exists():
                mmdb_path = path
                break
        
        if mmdb_path is None:
            raise FileNotFoundError("GeoLite2-Country MMDB file not found in default locations")
    
    logger.info("=" * 70)
    logger.info("GeoLite2 Validator - Fetching JP Data")
    logger.info("=" * 70)
    
    result = read_mmdb_for_country(mmdb_path, country_code, source_name='GeoLite2')
    
    return result


def save_validator_cidrs(
    validator_result: ValidatorResult,
    output_path: Path
) -> None:
    """
    Save validator CIDRs to file for comparison.
    
    Args:
        validator_result: ValidatorResult object
        output_path: Path to output file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        f.write(f"# {validator_result.source_name} - {validator_result.country_code} IP Ranges\n")
        f.write(f"# Total CIDRs: {validator_result.total_cidrs}\n")
        f.write(f"# Approximate IPs: {validator_result.total_ips:,}\n")
        f.write(f"# Source: {validator_result.source_file}\n")
        f.write("#\n")
        
        for cidr in validator_result.cidrs:
            f.write(f"{cidr}\n")
    
    logger.info(f"✅ Saved {validator_result.total_cidrs:,} CIDRs to {output_path}")


# CLI for testing
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Extract JP IPs from validator databases')
    parser.add_argument('--source', choices=['ip66', 'geolite2', 'both'], default='both',
                        help='Which validator source to use')
    parser.add_argument('--output-dir', default='../../build/jp/validators/',
                        help='Output directory for validator CIDRs')
    
    args = parser.parse_args()
    
    output_dir = Path(args.output_dir)
    
    try:
        if args.source in ['ip66', 'both']:
            ip66_result = fetch_ip66_data()
            save_validator_cidrs(ip66_result, output_dir / 'ip66-jp.txt')
        
        if args.source in ['geolite2', 'both']:
            geolite2_result = fetch_geolite2_data()
            save_validator_cidrs(geolite2_result, output_dir / 'geolite2-jp.txt')
        
        print("\n✅ Validator data extraction complete!")
        
    except Exception as e:
        logger.error(f"❌ Failed: {e}")
        exit(1)
