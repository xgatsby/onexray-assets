"""
GeoIP Normalization Script for OneXray Japan GeoData Pipeline

This script integrates the complete GeoIP normalization pipeline:
1. Load DB-IP CSV database
2. Filter for Japan (JP) entries
3. Convert IP ranges to CIDR notation
4. Remove duplicates
5. Save normalized output

Task: 1.4.6 - Create normalize_geoip.py script
Dependencies: 1.4.1, 1.4.2, 1.4.3, 1.4.4

Usage:
    python normalize_geoip.py [--input INPUT_CSV] [--output OUTPUT_TXT] [--verbose]
"""

import argparse
import logging
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd

# Import pipeline components
from fetch_geoip import filter_jp_entries, parse_dbip_csv
from cidr_converter import convert_ranges_to_cidrs, save_cidrs_to_file

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class NormalizedGeoIP:
    """
    Result of GeoIP normalization pipeline.
    
    Attributes:
        output_file: Path to the output CIDR file
        total_entries: Total entries in source database
        jp_entries: Number of Japan entries found
        cidrs_generated: Number of CIDR blocks generated
        duplicates_removed: Number of duplicate CIDRs removed
        source_database: Path to source database
        timestamp: When normalization was performed
        snapshot_date: Date of the source data snapshot
        validation_passed: Whether all validations passed
        statistics: Detailed statistics dictionary
    """
    output_file: str
    total_entries: int
    jp_entries: int
    cidrs_generated: int
    duplicates_removed: int
    source_database: str
    timestamp: str
    snapshot_date: Optional[str]
    validation_passed: bool
    statistics: dict
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            'output_file': self.output_file,
            'total_entries': self.total_entries,
            'jp_entries': self.jp_entries,
            'cidrs_generated': self.cidrs_generated,
            'duplicates_removed': self.duplicates_removed,
            'source_database': self.source_database,
            'timestamp': self.timestamp,
            'snapshot_date': self.snapshot_date,
            'validation_passed': self.validation_passed,
            'statistics': self.statistics
        }
    
    def print_summary(self):
        """Print human-readable summary."""
        print("\n" + "=" * 70)
        print("GeoIP Normalization Summary")
        print("=" * 70)
        print(f"Source Database:     {self.source_database}")
        print(f"Output File:         {self.output_file}")
        print(f"Timestamp:           {self.timestamp}")
        if self.snapshot_date:
            print(f"Snapshot Date:       {self.snapshot_date}")
        print(f"\nProcessing Results:")
        print(f"  Total Entries:     {self.total_entries:,}")
        print(f"  JP Entries:        {self.jp_entries:,} ({self.jp_entries/self.total_entries*100:.2f}%)")
        print(f"  CIDRs Generated:   {self.cidrs_generated:,}")
        print(f"  Duplicates Removed: {self.duplicates_removed:,}")
        print(f"\nValidation:          {'✅ PASSED' if self.validation_passed else '❌ FAILED'}")
        print("=" * 70 + "\n")


class NormalizationError(Exception):
    """Exception raised during normalization pipeline."""
    pass


def normalize_geoip(
    input_csv: str,
    output_txt: str,
    snapshot_date: Optional[str] = None,
    verbose: bool = False
) -> NormalizedGeoIP:
    """
    Execute the complete GeoIP normalization pipeline.
    
    Pipeline Steps:
    1. Parse DB-IP CSV database
    2. Filter for Japan (JP) entries only
    3. Convert IP ranges to CIDR notation
    4. Remove duplicate CIDRs
    5. Save to output file
    
    Args:
        input_csv: Path to DB-IP CSV file (can be .csv or .csv.gz)
        output_txt: Path to output CIDR file
        snapshot_date: Optional snapshot date (extracted from filename if not provided)
        verbose: Enable verbose logging
        
    Returns:
        NormalizedGeoIP: Results with provenance and statistics
        
    Raises:
        NormalizationError: If any pipeline step fails
        FileNotFoundError: If input file doesn't exist
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    logger.info("=" * 70)
    logger.info("Starting GeoIP Normalization Pipeline")
    logger.info("=" * 70)
    
    # Validate input file exists
    input_path = Path(input_csv)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_csv}")
    
    logger.info(f"Input:  {input_csv}")
    logger.info(f"Output: {output_txt}")
    
    timestamp = datetime.now(timezone.utc).isoformat()
    
    try:
        # Step 1: Parse DB-IP CSV
        logger.info("\n[Step 1/4] Parsing DB-IP CSV database...")
        parse_result = parse_dbip_csv(Path(input_csv))
        df = parse_result.entries
        total_entries = parse_result.total_entries
        logger.info(f"✅ Parsed {total_entries:,} entries")
        
        if total_entries == 0:
            raise NormalizationError("No entries found in input database")
        
        # Step 2: Filter for Japan entries
        logger.info("\n[Step 2/4] Filtering for Japan (JP) entries...")
        filter_result = filter_jp_entries(parse_result)
        jp_df = filter_result.entries
        jp_entries = filter_result.total_output
        logger.info(f"✅ Found {jp_entries:,} JP entries ({jp_entries/total_entries*100:.2f}%)")
        
        if jp_entries == 0:
            raise NormalizationError("No Japan entries found in database")
        
        # Step 3: Convert IP ranges to CIDRs
        logger.info("\n[Step 3/4] Converting IP ranges to CIDR notation...")
        cidr_result = convert_ranges_to_cidrs(jp_df, country_code='JP')
        
        if not cidr_result.validation_passed:
            logger.warning("⚠️  CIDR conversion validation warnings present")
        else:
            logger.info("✅ CIDR conversion validated successfully")
        
        logger.info(f"✅ Generated {cidr_result.total_cidrs_output:,} CIDR blocks")
        logger.info(f"   Duplicates removed: {cidr_result.statistics.get('duplicates_removed', 0)}")
        
        # Step 4: Save to output file
        logger.info("\n[Step 4/4] Saving normalized CIDRs to file...")
        output_path = Path(output_txt)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save CIDRs to file
        save_cidrs_to_file(
            cidrs=cidr_result.cidrs,
            output_path=str(output_path),
            country_code='JP',
            add_header=True
        )
        logger.info(f"✅ Saved to {output_txt}")
        
        # Create result object
        result = NormalizedGeoIP(
            output_file=str(output_path.absolute()),
            total_entries=total_entries,
            jp_entries=jp_entries,
            cidrs_generated=cidr_result.total_cidrs_output,
            duplicates_removed=cidr_result.statistics.get('duplicates_removed', 0),
            source_database=str(input_path.absolute()),
            timestamp=timestamp,
            snapshot_date=snapshot_date,
            validation_passed=cidr_result.validation_passed,
            statistics={
                'total_entries': total_entries,
                'jp_entries': jp_entries,
                'non_jp_filtered': total_entries - jp_entries,
                'ipv6_rejected': 0,  # IPv6 is filtered during JP filter
                'cidrs_generated': cidr_result.total_cidrs_output,
                'duplicates_removed': cidr_result.statistics.get('duplicates_removed', 0),
                'ranges_skipped': cidr_result.statistics.get('ranges_skipped', 0),
                'conversion_efficiency': cidr_result.statistics.get('conversion_efficiency', 0)
            }
        )
        
        logger.info("\n" + "=" * 70)
        logger.info("✅ GeoIP Normalization Pipeline Complete")
        logger.info("=" * 70)
        
        return result
        
    except Exception as e:
        logger.error(f"\n❌ Pipeline failed: {e}")
        raise NormalizationError(f"Normalization pipeline failed: {e}") from e


def main():
    """Command-line interface for GeoIP normalization."""
    parser = argparse.ArgumentParser(
        description='Normalize DB-IP database to Japan CIDR list',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use default paths
  python normalize_geoip.py
  
  # Specify custom input/output
  python normalize_geoip.py --input /path/to/dbip.csv --output /path/to/jp-cidrs.txt
  
  # Enable verbose logging
  python normalize_geoip.py --verbose
  
  # Specify snapshot date
  python normalize_geoip.py --snapshot-date 2024-01
        """
    )
    
    parser.add_argument(
        '--input',
        default='../../Database/geolocationDBIPv4.csv',
        help='Path to DB-IP CSV file (default: ../../Database/geolocationDBIPv4.csv)'
    )
    
    parser.add_argument(
        '--output',
        default='../../build/jp/normalized/dbip-jp.txt',
        help='Path to output CIDR file (default: ../../build/jp/normalized/dbip-jp.txt)'
    )
    
    parser.add_argument(
        '--snapshot-date',
        help='Snapshot date of the source data (e.g., 2024-01)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress summary output'
    )
    
    args = parser.parse_args()
    
    try:
        result = normalize_geoip(
            input_csv=args.input,
            output_txt=args.output,
            snapshot_date=args.snapshot_date,
            verbose=args.verbose
        )
        
        if not args.quiet:
            result.print_summary()
        
        # Exit with success
        sys.exit(0)
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
        
    except NormalizationError as e:
        logger.error(f"Normalization failed: {e}")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
