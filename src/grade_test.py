#!/usr/bin/env python3
"""
Placement Test Grading - Main Script

This script processes placement test results and grades writing samples.

Usage:
    python grade_test.py <test_directory> [--mock]

Examples:
    python grade_test.py AF_Sem2_2025
    python grade_test.py AF_Sem2_2025 --mock

The test directory should contain:
    - master_grading_sheet.xlsx (or .csv) - Master grading sheet with student names and numbers
    - results.xlsx (or .csv) - Exported results from Microsoft Forms

The script will update:
    - master_grading_sheet.xlsx - Updated with grammar and writing scores
"""

import sys
import os
from pathlib import Path
import pandas as pd

# Add src directory to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from graders.writing_grader import check_api_key, grade_writing_column, print_grading_summary
from graders.mock_grader import grade_writing_column_mock, print_grading_summary_mock
from utils.data_processor import (
    load_excel_or_csv,
    extract_results_columns,
    create_grading_sheet,
    print_data_summary,
    save_grading_sheet
)
from config.test_config import DEFAULT_CONFIG


def main(test_directory, use_mock=False):
    """
    Main grading workflow

    Args:
        test_directory: Path to directory containing test files
        use_mock: If True, use mock grader instead of OpenAI API
    """
    print("\n" + "="*80)
    print("PLACEMENT TEST GRADING SYSTEM")
    if use_mock:
        print("🎭 MOCK MODE - No API calls will be made")
    print("="*80)

    # Check API key (only if not using mock)
    if not use_mock:
        try:
            check_api_key()
            print("✅ OpenAI API key found")
        except ValueError as e:
            print(f"❌ {e}")
            print("\n💡 Tip: Use --mock flag to test without API key")
            return
    else:
        print("✅ Mock mode enabled - skipping API key check")

    # Setup paths
    config = DEFAULT_CONFIG
    test_dir = Path(test_directory)

    if not test_dir.exists():
        print(f"❌ Error: Directory not found: {test_dir}")
        return

    master_sheet_path = test_dir / config.master_sheet_file
    results_path = test_dir / config.results_file

    print(f"\nTest Directory: {test_dir}")
    print(f"Master Sheet: {config.master_sheet_file}")
    print(f"Results: {config.results_file}")

    # Step 1: Load master grading sheet
    print(f"\n{'='*80}")
    print("STEP 1: Loading Master Grading Sheet")
    print(f"{'='*80}")

    try:
        # Try .xlsx first, then .csv
        if master_sheet_path.exists():
            master_df = load_excel_or_csv(str(master_sheet_path))
        elif master_sheet_path.with_suffix('.csv').exists():
            master_df = load_excel_or_csv(str(master_sheet_path.with_suffix('.csv')))
        else:
            print(f"❌ Error: Master sheet not found: {master_sheet_path} or .csv version")
            return

        print(f"✅ Loaded {len(master_df)} students from master sheet")

    except Exception as e:
        print(f"❌ Error loading master sheet: {e}")
        return

    # Step 2: Load and process results
    print(f"\n{'='*80}")
    print("STEP 2: Loading Test Results")
    print(f"{'='*80}")

    try:
        # Try .xlsx first, then .csv
        if results_path.exists():
            results_raw = load_excel_or_csv(str(results_path))
        elif results_path.with_suffix('.csv').exists():
            results_raw = load_excel_or_csv(str(results_path.with_suffix('.csv')))
        else:
            print(f"❌ Error: Results file not found: {results_path} or .csv version")
            return

        # Extract relevant columns (now uses smart column mapping!)
        results_df = extract_results_columns(
            results_raw,
            config=config  # Pass config for fallback indices
        )

        print(f"✅ Loaded {len(results_df)} test submissions")

    except Exception as e:
        print(f"❌ Error loading results: {e}")
        return

    # Step 3: Update master sheet with test results
    print(f"\n{'='*80}")
    print("STEP 3: Updating Master Sheet with Test Results")
    print(f"{'='*80}")

    try:
        grading_df = create_grading_sheet(master_df, results_df)
        print_data_summary(master_df, results_df, grading_df)

    except Exception as e:
        print(f"❌ Error updating master sheet: {e}")
        return

    # Step 4: Grade writing samples
    print(f"\n{'='*80}")
    print("STEP 4: Grading Writing Samples")
    print(f"{'='*80}")

    try:
        if use_mock:
            grading_df = grade_writing_column_mock(
                grading_df,
                writing_column_name='Writing Response',
                student_name_col='Name',
                student_number_col='Student Number',
                delay=0.05
            )
            print_grading_summary_mock(grading_df)
        else:
            grading_df = grade_writing_column(
                grading_df,
                writing_column_name='Writing Response',
                student_name_col='Name',
                student_number_col='Student Number',
                delay=0.5
            )
            print_grading_summary(grading_df)

    except Exception as e:
        print(f"❌ Error grading writing samples: {e}")
        return

    # Step 5: Save updated master sheet
    print(f"\n{'='*80}")
    print("STEP 5: Saving Updated Master Sheet")
    print(f"{'='*80}")

    try:
        # Save back to master sheet
        master_output_path = test_dir / config.master_sheet_file.replace('.xlsx', '').replace('.csv', '')

        # Save only the master columns (not internal tracking columns)
        # Note: Writing Score in master is the level name (from Writing Level column)
        master_output_df = pd.DataFrame()
        master_output_df['Name'] = grading_df['Name']
        master_output_df['Student Number'] = grading_df['Student Number']
        master_output_df['Grammar Score'] = grading_df['Grammar Score']
        master_output_df['Writing Score'] = grading_df['Writing Level']  # Use level name, not numeric score
        master_output_df['Speaking Score'] = grading_df['Speaking Score']

        xlsx_path = f"{master_output_path}.xlsx"
        csv_path = f"{master_output_path}.csv"

        master_output_df.to_excel(xlsx_path, index=False)
        # Save CSV with UTF-8 BOM for Excel compatibility
        master_output_df.to_csv(csv_path, index=False, encoding='utf-8-sig')

        print(f"✅ Master sheet updated:")
        print(f"   - {xlsx_path}")
        print(f"   - {csv_path}")

        print(f"\n{'='*80}")
        print("✅ GRADING COMPLETE!")
        print(f"{'='*80}")
        print(f"\nNext steps:")
        print(f"  1. Add speaking scores to {config.master_sheet_file}")
        print(f"  2. Run: python src/validate_data.py {test_directory}")
        print(f"  3. Run: python src/generate_class_list.py {test_directory}")
        print(f"\n{'='*80}\n")

    except Exception as e:
        print(f"❌ Error saving master sheet: {e}")
        return


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\n❌ Error: Please provide test directory")
        print("\nUsage:")
        print("  python grade_test.py <test_directory> [--mock]")
        print("\nExamples:")
        print("  python grade_test.py AF_Sem2_2025")
        print("  python grade_test.py AF_Sem2_2025 --mock")
        print()
        sys.exit(1)

    test_dir = sys.argv[1]
    use_mock = '--mock' in sys.argv
    main(test_dir, use_mock=use_mock)
