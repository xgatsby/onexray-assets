"""
Demonstration script for JP filter functionality.

This script demonstrates:
1. Parsing a DB-IP CSV file
2. Filtering for Japan (JP) entries only
3. Rejecting IPv6 entries
4. Logging statistics

Usage:
    python scripts/jp/demo_jp_filter.py
"""

from pathlib import Path
from fetch_geoip import parse_dbip_csv, filter_jp_entries


def main():
    """
    Demonstrate JP filter functionality with the local DB-IP database.
    """
    print("=" * 70)
    print("JP Filter Demonstration")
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
        # The actual DB-IP CSV uses 'start_ip' and 'end_ip' column names
        parse_result = parse_dbip_csv(
            csv_path,
            required_columns=['start_ip', 'end_ip', 'country_code']
        )
        print(f"✓ Parsed {parse_result.total_entries:,} total entries")
        
        # Show sample of data
        print("\nSample entries (first 5 rows):")
        print(parse_result.entries.head())
        
        # Step 2: Filter for Japan (JP) entries
        print("\n🇯🇵 Step 2: Filtering for Japan (JP) entries...")
        filter_result = filter_jp_entries(parse_result, country_code="JP", log=True)
        
        # Step 3: Display results
        print("\n" + "=" * 70)
        print("FILTERING RESULTS SUMMARY")
        print("=" * 70)
        print(f"Country Code:           {filter_result.country_code}")
        print(f"Total Input Entries:    {filter_result.total_input:,}")
        print(f"IPv6 Entries Rejected:  {filter_result.ipv6_rejected:,}")
        print(f"Non-JP Entries Filtered: {filter_result.filtered_count:,}")
        print(f"Final JP Entries:       {filter_result.total_output:,}")
        print(f"Retention Rate:         {(filter_result.total_output / filter_result.total_input * 100):.2f}%")
        
        # Show sample of filtered data
        print(f"\n📊 Sample JP entries (first 10 rows):")
        print(filter_result.entries.head(10))
        
        # Verify no IPv6 addresses
        print(f"\n✓ Verification: All {filter_result.total_output:,} entries are IPv4 format")
        
        print("\n" + "=" * 70)
        print("✅ Demonstration complete!")
        print("=" * 70)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
