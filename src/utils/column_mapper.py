"""
Column Mapper Utility
Intelligently maps column names in Microsoft Forms exports to expected fields
"""

from difflib import get_close_matches
import pandas as pd


# Column name mappings - maps our internal field names to possible column names
COLUMN_MAPPINGS = {
    'name': [
        'Name',
        'Student name',
        'Full name',
        'Student Name',
        'Tên',  # Vietnamese
    ],
    'student_number': [
        'Student Number',
        'Student ID',
        'ID',
        'Student No',
        'Number',
        'Mã sinh viên',  # Vietnamese
    ],
    'grammar_score': [
        'Total points',
        'Points',
        'Score',
        'Grammar Score',
        'Test Score',
        'Điểm',  # Vietnamese
    ],
    'writing_response': [
        'Long answer',
        'Writing response',
        'Essay',
        'Writing',
        'Written response',
        'Long text answer',
    ]
}


def find_column_by_name(df, field_name, fuzzy_threshold=0.6):
    """
    Find a column in DataFrame by matching against possible names

    Args:
        df: pandas DataFrame
        field_name: Internal field name (e.g., 'name', 'student_number')
        fuzzy_threshold: Minimum similarity score for fuzzy matching (0-1)

    Returns:
        Column name if found, None otherwise
    """
    if field_name not in COLUMN_MAPPINGS:
        raise ValueError(f"Unknown field name: {field_name}")

    possible_names = COLUMN_MAPPINGS[field_name]
    columns = df.columns.tolist()

    # Try exact match first (case-insensitive)
    for possible_name in possible_names:
        for col in columns:
            if str(col).strip().lower() == possible_name.lower():
                return col

    # Try fuzzy matching
    for possible_name in possible_names:
        matches = get_close_matches(possible_name.lower(),
                                   [c.lower() for c in columns],
                                   n=1,
                                   cutoff=fuzzy_threshold)
        if matches:
            # Find the original column name (with proper casing)
            for col in columns:
                if col.lower() == matches[0]:
                    return col

    return None


def find_column_by_index(df, index):
    """
    Safely get column name by index

    Args:
        df: pandas DataFrame
        index: Column index (0-based)

    Returns:
        Column name if index is valid, None otherwise
    """
    if 0 <= index < len(df.columns):
        return df.columns[index]
    return None


def map_results_columns(results_df, config=None):
    """
    Map Microsoft Forms results columns to standard field names

    Tries to use column names first, falls back to indices from config

    Args:
        results_df: DataFrame from Microsoft Forms export
        config: Optional TestConfig with fallback column indices

    Returns:
        Dict mapping field names to actual column names
        Example: {'name': 'Student name', 'student_number': 'Student Number', ...}
    """
    column_map = {}

    # Try to find columns by name first
    for field in ['name', 'student_number', 'grammar_score', 'writing_response']:
        col_name = find_column_by_name(results_df, field)
        if col_name:
            column_map[field] = col_name

    # If we couldn't find all columns by name, try using config indices
    if len(column_map) < 4 and config:
        # Fallback to index-based mapping
        if 'name' not in column_map:
            col = find_column_by_index(results_df, config.results_name_col_index)
            if col:
                column_map['name'] = col

        if 'student_number' not in column_map:
            col = find_column_by_index(results_df, config.results_student_num_col_index)
            if col:
                column_map['student_number'] = col

        if 'grammar_score' not in column_map:
            col = find_column_by_index(results_df, config.results_total_points_col_index)
            if col:
                column_map['grammar_score'] = col

        if 'writing_response' not in column_map:
            col = find_column_by_index(results_df, config.results_writing_col_index)
            if col:
                column_map['writing_response'] = col

    return column_map


def extract_mapped_columns(results_df, column_map):
    """
    Extract columns from results DataFrame using column map

    Args:
        results_df: DataFrame from Microsoft Forms export
        column_map: Dict from map_results_columns()

    Returns:
        DataFrame with standardized columns: Name, Student Number, Grammar Score, Writing Response
    """
    if len(column_map) < 4:
        missing = set(['name', 'student_number', 'grammar_score', 'writing_response']) - set(column_map.keys())
        raise ValueError(f"Could not find required columns: {missing}")

    # Extract the columns
    extracted = pd.DataFrame()
    extracted['Name'] = results_df[column_map['name']]
    extracted['Student Number'] = results_df[column_map['student_number']]
    extracted['Grammar Score'] = results_df[column_map['grammar_score']]
    extracted['Writing Response'] = results_df[column_map['writing_response']]

    return extracted


def print_column_mapping(column_map):
    """
    Print the column mapping for debugging

    Args:
        column_map: Dict from map_results_columns()
    """
    print("\nColumn Mapping:")
    print("=" * 60)
    for field, col_name in column_map.items():
        print(f"  {field:20} → '{col_name}'")
    print("=" * 60)
