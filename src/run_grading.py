#!/usr/bin/env python3
"""
Grading Workflow Orchestrator

Streamlined grading workflow that combines:
1. Load results and master sheet
2. Update grammar scores
3. Grade writing with AI
4. Auto-validate data
5. Prompt for speaking scores
6. Generate final class list

Usage:
    python run_grading.py <test_directory> [--mock]

Examples:
    python run_grading.py AF_Sem2_2025
    python run_grading.py AF_Sem2_2025 --mock
"""

import sys
import os
from pathlib import Path
import pandas as pd

# Add src_v2 directory to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from graders.writing_grader import check_api_key, grade_writing_column, print_grading_summary
from graders.mock_grader import grade_writing_column_mock, print_grading_summary_mock
from utils.data_processor import (
    load_excel_or_csv,
    extract_results_columns,
    create_grading_sheet,
    print_data_summary
)
from config.test_config import DEFAULT_CONFIG
from validate_data import (
    check_duplicates,
    check_missing_data,
    validate_speaking_scores
)
from generate_class_list import generate_class_list, format_excel_file


def run_validation(master_df):
    """
    Run validation checks and return whether data is valid

    Args:
        master_df: Master grading sheet DataFrame

    Returns:
        Tuple of (is_valid, error_messages)
    """
    print(f"\n{'='*80}")
    print("AUTO-VALIDATION")
    print(f"{'='*80}\n")

    errors = []
    is_valid = True

    # Check 1: Duplicate student numbers
    print("Checking for duplicate student numbers...")
    dup_nums = check_duplicates(master_df, 'Student Number')
    if dup_nums:
        is_valid = False
        errors.append(f"Found {len(dup_nums)} duplicate student numbers")
        for num in dup_nums:
            students = master_df[master_df['Student Number'] == num]['Name'].tolist()
            errors.append(f"  • {num}: {', '.join(students)}")
        print(f"  ⚠️  {errors[-len(dup_nums)-1]}")
    else:
        print("  ✅ No duplicate student numbers")

    # Check 2: Duplicate names
    print("\nChecking for duplicate names...")
    dup_names = check_duplicates(master_df, 'Name')
    if dup_names:
        is_valid = False
        errors.append(f"Found {len(dup_names)} duplicate names")
        for name in dup_names:
            students = master_df[master_df['Name'] == name]['Student Number'].tolist()
            errors.append(f"  • {name}: {', '.join(students)}")
        print(f"  ⚠️  {errors[-len(dup_names)-1]}")
    else:
        print("  ✅ No duplicate names")

    # Check 3: Missing scores (just warnings for now, not errors)
    print("\nChecking for missing scores...")
    missing = check_missing_data(master_df)

    if missing['grammar']:
        print(f"  ⚠️  Grammar Score:  {len(missing['grammar']):>3} students missing")
    else:
        print(f"  ✅ Grammar Score:  All students have scores")

    if missing['writing']:
        print(f"  ⚠️  Writing Score:  {len(missing['writing']):>3} students missing")
    else:
        print(f"  ✅ Writing Score:  All students have scores")

    if missing['speaking']:
        print(f"  ⚠️  Speaking Score: {len(missing['speaking']):>3} students missing")
    else:
        print(f"  ✅ Speaking Score: All students have scores")

    # Check 4: Speaking score format
    print("\nChecking speaking score formats...")
    speaking_warnings = validate_speaking_scores(master_df)
    if speaking_warnings:
        print(f"  ⚠️  {len(speaking_warnings)} students with unusual speaking scores")
        for warning in speaking_warnings[:5]:  # Show first 5
            print(f"      • {warning}")
        if len(speaking_warnings) > 5:
            print(f"      ... and {len(speaking_warnings) - 5} more")
    else:
        print("  ✅ All speaking scores look valid")

    print()
    return is_valid, errors


def main(test_directory, use_mock=False):
    """
    Main grading orchestration workflow

    Args:
        test_directory: Path to directory containing test files
        use_mock: If True, use mock grader instead of OpenAI API
    """
    print("\n" + "="*80)
    print("PLACEMENT TEST GRADING WORKFLOW")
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
        if results_path.exists():
            results_raw = load_excel_or_csv(str(results_path))
        elif results_path.with_suffix('.csv').exists():
            results_raw = load_excel_or_csv(str(results_path.with_suffix('.csv')))
        else:
            print(f"❌ Error: Results file not found: {results_path} or .csv version")
            return

        # Extract relevant columns (uses smart column mapping!)
        results_df = extract_results_columns(results_raw, config=config)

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

        # Save only the master columns
        master_output_df = pd.DataFrame()
        master_output_df['Name'] = grading_df['Name']
        master_output_df['Student Number'] = grading_df['Student Number']
        master_output_df['Grammar Score'] = grading_df['Grammar Score']
        master_output_df['Writing Score'] = grading_df['Writing Level']  # Use level name
        master_output_df['Speaking Score'] = grading_df['Speaking Score']

        xlsx_path = f"{master_output_path}.xlsx"
        csv_path = f"{master_output_path}.csv"

        master_output_df.to_excel(xlsx_path, index=False)
        master_output_df.to_csv(csv_path, index=False, encoding='utf-8-sig')

        print(f"✅ Master sheet updated:")
        print(f"   - {xlsx_path}")
        print(f"   - {csv_path}")

    except Exception as e:
        print(f"❌ Error saving master sheet: {e}")
        return

    # Step 6: Auto-validate data
    is_valid, errors = run_validation(master_output_df)

    if not is_valid:
        print(f"\n{'='*80}")
        print("⚠️  VALIDATION FAILED")
        print(f"{'='*80}")
        print("\nPlease fix the errors above before proceeding to class list generation.")
        print(f"\n{'='*80}\n")
        return

    # Step 7: Prompt for speaking scores
    print(f"\n{'='*80}")
    print("STEP 6: Add Speaking Scores")
    print(f"{'='*80}")

    has_speaking = (master_output_df['Speaking Score'] != '').sum()

    if has_speaking == 0:
        print(f"\n⚠️  No speaking scores found.")
        print(f"\nPlease:")
        print(f"  1. Open {xlsx_path}")
        print(f"  2. Fill in the Speaking Score column")
        print(f"     (Format: Beginner, Elementary, Pre-Int, Intermediate)")
        print(f"     (Can add modifiers: Beginner +, Elementary -)")
        print(f"  3. Save the file")

        response = input(f"\nPress Enter when speaking scores are added (or 'q' to quit): ")

        if response.lower() == 'q':
            print("\n✅ Grading paused. Resume by running this script again.")
            return

        # Reload master sheet with speaking scores
        master_output_df = pd.read_excel(xlsx_path)

    # Step 7: Generate final class list
    print(f"\n{'='*80}")
    print("STEP 7: Generating Final Class List")
    print(f"{'='*80}")

    try:
        # Check for missing speaking scores
        missing_speaking = (master_output_df['Speaking Score'] == '').sum()
        if missing_speaking > 0:
            print(f"\n⚠️  Warning: {missing_speaking} students still missing speaking scores")
            response = input("Continue anyway? (y/n): ")
            if response.lower() != 'y':
                print("\n✅ Generation cancelled. Add speaking scores and run again.")
                return

        # Generate class list
        class_list_df = generate_class_list(master_output_df)

        # Save output
        output_path = test_dir / config.output_file
        xlsx_output = f"{output_path}.xlsx"
        csv_output = f"{output_path}.csv"

        class_list_df.to_excel(xlsx_output, index=False)

        # Apply formatting
        print(f"✅ Class list generated!")
        print(f"   Applying formatting...")
        format_excel_file(xlsx_output)

        # Save CSV
        class_list_df.to_csv(csv_output, index=False, encoding='utf-8-sig')

        print(f"✅ Formatting complete!")
        print(f"\n   Saved to:")
        print(f"   - {xlsx_output}")
        print(f"   - {csv_output}")

        # Print summary
        print(f"\n{'='*80}")
        print("CLASS DISTRIBUTION")
        print(f"{'='*80}\n")

        if 'Class Assignment' in class_list_df.columns and class_list_df['Class Assignment'].notna().any():
            class_counts = class_list_df.groupby('Class Assignment').size().reset_index(name='Count')
            for _, row in class_counts.iterrows():
                if row['Class Assignment']:  # Skip empty
                    print(f"  {row['Class Assignment']:<15} {row['Count']:>3} students")
        else:
            print("  (No class assignments - add speaking scores to generate classes)")

        print(f"\n{'='*80}")
        print("✅ GRADING WORKFLOW COMPLETE!")
        print(f"{'='*80}")
        print(f"\nFinal output: {xlsx_output}")
        print(f"\n{'='*80}\n")

    except Exception as e:
        print(f"❌ Error generating class list: {e}")
        import traceback
        traceback.print_exc()
        return


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\n❌ Error: Please provide test directory")
        print("\nUsage:")
        print("  python run_grading.py <test_directory> [--mock]")
        print("\nExamples:")
        print("  python run_grading.py AF_Sem2_2025")
        print("  python run_grading.py AF_Sem2_2025 --mock")
        print()
        sys.exit(1)

    test_dir = sys.argv[1]
    use_mock = '--mock' in sys.argv
    main(test_dir, use_mock=use_mock)
