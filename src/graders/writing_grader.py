"""
Writing Grader Module
Uses OpenAI GPT-4o-mini to grade writing samples based on ADF Writing Placement Test Scale
"""

import os
from dotenv import load_dotenv
import time
import json

# Load environment variables
load_dotenv()

# Initialize OpenAI client lazily
_client = None

def get_client():
    """Lazy-load OpenAI client"""
    global _client
    if _client is None:
        from openai import OpenAI
        _client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    return _client

# Writing rubric based on ADF Writing Placement Test Scale
GRADING_RUBRIC = """
You are an expert English language teacher grading writing samples for a placement test.
Grade the student's writing response using the following 3-level scale:

**Level 1 - Beginner**:
- Nil to extremely limited writing ability
- No meaningful content OR disjointed simple sentences, fragments or phrases
- Only conveys immediate surface meaning
- Minimal to no coherent expression

**Level 2 - Elementary**:
- Very limited writing ability
- High level of grammatical and vocabulary errors
- Considerable strain for the reader to understand
- Noticeably simplistic, blunt, or awkward expression
- Few logical conclusions or connections between ideas

**Level 3 - Pre-Int (Pre-Intermediate)**:
- Limited but developing writing ability
- Some meaning conveyed at a basic level, but significant strain for reader
- Meaning sometimes obscured by errors
- Simplistic, inconsistent, or inconclusive arguments
- Lack of cohesion; grammatical errors present
- Unevenly developed or insufficient detail

Task: "Describe a place you like to visit"

Please evaluate the writing sample and respond ONLY with a JSON object in this exact format:
{
  "score": <number 1-3>,
  "level": "<level name: Beginner, Elementary, or Pre-Int>",
  "justification": "<brief explanation of why this score was given>"
}
"""


def check_api_key():
    """Check if OpenAI API key is configured"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found in environment variables.\n"
            "Please create a .env file with your OpenAI API key:\n"
            "  OPENAI_API_KEY=sk-your-api-key-here"
        )
    return api_key


def grade_writing_sample(writing_text, verbose=True):
    """
    Grade a single writing sample using GPT-4o-mini

    Args:
        writing_text: The student's writing response
        verbose: Whether to print grading details

    Returns:
        dict with score, level, and justification
    """
    if not writing_text or str(writing_text).strip() == '' or str(writing_text).lower() == 'nan':
        return {
            "score": 1,
            "level": "Beginner",
            "justification": "No response provided"
        }

    try:
        response = get_client().chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": GRADING_RUBRIC},
                {"role": "user", "content": f"Grade this writing sample:\n\n{writing_text}"}
            ],
            response_format={"type": "json_object"},
            temperature=0.3  # Lower temperature for more consistent grading
        )

        result = json.loads(response.choices[0].message.content)

        if verbose:
            print(f"   Score: {result['score']} ({result['level']})")
            print(f"   Reason: {result['justification'][:80]}...")

        return result

    except Exception as e:
        print(f"   ❌ Error grading sample: {e}")
        return {
            "score": 0,
            "level": "Error",
            "justification": f"Error during grading: {str(e)}"
        }


def grade_writing_column(df, writing_column_name, student_name_col='Name', student_number_col='Student Number', delay=0.5):
    """
    Grade all writing samples in a dataframe column

    Args:
        df: pandas DataFrame with student data
        writing_column_name: Name of column containing writing responses
        student_name_col: Name of column containing student names
        student_number_col: Name of column containing student numbers
        delay: Delay in seconds between API calls to avoid rate limits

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
    print(f"\nGrading {total_to_grade} writing samples using GPT-4o-mini...")
    print(f"{'='*80}")

    graded_count = 0
    for index, row in df.iterrows():
        if str(row[writing_column_name]).strip() and str(row[writing_column_name]).lower() != 'nan':
            student_name = row.get(student_name_col, 'Unknown')
            student_number = row.get(student_number_col, 'Unknown')
            writing_text = row[writing_column_name]

            print(f"\n[{graded_count + 1}/{total_to_grade}] {student_name} ({student_number})...")

            # Grade the writing
            result = grade_writing_sample(writing_text, verbose=True)

            # Update the dataframe
            df.at[index, 'Writing Score'] = result['score']
            df.at[index, 'Writing Level'] = result['level']
            df.at[index, 'Writing Justification'] = result['justification']

            graded_count += 1

            # Delay to avoid rate limits
            if graded_count < total_to_grade:
                time.sleep(delay)

    print(f"\n{'='*80}")
    print(f"✅ Grading complete! {graded_count} samples graded.")

    return df


def print_grading_summary(df):
    """Print summary statistics of grading results"""
    print(f"\n{'='*80}")
    print("GRADING SUMMARY")
    print(f"{'='*80}")

    total_students = len(df)
    graded_students = (df['Writing Score'] != '').sum()

    print(f"\nTotal students: {total_students}")
    print(f"Writing samples graded: {graded_students}")

    if graded_students > 0:
        print(f"\n{'Score':<8} {'Level':<20} {'Count':<8} {'Percentage':<10}")
        print("-" * 50)

        score_counts = df[df['Writing Score'] != '']['Writing Score'].value_counts().sort_index()
        for score, count in score_counts.items():
            if score != 0:  # Skip error scores
                level_name = df[df['Writing Score'] == score].iloc[0]['Writing Level']
                percentage = (count / graded_students) * 100
                print(f"{score:<8} {level_name:<20} {count:<8} {percentage:.1f}%")

    print(f"{'='*80}\n")
