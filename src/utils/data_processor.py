"""
Data Processing Utilities
Handles reading, matching, and processing of placement test data
"""

import pandas as pd
import os
from .column_mapper import map_results_columns, extract_mapped_columns, print_column_mapping


def grammar_score_to_level(score):
    """
    Convert grammar score (out of 30) to level

    Args:
        score: Grammar score (1-30)

    Returns:
        Level string: Beginner, Elementary, or Pre-Int
    """
    if pd.isna(score):
        return ''

    score = float(score)
    if score <= 10:
        return 'Beginner'
    elif score <= 20:
        return 'Elementary'
    else:
        return 'Pre-Int'


def load_excel_or_csv(file_path):
    """
    Load data from Excel or CSV file

    Args:
        file_path: Path to file (can be .xlsx, .xls, or .csv)

    Returns:
        pandas DataFrame
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    file_ext = os.path.splitext(file_path)[1].lower()

    if file_ext in ['.xlsx', '.xls']:
        return pd.read_excel(file_path)
    elif file_ext == '.csv':
        return pd.read_csv(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_ext}. Use .xlsx, .xls, or .csv")


def extract_results_columns(results_df, config=None, name_col_index=None,
                            student_num_col_index=None, total_points_col_index=None,
                            writing_col_index=None):
    """
    Extract relevant columns from Microsoft Forms results export

    NEW: Uses smart column mapping by name first, falls back to indices

    Args:
        results_df: DataFrame from Microsoft Forms export
        config: Optional TestConfig object with column indices as fallback
        name_col_index: (LEGACY) Column index for student name
        student_num_col_index: (LEGACY) Column index for student number
        total_points_col_index: (LEGACY) Column index for grammar score
        writing_col_index: (LEGACY) Column index for writing response

    Returns:
        DataFrame with standardized columns: Name, Student Number, Grammar Score, Writing Response
    """
    # Try smart column mapping first
    try:
        column_map = map_results_columns(results_df, config)
        print_column_mapping(column_map)
        return extract_mapped_columns(results_df, column_map)
    except Exception as e:
        print(f"⚠️  Smart column mapping failed: {e}")
        print("   Falling back to index-based mapping...")

        # Fall back to legacy index-based extraction
        # Use provided indices or config indices
        if config:
            name_idx = name_col_index if name_col_index is not None else config.results_name_col_index
            num_idx = student_num_col_index if student_num_col_index is not None else config.results_student_num_col_index
            grammar_idx = total_points_col_index if total_points_col_index is not None else config.results_total_points_col_index
            writing_idx = writing_col_index if writing_col_index is not None else config.results_writing_col_index
        else:
            # Use provided indices or defaults
            name_idx = name_col_index if name_col_index is not None else 8
            num_idx = student_num_col_index if student_num_col_index is not None else 11
            grammar_idx = total_points_col_index if total_points_col_index is not None else 5
            writing_idx = writing_col_index if writing_col_index is not None else 107

        results_clean = results_df[[
            results_df.columns[name_idx],
            results_df.columns[num_idx],
            results_df.columns[grammar_idx],
            results_df.columns[writing_idx]
        ]].copy()

        results_clean.columns = ['Name', 'Student Number', 'Grammar Score', 'Writing Response']

        return results_clean


def match_students_to_results(form_list_df, results_df,
                              form_list_name_col='Name',
                              form_list_num_col='Student Number',
                              results_name_col='Name',
                              results_num_col='Student Number'):
    """
    Match student form list to test results

    Args:
        form_list_df: DataFrame with student roster
        results_df: DataFrame with test results
        form_list_name_col: Column name for names in form list
        form_list_num_col: Column name for student numbers in form list
        results_name_col: Column name for names in results
        results_num_col: Column name for student numbers in results

    Returns:
        Merged DataFrame with all students and their results (if available)
    """
    # Clean up form list - remove empty rows
    form_list_clean = form_list_df.dropna(subset=[form_list_name_col]).copy()

    # Merge on student number (left join to keep all students)
    merged_df = form_list_clean.merge(
        results_df,
        left_on=form_list_num_col,
        right_on=results_num_col,
        how='left',
        suffixes=('_form', '_result')
    )

    # Use form list name as primary (in case of discrepancies)
    if f'{results_name_col}_form' in merged_df.columns:
        merged_df['Name'] = merged_df[f'{results_name_col}_form']

    # Clean up duplicate columns
    cols_to_drop = [col for col in merged_df.columns if col.endswith('_form') or col.endswith('_result')]
    for col in cols_to_drop:
        if col.replace('_form', '') in merged_df.columns or col.replace('_result', '') in merged_df.columns:
            merged_df.drop(columns=[col], inplace=True, errors='ignore')

    return merged_df


def create_grading_sheet(master_df, results_df):
    """
    Update master grading sheet with new test results

    Master sheet has simple columns: Name, Student Number, Grammar Score, Writing Score, Speaking Score
    Internally we also track Writing Response for grading, but it's not in final output

    Args:
        master_df: DataFrame with master grading sheet (may already have some scores)
        results_df: DataFrame with processed test results (Name, Student Number, Grammar Score, Writing Response)

    Returns:
        DataFrame with columns: Name, Student Number, Grammar Score, Writing Score, Speaking Score,
        Writing Response (internal), Writing Level (internal), Writing Justification (internal)
    """
    # Ensure master sheet has required columns (simple master + internal tracking)
    master_cols = ['Name', 'Student Number', 'Grammar Score', 'Writing Score', 'Speaking Score']
    internal_cols = ['Writing Response', 'Writing Level', 'Writing Justification']
    all_cols = master_cols + internal_cols

    for col in all_cols:
        if col not in master_df.columns:
            master_df[col] = ''

    # Update master sheet with new test results
    # For each student in results, update their grammar score and writing response
    for idx, result_row in results_df.iterrows():
        student_num = result_row['Student Number']

        # Find matching student in master sheet
        master_idx = master_df[master_df['Student Number'] == student_num].index

        if len(master_idx) > 0:
            # Update grammar score (raw number) and writing response
            master_df.loc[master_idx[0], 'Grammar Score'] = result_row['Grammar Score']
            master_df.loc[master_idx[0], 'Writing Response'] = result_row['Writing Response']
        else:
            # Student not in master list - add them
            new_row = {col: '' for col in all_cols}
            new_row['Name'] = result_row['Name']
            new_row['Student Number'] = student_num
            new_row['Grammar Score'] = result_row['Grammar Score']
            new_row['Writing Response'] = result_row['Writing Response']
            master_df = pd.concat([master_df, pd.DataFrame([new_row])], ignore_index=True)

    # Reorder columns (master cols first, then internal tracking)
    column_order = master_cols + internal_cols

    # Keep any extra columns from master sheet
    extra_cols = [col for col in master_df.columns if col not in column_order]
    final_columns = column_order + extra_cols

    master_df = master_df[[col for col in final_columns if col in master_df.columns]]

    return master_df


def print_data_summary(form_list_df, results_df, grading_df):
    """Print summary of data processing"""
    print(f"\n{'='*80}")
    print("DATA SUMMARY")
    print(f"{'='*80}\n")

    students_with_results = grading_df['Grammar Score'].notna().sum()
    students_without = len(grading_df) - students_with_results

    print(f"  Master Sheet:        {len(form_list_df):>3} students")
    print(f"  Test Submissions:    {len(results_df):>3} submissions")
    print(f"  Completed Test:      {students_with_results:>3} students")
    print(f"  Missing Test:        {students_without:>3} students")

    # List students who didn't complete
    no_results = grading_df[grading_df['Grammar Score'].isna()]
    if len(no_results) > 0:
        print(f"\n  ⚠️  Students without test results:")
        for _, row in no_results.iterrows():
            print(f"      • {row['Name']} ({row['Student Number']})")

    print(f"\n{'='*80}\n")


def save_grading_sheet(df, output_path):
    """
    Save grading sheet to Excel and CSV with final output format

    Args:
        df: DataFrame to save
        output_path: Path to output file (without extension)

    Returns:
        Tuple of (xlsx_path, csv_path)
    """
    # Remove extension if provided
    output_base = os.path.splitext(output_path)[0]

    # Create final output DataFrame with specific column order
    output_df = pd.DataFrame()

    # Column 1: Number (1-x)
    output_df['#'] = range(1, len(df) + 1)

    # Column 2: Name
    output_df['Name'] = df['Name']

    # Column 3: Student Number
    output_df['Student Number'] = df['Student Number']

    # Column 4: Speaking Score
    output_df['Speaking Score'] = df.get('Speaking Score', '')

    # Column 5: Grammar Score (as level, but keep raw score in a hidden column for reference)
    output_df['Grammar Score'] = df['Grammar Score'].apply(grammar_score_to_level)

    # Column 6: Writing Score (as level)
    output_df['Writing Score'] = df.get('Writing Level', '')

    # Column 7: Class Assignment (empty for admin to fill)
    output_df['Class Assignment'] = ''

    # Save both formats
    xlsx_path = f"{output_base}.xlsx"
    csv_path = f"{output_base}.csv"

    output_df.to_excel(xlsx_path, index=False)
    output_df.to_csv(csv_path, index=False)

    print(f"✅ Grading sheet saved:")
    print(f"   - {xlsx_path}")
    print(f"   - {csv_path}")

    return xlsx_path, csv_path
