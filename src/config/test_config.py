"""
Test Configuration
Configure column mappings for different test formats
"""


class TestConfig:
    """Configuration for processing placement test data"""

    def __init__(self,
                 # File names
                 master_sheet_file='master_grading_sheet.xlsx',
                 results_file='results.xlsx',
                 output_file='class_list_graded',

                 # Form list column names
                 form_list_name_col='Name',
                 form_list_student_num_col='Student Number',

                 # Results column indices (Microsoft Forms export format)
                 results_name_col_index=8,
                 results_student_num_col_index=11,
                 results_total_points_col_index=5,
                 results_writing_col_index=107,

                 # Output column names
                 output_name_col='Name',
                 output_student_num_col='Student Number',
                 output_grammar_col='Grammar Score',
                 output_writing_score_col='Writing Score',
                 output_speaking_col='Speaking Score',
                 output_writing_response_col='Writing Response',
                 output_writing_level_col='Writing Level',
                 output_writing_justification_col='Writing Justification'):
        """
        Initialize test configuration

        Args:
            master_sheet_file: Name of the master grading sheet file
            results_file: Name of the results file
            output_file: Base name for output files (without extension)
            form_list_name_col: Column name for student names in master sheet
            form_list_student_num_col: Column name for student numbers in master sheet
            results_name_col_index: Column index for names in results (0-based)
            results_student_num_col_index: Column index for student numbers in results
            results_total_points_col_index: Column index for total points/grammar score
            results_writing_col_index: Column index for writing response
        """
        # File names
        self.master_sheet_file = master_sheet_file
        self.results_file = results_file
        self.output_file = output_file

        # Form list columns
        self.form_list_name_col = form_list_name_col
        self.form_list_student_num_col = form_list_student_num_col

        # Results column indices
        self.results_name_col_index = results_name_col_index
        self.results_student_num_col_index = results_student_num_col_index
        self.results_total_points_col_index = results_total_points_col_index
        self.results_writing_col_index = results_writing_col_index

        # Output columns
        self.output_name_col = output_name_col
        self.output_student_num_col = output_student_num_col
        self.output_grammar_col = output_grammar_col
        self.output_writing_score_col = output_writing_score_col
        self.output_speaking_col = output_speaking_col
        self.output_writing_response_col = output_writing_response_col
        self.output_writing_level_col = output_writing_level_col
        self.output_writing_justification_col = output_writing_justification_col


# Default configuration for standard ADF placement tests
DEFAULT_CONFIG = TestConfig()


# Example custom configuration
CUSTOM_CONFIG_EXAMPLE = TestConfig(
    master_sheet_file='student_roster.xlsx',
    results_file='test_export.xlsx',
    output_file='final_grades',
    # Adjust column indices if your Microsoft Forms export is different
    results_name_col_index=8,
    results_student_num_col_index=11,
    results_total_points_col_index=5,
    results_writing_col_index=107
)
