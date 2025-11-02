#!/usr/bin/env python3
"""
Pre-Test Setup Script

Streamlined workflow to set up a new placement test:
1. Creates master grading sheet from student roster
2. Generates personalized Microsoft Forms links with student info
3. Creates PDF test papers with QR codes
4. Outputs setup checklist

IMPORTANT: Get Pre-Fill URL from Microsoft Forms
================================================
1. Open your Microsoft Form
2. Fill in the Name and Student Number fields with sample data (e.g., "Test Name", "S001")
3. Click "..." menu → "Get pre-filled URL"
4. Copy the ENTIRE URL (it will have &r...= parameters)
5. Use that URL with this script

Usage:
    python setup_test.py <test_directory> <prefill_url> [--student-list <path>]

Examples:
    python setup_test.py AF_Sem2_2025 "https://forms.office.com/Pages/ResponsePage.aspx?id=ABC&r8c3a...=Test%20Name&r0b4d...=S001"
    python setup_test.py AF_Sem2_2025 "https://forms.office.com/..." --student-list students.xlsx
"""

import sys
import os
from pathlib import Path
import pandas as pd
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
from urllib.parse import quote

# Add src_v2 directory to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from utils.data_processor import load_excel_or_csv


def extract_form_id(url):
    """
    Extract the form ID from a Microsoft Forms URL

    Args:
        url: Full Microsoft Forms URL

    Returns:
        Form ID string
    """
    if 'id=' in url:
        id_part = url.split('id=')[1]
        form_id = id_part.split('&')[0]
        return form_id
    else:
        raise ValueError("Could not find 'id=' parameter in URL")


def extract_field_ids_from_prefill_url(prefill_url):
    """
    Extract field IDs from a Microsoft Forms pre-fill URL

    Args:
        prefill_url: Full pre-fill URL from Microsoft Forms (get this by clicking "Get pre-filled URL")

    Returns:
        Dict with field_ids: {'name_field': 'r...', 'number_field': 'r...', 'tracking_field': 'r...'}
    """
    from urllib.parse import urlparse, parse_qs

    # Parse URL parameters
    parsed = urlparse(prefill_url)
    params = parse_qs(parsed.query)

    # Find all 'r...' parameters (field IDs start with 'r')
    field_ids = {}
    for key in params.keys():
        if key.startswith('r') and len(key) > 10:  # Microsoft Forms field IDs are long
            field_ids[key] = params[key][0] if params[key] else ''

    return field_ids


def generate_form_link(base_url, name, student_number, field_ids):
    """
    Generate a personalized form link with pre-filled student information

    Args:
        base_url: Base Microsoft Forms URL with form ID
        name: Student name
        student_number: Student number
        field_ids: Dict of field IDs extracted from pre-fill URL

    Returns:
        Complete form URL with pre-filled parameters
    """
    # URL encode the parameters
    name_encoded = quote(str(name))
    number_encoded = quote(str(student_number))

    # Build URL with extracted field IDs
    url = base_url

    # Add each field ID with appropriate value
    for field_id, sample_value in field_ids.items():
        # Determine which value to use based on sample content
        sample_lower = str(sample_value).lower()

        if any(word in sample_lower for word in ['test', 'name', 'nguyen', 'tên']):
            # This is likely the name field
            url += f"&{field_id}={name_encoded}"
        elif any(word in sample_lower for word in ['s0', 'student', 'number', 'mã']):
            # This is likely the student number field
            url += f"&{field_id}={number_encoded}"
        else:
            # Unknown field - use student number as fallback (for tracking)
            url += f"&{field_id}={number_encoded}"

    return url


def create_qr_code(url):
    """Generate QR code from URL and return as PIL Image"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color="black", back_color="white")
    return qr_img


def draw_student_section(c, student_name, student_number, qr_img, y_position, font_name=None):
    """Draw one student section on the PDF with styling"""
    page_width = letter[0]
    section_height = 240
    margin = 40
    content_width = page_width - (2 * margin)

    # Convert QR code to ImageReader
    qr_buffer = BytesIO()
    qr_img.save(qr_buffer, format='PNG')
    qr_buffer.seek(0)
    qr_image_reader = ImageReader(qr_buffer)

    # Draw section border/background
    c.setStrokeColorRGB(0.8, 0.8, 0.8)
    c.setFillColorRGB(0.98, 0.98, 0.98)
    c.roundRect(margin, y_position - section_height + 10, content_width, section_height - 20, 5, fill=1, stroke=1)

    # Reset colors for text
    c.setFillColorRGB(0, 0, 0)

    # Student name - centered and larger
    if font_name:
        c.setFont(f"{font_name}-Bold", 18)
    else:
        c.setFont("Helvetica-Bold", 18)

    name_text = f"{student_name}"
    name_width = c.stringWidth(name_text)
    name_x = (page_width - name_width) / 2
    c.drawString(name_x, y_position - 35, name_text)

    # Student number - centered below name
    if font_name:
        c.setFont(font_name, 12)
    else:
        c.setFont("Helvetica", 12)

    number_text = f"{student_number}"
    number_width = c.stringWidth(number_text)
    number_x = (page_width - number_width) / 2
    c.drawString(number_x, y_position - 55, number_text)

    # Instructions
    instructions = """Instructions:
1. Scan the QR code below to access your placement test
2. Do not refresh the browser or you will lose your work.
3. Keep this paper with you.

Hướng dẫn:
1. Quét mã QR bên dưới để truy cập bài kiểm tra xếp lớp của bạn
2. Không làm mới trình duyệt, nếu không bạn sẽ mất bài làm.
3. Giữ tờ giấy này bên mình."""

    if font_name:
        c.setFont(font_name, 11)
    else:
        c.setFont("Helvetica", 11)

    instruction_lines = instructions.split('\n')
    instructions_start_y = y_position - 80

    # Calculate QR code position (right side)
    qr_size = 1.6 * inch
    qr_x = page_width - margin - qr_size - 10
    qr_y = y_position - qr_size - 50

    # Draw instructions on the left
    instructions_width = qr_x - margin - 20

    for i, line in enumerate(instruction_lines):
        if line.strip():
            line_y = instructions_start_y - (i * 14)
            if line.strip().startswith(('1.', '2.', '3.')):
                c.drawString(margin + 20, line_y, line.strip())
            else:
                line_width = c.stringWidth(line.strip())
                if line_width < instructions_width:
                    line_x = margin + (instructions_width - line_width) / 2
                else:
                    line_x = margin + 20
                c.drawString(line_x, line_y, line.strip())

    # QR Code with border
    c.setStrokeColorRGB(0.6, 0.6, 0.6)
    c.setFillColorRGB(1, 1, 1)
    qr_border_size = qr_size + 10
    c.roundRect(qr_x - 5, qr_y - 5, qr_border_size, qr_border_size, 3, fill=1, stroke=1)

    c.drawImage(qr_image_reader, qr_x, qr_y, qr_size, qr_size)

    # QR Code label
    c.setFont("Helvetica", 9)
    qr_label = "Scan to start test"
    qr_label_width = c.stringWidth(qr_label)
    qr_label_x = qr_x + (qr_size - qr_label_width) / 2
    c.drawString(qr_label_x, qr_y - 18, qr_label)


def generate_test_papers_pdf(master_df, output_path):
    """
    Generate PDF with test papers for all students

    Args:
        master_df: DataFrame with student info and form links
        output_path: Path to output PDF file

    Returns:
        Number of pages generated
    """
    # Try to register fonts for Vietnamese support
    font_registered = False
    font_paths = [
        ('/Library/Fonts/Arial Unicode.ttf', 'Arial-Unicode'),
        ('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 'Arial-Unicode'),
        ('/System/Library/Fonts/Arial Unicode.ttf', 'Arial-Unicode'),
    ]

    for font_path, font_name in font_paths:
        try:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont(font_name, font_path))
                # Use same font for bold (Arial Unicode doesn't have separate bold)
                pdfmetrics.registerFont(TTFont(f'{font_name}-Bold', font_path))
                font_registered = font_name
                print(f"   ✅ Using font: {font_name} from {font_path}")
                break
        except Exception as e:
            print(f"   ⚠️  Failed to load {font_path}: {e}")
            continue

    if not font_registered:
        print("   ⚠️  No Vietnamese font found, using default Helvetica (may not display Vietnamese correctly)")

    # Create PDF
    c = canvas.Canvas(str(output_path), pagesize=letter)
    page_width, page_height = letter

    students_per_page = 3
    current_page_count = 0

    for index, row in master_df.iterrows():
        student_name = row['Name']
        student_number = row['Student Number']
        form_link = row['Form Link']

        # Create QR code
        qr_img = create_qr_code(form_link)

        # Determine position on page
        position_on_page = current_page_count % students_per_page
        if position_on_page == 0:
            y_position = page_height - 30
        elif position_on_page == 1:
            y_position = page_height - 280
        else:
            y_position = page_height - 530

        # Draw student section
        draw_student_section(c, student_name, student_number, qr_img, y_position, font_registered)

        current_page_count += 1

        # Start new page after every 3 students
        if current_page_count % students_per_page == 0:
            c.showPage()

    # Save the PDF
    c.save()

    total_pages = (len(master_df) + students_per_page - 1) // students_per_page
    return total_pages


def setup_test(test_directory, forms_url, student_list_path=None):
    """
    Main setup workflow

    Args:
        test_directory: Path to test directory (will be created if doesn't exist)
        forms_url: Microsoft Forms URL
        student_list_path: Optional path to student list (defaults to test_dir/student_list.xlsx)
    """
    print("\n" + "="*80)
    print("PLACEMENT TEST SETUP")
    print("="*80)

    # Create test directory if it doesn't exist
    test_dir = Path(test_directory)
    test_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nTest Directory: {test_dir}")
    print(f"Microsoft Forms URL: {forms_url[:60]}...")

    # Step 1: Load student list
    print(f"\n{'='*80}")
    print("STEP 1: Loading Student List")
    print(f"{'='*80}")

    if student_list_path is None:
        student_list_path = test_dir / 'student_list.xlsx'

    if not Path(student_list_path).exists():
        print(f"\n❌ Error: Student list not found: {student_list_path}")
        print(f"\nPlease create a student list file with columns:")
        print(f"  - Name")
        print(f"  - Student Number")
        return

    try:
        students_df = load_excel_or_csv(str(student_list_path))
        # Remove empty rows
        students_df = students_df.dropna(subset=['Name'])
        print(f"✅ Loaded {len(students_df)} students")
    except Exception as e:
        print(f"❌ Error loading student list: {e}")
        return

    # Step 2: Generate form links
    print(f"\n{'='*80}")
    print("STEP 2: Generating Personalized Form Links")
    print(f"{'='*80}")

    try:
        # Extract form ID and field IDs from the pre-fill URL
        form_id = extract_form_id(forms_url)
        base_url = f"https://forms.office.com/Pages/ResponsePage.aspx?id={form_id}"
        print(f"✅ Form ID extracted: {form_id}")

        # Extract field IDs from pre-fill URL
        field_ids = extract_field_ids_from_prefill_url(forms_url)
        if field_ids:
            print(f"✅ Extracted {len(field_ids)} form field IDs")
            print(f"   Field mapping preview:")
            for field_id, sample_value in list(field_ids.items())[:3]:
                print(f"     {field_id[:20]}... = '{sample_value}'")
        else:
            print(f"⚠️  Warning: No pre-fill fields found in URL")
            print(f"   The URL should be a 'Get pre-filled URL' from Microsoft Forms")
            print(f"   Links will be generated without pre-filled fields")

        # Generate links for each student
        form_links = []
        for idx, row in students_df.iterrows():
            link = generate_form_link(base_url, row['Name'], row['Student Number'], field_ids)
            form_links.append(link)

        students_df['Form Link'] = form_links
        print(f"✅ Generated {len(form_links)} personalized form links")

        # Show first example
        print(f"\n   Example link:")
        print(f"   Student: {students_df.iloc[0]['Name']} ({students_df.iloc[0]['Student Number']})")
        print(f"   URL: {form_links[0][:100]}...")

    except Exception as e:
        print(f"❌ Error generating form links: {e}")
        return

    # Step 3: Create master grading sheet
    print(f"\n{'='*80}")
    print("STEP 3: Creating Master Grading Sheet")
    print(f"{'='*80}")

    try:
        # Create master sheet with all required columns
        master_df = pd.DataFrame()
        master_df['Name'] = students_df['Name']
        master_df['Student Number'] = students_df['Student Number']
        master_df['Form Link'] = students_df['Form Link']
        master_df['Grammar Score'] = ''
        master_df['Writing Score'] = ''
        master_df['Speaking Score'] = ''

        # Save master sheet
        master_path = test_dir / 'master_grading_sheet.xlsx'
        master_df.to_excel(master_path, index=False)

        print(f"✅ Master grading sheet created:")
        print(f"   {master_path}")

    except Exception as e:
        print(f"❌ Error creating master sheet: {e}")
        return

    # Step 4: Generate PDF test papers
    print(f"\n{'='*80}")
    print("STEP 4: Generating Test Papers (PDF)")
    print(f"{'='*80}")

    try:
        pdf_path = test_dir / 'placement_test_papers.pdf'
        total_pages = generate_test_papers_pdf(master_df, pdf_path)

        print(f"✅ Test papers generated:")
        print(f"   {pdf_path}")
        print(f"   Total pages: {total_pages}")
        print(f"   Students per page: 3")

    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        return

    # Summary and next steps
    print(f"\n{'='*80}")
    print("✅ TEST SETUP COMPLETE!")
    print(f"{'='*80}")

    print(f"\nGenerated files:")
    print(f"  📄 {master_path.name}")
    print(f"  📋 {pdf_path.name}")

    print(f"\nNext steps:")
    print(f"  1. ✅ Print the PDF test papers: {pdf_path.name}")
    print(f"  2. ✅ Set up test rooms with welcome posters")
    print(f"  3. ✅ Brief teachers on speaking interview procedures")
    print(f"  4. 🎯 On test day: Students scan QR codes to access their test")
    print(f"  5. 📊 After test: Export results from Microsoft Forms → results.xlsx")
    print(f"  6. 🤖 Run grading: python src_v2/run_grading.py {test_directory}")

    print(f"\n{'='*80}\n")


def main():
    """Main entry point"""
    if len(sys.argv) < 3:
        print("\n❌ Error: Please provide test directory and Microsoft Forms URL")
        print("\nUsage:")
        print("  python setup_test.py <test_directory> <forms_url> [--student-list <path>]")
        print("\nExamples:")
        print('  python setup_test.py AF_Sem2_2025 "https://forms.office.com/Pages/..."')
        print('  python setup_test.py AF_Sem2_2025 "https://forms.office.com/..." --student-list students.xlsx')
        print()
        sys.exit(1)

    test_directory = sys.argv[1]
    forms_url = sys.argv[2]

    # Parse optional student list path
    student_list_path = None
    if '--student-list' in sys.argv:
        idx = sys.argv.index('--student-list')
        if idx + 1 < len(sys.argv):
            student_list_path = sys.argv[idx + 1]

    try:
        setup_test(test_directory, forms_url, student_list_path)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
