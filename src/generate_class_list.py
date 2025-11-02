#!/usr/bin/env python3
"""
Generate Class List

Generates final class list from master grading sheet with:
- Fuzzy matching for speaking scores
- Proper sorting with +/- modifiers
- Clean output format

Usage:
    python generate_class_list.py <test_directory>

Example:
    python generate_class_list.py AF_Sem2_2025
"""

import sys
import os
from pathlib import Path
import pandas as pd
from difflib import get_close_matches
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Add src directory to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from utils.data_processor import load_excel_or_csv, grammar_score_to_level
from config.test_config import DEFAULT_CONFIG


# Speaking score level mappings with fuzzy matching
SPEAKING_LEVELS = {
    'beginner': 1,
    'elementary': 2,
    'pre-int': 3,
    'pre-intermediate': 3,
    'intermediate': 4,
    'upper-intermediate': 5,
    'advanced': 6
}


def normalize_speaking_score(score_str):
    """
    Parse and normalize speaking score with +/- modifiers

    Args:
        score_str: Raw speaking score string (e.g., "Beginner +", "Elementary-")

    Returns:
        Tuple of (normalized_level_name, modifier, sort_key)
        modifier is one of: '+', '', '-'
        sort_key is used for sorting (higher = later in list)
    """
    if pd.isna(score_str) or str(score_str).strip() == '':
        return ('Unknown', '', 999)

    score_str = str(score_str).strip().lower()

    # Extract modifier
    modifier = ''
    if '+' in score_str:
        modifier = '+'
        score_str = score_str.replace('+', '').strip()
    elif '-' in score_str:
        modifier = '-'
        score_str = score_str.replace('-', '').strip()

    # Clean up common variations
    score_str = score_str.replace('elem', 'elementary')
    score_str = score_str.replace('pre int', 'pre-int')
    score_str = score_str.replace('preint', 'pre-int')
    score_str = score_str.replace('pre intermediate', 'pre-intermediate')

    # Try exact match first
    if score_str in SPEAKING_LEVELS:
        base_level = score_str
    else:
        # Try fuzzy matching
        matches = get_close_matches(score_str, SPEAKING_LEVELS.keys(), n=1, cutoff=0.6)
        if matches:
            base_level = matches[0]
        else:
            # Unknown level - put at end
            return (score_str.title(), modifier, 999)

    # Calculate sort key
    # Within each level: - (weakest, lower key) comes first, then regular, then + (strongest, higher key) comes last
    level_num = SPEAKING_LEVELS[base_level]
    if modifier == '-':
        sort_key = level_num * 10 + 1  # Weakest first
    elif modifier == '+':
        sort_key = level_num * 10 + 9  # Strongest last
    else:
        sort_key = level_num * 10 + 5  # Regular in middle

    # Normalize level name for display
    level_display = {
        'beginner': 'Beginner',
        'elementary': 'Elementary',
        'pre-int': 'Pre-Int',
        'pre-intermediate': 'Pre-Int',
        'intermediate': 'Intermediate',
        'upper-intermediate': 'Upper-Int',
        'advanced': 'Advanced'
    }

    return (level_display.get(base_level, base_level.title()), modifier, sort_key)


def assign_classes(master_df):
    """
    Assign students to classes based on speaking level

    Classes are determined by the base speaking level (ignoring +/- modifiers):
    - Beginner (+/-) → Beginner
    - Elementary (+/-) → Elementary
    - Pre-Int (+/-) → Pre-Int
    - Intermediate (+/-) → Intermediate
    - etc.

    Args:
        master_df: Master DataFrame with parsed speaking levels

    Returns:
        List of class assignments
    """
    assignments = []

    for idx, row in master_df.iterrows():
        # Use the base speaking level (without modifier) as class name
        base_level = row['_speaking_level']
        assignments.append(base_level)

    return assignments


def format_excel_file(xlsx_path):
    """
    Apply formatting to the Excel file:
    - Auto-adjust column widths
    - Add colors to differentiate classes
    - Format headers
    - Add borders

    Args:
        xlsx_path: Path to Excel file
    """
    wb = load_workbook(xlsx_path)
    ws = wb.active

    # Color scheme for classes
    class_colors = {
        'BEGINNER': 'FFE6E6',      # Light red
        'ELEMENTARY': 'FFF4E6',     # Light orange
        'PRE-INT': 'E6F3FF',        # Light blue
        'INTERMEDIATE': 'E6FFE6',   # Light green
        'UPPER-INT': 'F0E6FF',      # Light purple
        'ADVANCED': 'FFE6F0'        # Light pink
    }

    # Define styles
    header_font = Font(bold=True, size=12, color='FFFFFF')
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')

    section_header_font = Font(bold=True, size=14, color='000000')

    center_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    left_alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Format column headers (row 1)
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_alignment
        cell.border = thin_border

    # Track current class for coloring
    current_class = None
    current_fill = None
    header_rows_to_merge = []  # Track rows that need merging

    # Format data rows
    for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        first_cell_value = str(row[0].value) if row[0].value else ''

        # Check if this is a class header row
        if '▬▬▬' in first_cell_value:
            # Extract class name
            for class_name in class_colors.keys():
                if class_name in first_cell_value:
                    current_class = class_name
                    current_fill = PatternFill(start_color=class_colors[class_name],
                                              end_color=class_colors[class_name],
                                              fill_type='solid')
                    break

            # Track this row for merging
            header_rows_to_merge.append(row_idx)

            # Format section header
            for cell in row:
                cell.font = section_header_font
                cell.fill = PatternFill(start_color='D9D9D9', end_color='D9D9D9', fill_type='solid')
                cell.alignment = center_alignment
                cell.border = thin_border

        # Check if this is a blank row
        elif all(cell.value is None or str(cell.value).strip() == '' for cell in row):
            continue

        # This is a data row
        else:
            for col_idx, cell in enumerate(row):
                # Apply class color
                if current_fill:
                    cell.fill = current_fill

                # Alignment
                if col_idx == 0:  # # column
                    cell.alignment = center_alignment
                else:
                    cell.alignment = left_alignment

                # Border
                cell.border = thin_border

    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)

        for cell in column:
            try:
                cell_value = str(cell.value) if cell.value else ''
                if len(cell_value) > max_length:
                    max_length = len(cell_value)
            except:
                pass

        # Set column width with some padding
        adjusted_width = min(max_length + 2, 50)  # Max width of 50
        ws.column_dimensions[column_letter].width = adjusted_width

    # Merge class header rows across all columns
    num_cols = ws.max_column
    for row_idx in header_rows_to_merge:
        # Merge from column A to the last column
        ws.merge_cells(start_row=row_idx, start_column=1,
                      end_row=row_idx, end_column=num_cols)
        # Re-apply center alignment after merge
        ws.cell(row=row_idx, column=1).alignment = center_alignment

    # Freeze top row
    ws.freeze_panes = 'A2'

    # Save formatted workbook
    wb.save(xlsx_path)


def generate_class_list(master_df):
    """
    Generate final class list with separate sections per class

    Args:
        master_df: Master grading sheet DataFrame

    Returns:
        DataFrame with final class list format (with section breaks)
    """
    # Parse speaking scores
    master_df['_speaking_parsed'] = master_df['Speaking Score'].apply(normalize_speaking_score)
    master_df['_speaking_level'] = master_df['_speaking_parsed'].apply(lambda x: x[0])
    master_df['_speaking_modifier'] = master_df['_speaking_parsed'].apply(lambda x: x[1])
    master_df['_sort_key'] = master_df['_speaking_parsed'].apply(lambda x: x[2])

    # Sort by speaking score (with +/- positioning)
    # Sort in ascending order so weakest (Beginner) appears first
    master_df = master_df.sort_values('_sort_key', ascending=True).reset_index(drop=True)

    # Assign classes based on speaking level
    master_df['_class'] = master_df['_speaking_level']

    # Get unique classes in sorted order
    classes = master_df['_class'].unique()

    # Build output with sections
    output_rows = []

    for class_name in classes:
        # Skip completely empty class names, but include 'Unknown' if no speaking scores
        if not class_name:
            continue

        class_students = master_df[master_df['_class'] == class_name].reset_index(drop=True)

        if len(class_students) == 0:
            continue

        # Add class header row
        # Use special character to prevent Excel from treating as formula
        header_row = {
            '#': f'▬▬▬ {class_name.upper()} ▬▬▬',
            'Name': '',
            'Student Number': '',
            'Speaking Score': '',
            'Grammar Score': '',
            'Writing Score': '',
            'Class Assignment': ''
        }
        output_rows.append(header_row)

        # Add students in this class
        for idx, student in class_students.iterrows():
            row = {
                '#': idx + 1,
                'Name': student['Name'],
                'Student Number': student['Student Number'],
                'Speaking Score': f"{student['_speaking_level']} {student['_speaking_modifier']}".strip(),
                'Grammar Score': grammar_score_to_level(student['Grammar Score']),
                'Writing Score': student['Writing Score'],
                'Class Assignment': student['_class']
            }
            output_rows.append(row)

        # Add blank row between sections
        blank_row = {col: '' for col in ['#', 'Name', 'Student Number', 'Speaking Score', 'Grammar Score', 'Writing Score', 'Class Assignment']}
        output_rows.append(blank_row)

    # Convert to DataFrame
    output_df = pd.DataFrame(output_rows)

    return output_df


def main(test_directory):
    """
    Main workflow to generate class list

    Args:
        test_directory: Path to directory containing master sheet
    """
    print("\n" + "="*80)
    print("CLASS LIST GENERATION")
    print("="*80)

    # Setup paths
    config = DEFAULT_CONFIG
    test_dir = Path(test_directory)

    if not test_dir.exists():
        print(f"❌ Error: Directory not found: {test_dir}")
        return

    master_sheet_path = test_dir / config.master_sheet_file
    output_path = test_dir / config.output_file

    print(f"\nTest Directory: {test_dir}")
    print(f"Master Sheet: {config.master_sheet_file}")
    print(f"Output: {config.output_file}.xlsx/csv")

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

    # Check for missing data
    print(f"\n{'='*80}")
    print("Checking Data Completeness")
    print(f"{'='*80}\n")

    missing_any = False
    for col in ['Grammar Score', 'Writing Score', 'Speaking Score']:
        missing_count = master_df[col].isna().sum() + (master_df[col] == '').sum()
        if missing_count > 0:
            print(f"  ⚠️  {col:<15} {missing_count:>3} students missing")
            missing_any = True
        else:
            print(f"  ✅ {col:<15} Complete")

    if missing_any:
        print(f"\n  ⚠️  Warning: Some students are missing scores.")
        print(f"      Class list will still be generated, but may be incomplete.")

    print()

    # Generate class list
    print(f"\n{'='*80}")
    print("Generating Class List")
    print(f"{'='*80}")

    try:
        class_list_df = generate_class_list(master_df)

        # Save output
        xlsx_path = f"{output_path}.xlsx"
        csv_path = f"{output_path}.csv"

        # Save Excel (unformatted first)
        class_list_df.to_excel(xlsx_path, index=False)

        # Apply formatting to Excel file
        print(f"✅ Class list generated!")
        print(f"   Applying formatting...")
        format_excel_file(xlsx_path)

        # Save CSV with UTF-8 BOM for Excel compatibility with Vietnamese characters
        class_list_df.to_csv(csv_path, index=False, encoding='utf-8-sig')

        print(f"✅ Formatting complete!")
        print(f"\n   Saved to:")
        print(f"   - {xlsx_path}")
        print(f"   - {csv_path}")

        # Print summary
        print(f"\n{'='*80}")
        print("CLASS DISTRIBUTION")
        print(f"{'='*80}\n")

        # Group by class assignment
        class_counts = class_list_df.groupby('Class Assignment').size().reset_index(name='Count')

        for _, row in class_counts.iterrows():
            print(f"  {row['Class Assignment']:<15} {row['Count']:>3} students")

        print(f"\n{'='*80}")
        print("SPEAKING LEVEL DISTRIBUTION")
        print(f"{'='*80}\n")

        # Group by speaking score
        speaking_counts = class_list_df.groupby('Speaking Score').size().reset_index(name='Count')

        for _, row in speaking_counts.iterrows():
            print(f"  {row['Speaking Score']:<25} {row['Count']:>3} students")

        print(f"\n{'='*80}")
        print("✅ CLASS LIST GENERATION COMPLETE!")
        print(f"{'='*80}\n")

    except Exception as e:
        print(f"❌ Error generating class list: {e}")
        import traceback
        traceback.print_exc()
        return


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\n❌ Error: Please provide test directory")
        print("\nUsage:")
        print("  python generate_class_list.py <test_directory>")
        print("\nExample:")
        print("  python generate_class_list.py AF_Sem2_2025")
        print()
        sys.exit(1)

    test_dir = sys.argv[1]
    main(test_dir)
