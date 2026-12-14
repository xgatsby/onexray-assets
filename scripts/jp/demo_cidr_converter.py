"""
Demonstration script for CIDR converter functionality.

This script demonstrates:
1. Parsing a DB-IP CSV file
2. Filtering for Japan (JP) entries
3. Converting IP ranges to CIDR notation
4. Validating CIDR coverage
5. Saving CIDRs to file

Usage:
    python scripts/jp/demo_cidr_converter.py
"""

from pathlib import Path
from fetch_geoip import parse_dbip_csv, filter_jp_entries
from cidr_converter import convert_ranges_to_cidrs, save_cidrs_to_file


def main():
    """
    Demonstrate complete pipeline: parse → filter → convert to CIDR.
    """
    print("=" * 70)
    print("CIDR Converter Demonstration")
    print("=" * 70)
    
    # Path to the local DB-IP database
    csv_path = Path(r"d:\GeoIP&GeoSites_db\onexray-assets\data\jp\raw\geolocationDBIPv4.csv")
    
    if not csv_path.exists():
        print(f"\n❌ Error: CSV file not found at {csv_path}")
        print("Please run fetch_geoip.py first to copy the database file.")
        return 1
    
    try:
        # Step 1: Parse the CSV file
        print("\n📋 Step 1: Parsing DB-IP CSV file...")
        parse_result = parse_dbip_csv(
            csv_path,
            required_columns=['start_ip', 'end_ip', 'country_code']
        )
        print(f"✓ Parsed {parse_result.total_entries:,} total entries")
        
        # Step 2: Filter for Japan (JP) entries
        print("\n🇯🇵 Step 2: Filtering for Japan (JP) entries...")
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=True)
        print(f"✓ Filtered to {filter_result.total_output:,} JP entries")
        
        # Step 3: Convert IP ranges to CIDR notation
        print("\n🔄 Step 3: Converting IP ranges to CIDR notation...")
        print("This will convert inclusive IP ranges to minimal CIDR blocks.")
        print("Validation will ensure no address expansion or gaps.\n")
        
        cidr_result = convert_ranges_to_cidrs(
            df=filter_result.entries,
            start_col='start_ip',
            end_col='end_ip',
            country_code='JP',
            validate=True,  # Enable validation
            log=True
        )
        
        # Step 4: Display results
        print("\n" + "=" * 70)
        print("CONVERSION RESULTS")
        print("=" * 70)
        print(f"Input IP Ranges:        {cidr_result.total_ranges_input:,}")
        print(f"Output CIDR Blocks:     {cidr_result.total_cidrs_output:,}")
        print(f"Compression Ratio:      {cidr_result.total_ranges_input / cidr_result.total_cidrs_output:.2f}x")
        print(f"Validation Passed:      {'✓ Yes' if cidr_result.validation_passed else '✗ No'}")
        
        print("\n📊 Statistics:")
        stats = cidr_result.statistics
        print(f"  Duplicates Removed:   {stats['duplicates_removed']:,}")
        print(f"  Skipped Ranges:       {stats['skipped_ranges']:,}")
        print(f"  Min CIDRs per Range:  {stats['min_cidrs_per_range']}")
        print(f"  Max CIDRs per Range:  {stats['max_cidrs_per_range']}")
        print(f"  Avg CIDRs per Range:  {stats['avg_cidrs_per_range']:.2f}")
        
        # Show sample CIDRs
        print(f"\n📋 Sample CIDRs (first 20):")
        for i, cidr in enumerate(cidr_result.cidrs[:20], 1):
            print(f"  {i:2d}. {cidr}")
        
        if len(cidr_result.cidrs) > 20:
            print(f"  ... and {len(cidr_result.cidrs) - 20:,} more")
        
        # Step 5: Save to file
        output_dir = Path(__file__).parent.parent.parent / "build" / "jp" / "normalized"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "jp-cidrs.txt"
        
        print(f"\n💾 Step 4: Saving CIDRs to file...")
        save_cidrs_to_file(
            cidrs=cidr_result.cidrs,
            output_path=str(output_file),
            country_code='JP',
            add_header=True
        )
        print(f"✓ Saved to: {output_file}")
        
        # Demonstrate single range conversion
        print("\n" + "=" * 70)
        print("SINGLE RANGE CONVERSION EXAMPLES")
        print("=" * 70)
        
        from cidr_converter import convert_range_to_cidr
        
        examples = [
            ("1.0.16.0", "1.0.31.255"),
            ("192.168.1.0", "192.168.1.255"),
            ("10.0.0.0", "10.0.0.3"),
            ("172.16.0.0", "172.16.3.255"),
        ]
        
        for start, end in examples:
            cidrs = convert_range_to_cidr(start, end, validate=True)
            print(f"\n  Range: [{start}, {end}]")
            print(f"  CIDRs: {', '.join(cidrs)}")
            print(f"  Count: {len(cidrs)} block(s)")
        
        print("\n" + "=" * 70)
        print("✅ Demonstration complete!")
        print("=" * 70)
        print(f"\n📁 Output file: {output_file}")
        print(f"   Contains {cidr_result.total_cidrs_output:,} CIDR blocks for Japan (JP)")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
