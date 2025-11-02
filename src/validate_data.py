#!/usr/bin/env python3
"""
Data Validation Script

Checks master grading sheet for:
- Duplicate student numbers
- Duplicate names
- Missing data (students without scores)
- Invalid data formats

Usage:
    python validate_data.py <test_directory>

Example:
    python validate_data.py AF_Sem2_2025
"""

import sys
import os
from pathlib import Path
import pandas as pd

# Add src directory to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from utils.data_processor import load_excel_or_csv
from config.test_config import DEFAULT_CONFIG


def check_duplicates(df, column_name):
    """
    Check for duplicate values in a column

    Args:
        df: DataFrame to check
        column_name: Name of column to check

    Returns:
        List of duplicate values
    """
    duplicates = df[df.duplicated(column_name, keep=False)][column_name].unique()
    return list(duplicates)


def check_missing_data(df):
    """
    Check for missing scores in master sheet

    Args:
        df: Master grading sheet DataFrame

    Returns:
        Dict with lists of students missing each type of score
    """
    missing = {
        'grammar': [],
        'writing': [],
        'speaking': []
    }

    for idx, row in df.iterrows():
        name = row['Name']
        student_num = row['Student Number']

        if pd.isna(row.get('Grammar Score')) or row.get('Grammar Score') == '':
            missing['grammar'].append(f"{name} ({student_num})")

        if pd.isna(row.get('Writing Score')) or row.get('Writing Score') == '':
            missing['writing'].append(f"{name} ({student_num})")

        if pd.isna(row.get('Speaking Score')) or row.get('Speaking Score') == '':
            missing['speaking'].append(f"{name} ({student_num})")

    return missing


def validate_speaking_scores(df):
    """
    Validate speaking score format and provide warnings for unusual values

    Args:
        df: Master grading sheet DataFrame

    Returns:
        List of students with potentially invalid speaking scores
    """
    warnings = []
    valid_bases = ['beginner', 'elementary', 'pre-int', 'pre-intermediate', 'intermediate']

    for idx, row in df.iterrows():
        speaking = str(row.get('Speaking Score', '')).strip().lower()

        if speaking and speaking not in ['', 'nan']:
            # Extract base level (remove +/-)
            base_level = speaking.replace('+', '').replace('-', '').strip()

            if base_level not in valid_bases:
                warnings.append(f"{row['Name']} ({row['Student Number']}): '{row.get('Speaking Score')}'")

    return warnings


def main(test_directory):
    """
    Main validation workflow

    Args:
        test_directory: Path to directory containing master sheet
    """
    print("\n" + "="*80)
    print("DATA VALIDATION")
    print("="*80)

    # Setup paths
    config = DEFAULT_CONFIG
    test_dir = Path(test_directory)

    if not test_dir.exists():
        print(f"❌ Error: Directory not found: {test_dir}")
        return

    master_sheet_path = test_dir / config.master_sheet_file

    print(f"\nTest Directory: {test_dir}")
    print(f"Master Sheet: {config.master_sheet_file}")

    # Load master sheet
    print(f"\n{'='*80}")
    print("Loading Master Sheet")
    print(f"{'='*80}")

    try:
        if master_sheet_path.exists():
            master_df = load_excel_or_csv(str(master_sheet_path))
        elif master_sheet_path.with_suffix('.csv').exists():
            master_df = load_excel_or_csv(str(master_sheet_path.with_suffix('.csv')))
        else:
            print(f"❌ Error: Master sheet not found: {master_sheet_path}")
            return

        print(f"✅ Loaded {len(master_df)} students")

    except Exception as e:
        print(f"❌ Error loading master sheet: {e}")
        return

    # Run validation checks
    issues_found = False

    # Check 1: Duplicate student numbers
    print(f"\n{'='*80}")
    print("CHECK 1: Duplicate Student Numbers")
    print(f"{'='*80}\n")

    dup_nums = check_duplicates(master_df, 'Student Number')
    if dup_nums:
        issues_found = True
        print(f"  ⚠️  Found {len(dup_nums)} duplicate student numbers:\n")
        for num in dup_nums:
            students = master_df[master_df['Student Number'] == num]['Name'].tolist()
            print(f"      • {num}: {', '.join(students)}")
    else:
        print("  ✅ No duplicate student numbers")

    # Check 2: Duplicate names
    print(f"\n{'='*80}")
    print("CHECK 2: Duplicate Names")
    print(f"{'='*80}\n")

    dup_names = check_duplicates(master_df, 'Name')
    if dup_names:
        issues_found = True
        print(f"  ⚠️  Found {len(dup_names)} duplicate names:\n")
        for name in dup_names:
            students = master_df[master_df['Name'] == name]['Student Number'].tolist()
            print(f"      • {name}: {', '.join(students)}")
    else:
        print("  ✅ No duplicate names")

    # Check 3: Missing data
    print(f"\n{'='*80}")
    print("CHECK 3: Missing Scores")
    print(f"{'='*80}\n")

    missing = check_missing_data(master_df)

    total_missing = len(missing['grammar']) + len(missing['writing']) + len(missing['speaking'])

    if total_missing == 0:
        print("  ✅ All students have complete scores")
    else:
        if missing['grammar']:
            issues_found = True
            print(f"  ⚠️  Grammar Score:  {len(missing['grammar']):>3} students missing")
        else:
            print(f"  ✅ Grammar Score:  All students have scores")

        if missing['writing']:
            issues_found = True
            print(f"  ⚠️  Writing Score:  {len(missing['writing']):>3} students missing")
        else:
            print(f"  ✅ Writing Score:  All students have scores")

        if missing['speaking']:
            issues_found = True
            print(f"  ⚠️  Speaking Score: {len(missing['speaking']):>3} students missing")
        else:
            print(f"  ✅ Speaking Score: All students have scores")

    # Check 4: Speaking score format
    print(f"\n{'='*80}")
    print("CHECK 4: Speaking Score Format")
    print(f"{'='*80}\n")

    speaking_warnings = validate_speaking_scores(master_df)
    if speaking_warnings:
        issues_found = True
        print(f"  ⚠️  {len(speaking_warnings)} students with unusual speaking scores:\n")
        for warning in speaking_warnings:
            print(f"      • {warning}")
    else:
        print("  ✅ All speaking scores look valid")

    # Summary
    print(f"\n{'='*80}")
    if issues_found:
        print("⚠️  VALIDATION COMPLETE - Issues found!")
        print(f"{'='*80}")
        print("\nPlease review and fix the issues above before generating class list.")
    else:
        print("✅ VALIDATION COMPLETE - No issues found!")
        print(f"{'='*80}")
        print("\nReady to generate class list:")
        print(f"  python src/generate_class_list.py {test_directory}")

    print(f"\n{'='*80}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\n❌ Error: Please provide test directory")
        print("\nUsage:")
        print("  python validate_data.py <test_directory>")
        print("\nExample:")
        print("  python validate_data.py AF_Sem2_2025")
        print()
        sys.exit(1)

    test_dir = sys.argv[1]
    main(test_dir)
