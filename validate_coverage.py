#!/usr/bin/env python3
"""
Validate that all rows from Excel file are processed (either submitted or have validation errors).
Ensures no rows are skipped during automation.
"""

import os
import sys
import pandas as pd
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

EXCEL_FILE = os.getenv("EXCEL_FILE", "data.xlsx")
SUBMITTED_FILE = ".session/submitted_cccd.txt"
VALIDATION_ERRORS_FILE = ".session/validation_errors.json"


def load_excel_cccds(filepath):
    """Load all CCCD numbers from Excel file."""
    try:
        dtype_dict = {"Số CCCD": str, "SĐT": str}
        df = pd.read_excel(filepath, dtype=dtype_dict)
        
        if "Số CCCD" not in df.columns:
            print(f"ERROR: Column 'Số CCCD' not found in {filepath}")
            print(f"Available columns: {list(df.columns)}")
            return []
        
        # Extract and normalize CCCD numbers
        cccds = []
        for index, row in df.iterrows():
            cccd = row.get("Số CCCD")
            if pd.notna(cccd):
                cccd_str = str(cccd).strip()
                # Add leading zero if missing
                if cccd_str and not cccd_str.startswith("0"):
                    cccd_str = "0" + cccd_str
                cccds.append({
                    "index": index,
                    "cccd": cccd_str,
                    "name": row.get("Họ và tên", "Unknown")
                })
        
        print(f"Loaded {len(cccds)} rows from {filepath}")
        return cccds
    except Exception as e:
        print(f"ERROR reading Excel file: {e}")
        return []


def load_submitted_cccds(filepath):
    """Load submitted CCCD numbers from text file. Returns both set and list."""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                submitted_list = [line.strip() for line in f if line.strip()]
            submitted_set = set(submitted_list)
            print(f"Loaded {len(submitted_set)} unique submitted records from {filepath} ({len(submitted_list)} total lines)")
            return submitted_set, submitted_list
        else:
            print(f"WARNING: {filepath} not found (no submissions yet)")
            return set(), []
    except Exception as e:
        print(f"ERROR reading submitted file: {e}")
        return set(), []


def load_validation_errors(filepath):
    """Load validation errors from JSON file."""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                errors = json.load(f)
            print(f"Loaded {len(errors)} validation errors from {filepath}")
            return errors
        else:
            print(f"WARNING: {filepath} not found (no validation errors yet)")
            return []
    except Exception as e:
        print(f"ERROR reading validation errors file: {e}")
        return []


def validate_coverage():
    """Main validation logic."""
    print("=" * 70)
    print("VALIDATION: Checking Excel row coverage")
    print("=" * 70)
    print()
    
    # Load data
    excel_rows = load_excel_cccds(EXCEL_FILE)
    submitted_cccds, submitted_list = load_submitted_cccds(SUBMITTED_FILE)
    validation_errors = load_validation_errors(VALIDATION_ERRORS_FILE)
    
    if not excel_rows:
        print("\nERROR: No Excel data to validate")
        return False
    
    # Extract CCCDs from validation errors
    error_cccds = set()
    for error in validation_errors:
        cccd = error.get("cccd")
        if cccd:
            error_cccds.add(str(cccd).strip())
    
    print()
    print("-" * 70)
    print("SUMMARY")
    print("-" * 70)
    print(f"Total Excel rows:           {len(excel_rows)}")
    print(f"Submitted successfully:    {len(submitted_cccds)} ({len(submitted_list)} total entries)")
    print(f"Validation errors:          {len(error_cccds)}")
    print(f"Total processed:           {len(submitted_cccds) + len(error_cccds)}")
    print()
    
    # Find missing rows
    missing_rows = []
    for row in excel_rows:
        cccd = row["cccd"]
        if cccd not in submitted_cccds and cccd not in error_cccds:
            missing_rows.append(row)
    
    # Find duplicates in submitted
    all_cccds = [r["cccd"] for r in excel_rows]
    duplicate_cccds = [cccd for cccd in set(all_cccds) if all_cccds.count(cccd) > 1]
    
    # Find rows with empty/missing CCCD
    empty_cccd_rows = [r for r in excel_rows if not r["cccd"]]
    
    # Report results
    if missing_rows:
        print(f"⚠️  MISSING ROWS: {len(missing_rows)}")
        print("-" * 70)
        for row in missing_rows:
            print(f"  Row {row['index']}: CCCD={row['cccd']}, Name={row['name']}")
        print()
    else:
        print("✓ All Excel rows are accounted for (submitted or validation errors)")
        print()
    
    if duplicate_cccds:
        print(f"⚠️  DUPLICATE CCCDs in Excel: {len(duplicate_cccds)}")
        print("-" * 70)
        for cccd in duplicate_cccds:
            rows_with_cccd = [r for r in excel_rows if r["cccd"] == cccd]
            indices = [r["index"] for r in rows_with_cccd]
            print(f"  CCCD {cccd} appears in rows: {indices}")
        print()
    
    if empty_cccd_rows:
        print(f"⚠️  ROWS WITH EMPTY/MISSING CCCD: {len(empty_cccd_rows)}")
        print("-" * 70)
        for row in empty_cccd_rows:
            print(f"  Row {row['index']}: Name={row['name']}")
        print()
    
    # Check for CCCDs in submitted/errors that don't exist in Excel
    excel_cccd_set = set([r["cccd"] for r in excel_rows])
    submitted_not_in_excel = submitted_cccds - excel_cccd_set
    errors_not_in_excel = error_cccds - excel_cccd_set
    
    # Calculate discrepancy
    total_processed = len(submitted_cccds) + len(error_cccds)
    total_excel = len(excel_rows)
    discrepancy = total_processed - total_excel
    
    print("=" * 70)
    print("DISCREPANCY ANALYSIS")
    print("=" * 70)
    print(f"Total processed (submitted + errors): {total_processed}")
    print(f"Total Excel rows:                    {total_excel}")
    print(f"Difference:                          {discrepancy:+d}")
    print()
    
    # Count occurrences in submitted and errors files
    from collections import Counter
    submitted_counter = Counter(submitted_list)
    errors_counter = Counter([e.get("cccd") for e in validation_errors if e.get("cccd")])
    
    # Find duplicates in submitted
    submitted_duplicates = {cccd: count for cccd, count in submitted_counter.items() if count > 1}
    # Find duplicates in errors
    errors_duplicates = {cccd: count for cccd, count in errors_counter.items() if count > 1}
    
    if submitted_duplicates:
        print(f"⚠️  DUPLICATES IN SUBMITTED (DƯ): {len(submitted_duplicates)} CCCDs")
        print("-" * 70)
        for cccd, count in sorted(submitted_duplicates.items()):
            print(f"  {cccd}: appears {count} times")
        print()
    
    if errors_duplicates:
        print(f"⚠️  DUPLICATES IN ERRORS (DƯ): {len(errors_duplicates)} CCCDs")
        print("-" * 70)
        for cccd, count in sorted(errors_duplicates.items()):
            print(f"  {cccd}: appears {count} times")
        print()
    
    if submitted_not_in_excel:
        print(f"⚠️  SUBMITTED CCCDs NOT IN EXCEL (DƯ): {len(submitted_not_in_excel)}")
        print("-" * 70)
        for cccd in sorted(submitted_not_in_excel):
            print(f"  {cccd}")
        print()
    
    if errors_not_in_excel:
        print(f"⚠️  ERROR CCCDs NOT IN EXCEL (DƯ): {len(errors_not_in_excel)}")
        print("-" * 70)
        for cccd in sorted(errors_not_in_excel):
            print(f"  {cccd}")
        print()
    
    # Final verdict
    print("=" * 70)
    if missing_rows:
        print("❌ VALIDATION FAILED: Some rows are missing from processing")
        print(f"   Missing {len(missing_rows)} out of {len(excel_rows)} rows")
        return False
    elif duplicate_cccds or empty_cccd_rows or submitted_not_in_excel or errors_not_in_excel:
        print("⚠️  VALIDATION WARNING: Coverage complete but data quality issues found")
        return True
    else:
        print("✅ VALIDATION PASSED: All rows accounted for, no data quality issues")
        return False


if __name__ == "__main__":
    success = validate_coverage()
    sys.exit(0 if success else 1)
