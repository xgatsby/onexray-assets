#!/usr/bin/env python3
"""
Demo script for CSV parser functionality.

This script demonstrates how to use the parse_dbip_csv function
to parse DB-IP Country CSV files and filter for Japan entries.
"""

from pathlib import Path
from fetch_geoip import parse_dbip_csv, ParseError


def main():
    """Demonstrate CSV parser functionality."""
    
    # Use the test fixture as example
    fixture_path = Path(__file__).parent.parent.parent / "tests" / "jp" / "fixtures" / "sample_dbip.csv"
    
    if not fixture_path.exists():
        print(f"Sample file not found: {fixture_path}")
        print("Please run this from the project root or ensure test fixtures exist.")
        return 1
    
    print("=" * 70)
    print("DB-IP CSV Parser Demo")
    print("=" * 70)
    print()
    
    try:
        # Parse the CSV file
        print(f"Parsing CSV: {fixture_path.name}")
        result = parse_dbip_csv(fixture_path)
        
        print(f"\n✓ Successfully parsed CSV file")
        print(f"  Total entries: {result.total_entries}")
        print(f"  Columns: {list(result.entries.columns)}")
        print()
        
        # Show all entries
        print("All entries:")
        print("-" * 70)
        for idx, row in result.entries.iterrows():
            print(f"  {row['ip_range_start']:15} - {row['ip_range_end']:15} [{row['country_code']}]")
        print()
        
        # Filter for Japan
        jp_entries = result.entries[result.entries['country_code'] == 'JP']
        print(f"Japan (JP) entries: {len(jp_entries)}")
        print("-" * 70)
        for idx, row in jp_entries.iterrows():
            print(f"  {row['ip_range_start']:15} - {row['ip_range_end']:15}")
        print()
        
        # Show summary statistics
        print("Summary by country:")
        print("-" * 70)
        country_counts = result.entries['country_code'].value_counts()
        for country, count in country_counts.items():
            print(f"  {country}: {count} entries")
        print()
        
        print("=" * 70)
        print("Demo completed successfully!")
        print("=" * 70)
        
        return 0
        
    except ParseError as e:
        print(f"\n✗ Parse error: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
