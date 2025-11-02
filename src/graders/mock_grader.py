"""
Mock Writing Grader

Provides mock grades for testing without calling OpenAI API
Useful for rapid iteration and testing
"""

import random
import time


def grade_writing_sample_mock(writing_text, verbose=False):
    """
    Generate mock grade for writing sample

    Args:
        writing_text: The writing sample text
        verbose: Whether to print grading details

    Returns:
        dict with score, level, and justification
    """
    if not writing_text or str(writing_text).strip() == '' or str(writing_text).lower() == 'nan':
        return {
            "score": 0,
            "level": "",
            "justification": ""
        }

    # Simple heuristic based on text length and basic features
    text_len = len(str(writing_text))
    word_count = len(str(writing_text).split())

    # Determine score based on length (simple heuristic)
    if word_count < 10:
        score = 1
        level = "Beginner"
        justification = "Very short response with minimal content."
    elif word_count < 30:
        score = 2
        level = "Elementary"
        justification = "Basic response with some grammatical issues."
    else:
        score = 3
        level = "Pre-Int"
        justification = "Adequate response with developing writing ability."

    # Add some randomness
    if random.random() > 0.7:
        score = max(1, score - 1) if random.random() > 0.5 else min(3, score + 1)
        level = {1: "Beginner", 2: "Elementary", 3: "Pre-Int"}[score]

    if verbose:
        print(f"   Score: {score} ({level})")
        print(f"   Reason: {justification}")

    return {
        "score": score,
        "level": level,
        "justification": justification
    }


def grade_writing_column_mock(df, writing_column_name, student_name_col='Name',
                               student_number_col='Student Number', delay=0.05):
    """
    Grade all writing samples using mock grader (no API calls)

    Args:
        df: pandas DataFrame with student data
        writing_column_name: Name of column containing writing responses
        student_name_col: Name of column containing student names
        student_number_col: Name of column containing student numbers
        delay: Delay in seconds between grades (minimal for mock)

    Returns:
        DataFrame with added columns: Writing Score, Writing Level, Writing Justification
    """
    # Ensure columns exist
    if 'Writing Score' not in df.columns:
        df['Writing Score'] = ''
    if 'Writing Level' not in df.columns:
        df['Writing Level'] = ''
    if 'Writing Justification' not in df.columns:
        df['Writing Justification'] = ''

    # Count how many need grading
    total_to_grade = df[writing_column_name].notna().sum()
    print(f"\n🎭 MOCK MODE: Grading {total_to_grade} writing samples...")
    print(f"{'='*80}\n")

    graded_count = 0
    for index, row in df.iterrows():
        if str(row[writing_column_name]).strip() and str(row[writing_column_name]).lower() != 'nan':
            student_name = row.get(student_name_col, 'Unknown')
            student_number = row.get(student_number_col, 'Unknown')
            writing_text = row[writing_column_name]

            print(f"[{graded_count + 1}/{total_to_grade}] {student_name} ({student_number})...", end=' ')

            # Grade the writing
            result = grade_writing_sample_mock(writing_text, verbose=False)

            print(f"Score: {result['score']} ({result['level']})")

            # Update the dataframe
            df.at[index, 'Writing Score'] = result['score']
            df.at[index, 'Writing Level'] = result['level']
            df.at[index, 'Writing Justification'] = result['justification']

            graded_count += 1

            # Minimal delay
            time.sleep(delay)

    return df


def print_grading_summary_mock(df):
    """Print summary of mock grading results"""
    print(f"\n{'='*80}")
    print(f"✅ Mock grading complete!")
    print(f"{'='*80}\n")

    # Count by level
    level_counts = df['Writing Level'].value_counts()

    print(f"{'Score':<10} {'Level':<20} {'Count':<10} {'Percentage':<10}")
    print("-" * 50)

    for score in [1, 2, 3]:
        level_df = df[df['Writing Score'] == score]
        if len(level_df) > 0:
            level_name = level_df.iloc[0]['Writing Level']
            count = len(level_df)
            percentage = (count / len(df[df['Writing Score'].notna()])) * 100
            print(f"{score:<10} {level_name:<20} {count:<10} {percentage:.1f}%")

    print(f"{'='*80}\n")
