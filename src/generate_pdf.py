#!/usr/bin/env python3
"""
Placement Test Paper Generator
Creates PDF with student information and QR codes for placement tests.
"""

import pandas as pd
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.colors import black
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
import os


def create_qr_code(url):
    """Generate QR code from URL and return as PIL Image."""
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


def load_student_data(csv_file):
    """Load student data from CSV file."""
    df = pd.read_csv(csv_file, encoding='utf-8')
    # Filter out empty rows
    df = df.dropna(subset=['Name'])
    return df


def draw_student_section(c, student_name, student_number, qr_img, y_position, instructions, font_name=None):
    """Draw one student section on the PDF with improved styling."""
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
    c.setStrokeColorRGB(0.8, 0.8, 0.8)  # Light gray border
    c.setFillColorRGB(0.98, 0.98, 0.98)  # Very light gray background
    c.roundRect(margin, y_position - section_height + 10, content_width, section_height - 20, 5, fill=1, stroke=1)
    
    # Reset colors for text
    c.setFillColorRGB(0, 0, 0)  # Black text
    
    # Student name - centered and larger
    if font_name:
        c.setFont(f"{font_name}-Bold", 18)
    else:
        c.setFont("Helvetica-Bold", 18)
    
    name_text = f"{student_name}"
    name_width = c.stringWidth(name_text)
    name_x = (page_width - name_width) / 2  # Center horizontally
    c.drawString(name_x, y_position - 35, name_text)
    
    # Student number - centered below name
    if font_name:
        c.setFont(font_name, 12)
    else:
        c.setFont("Helvetica", 12)
    
    number_text = f"{student_number}"
    number_width = c.stringWidth(number_text)
    number_x = (page_width - number_width) / 2  # Center horizontally
    c.drawString(number_x, y_position - 55, number_text)
    
    # Instructions - better formatting and centering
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
    
    # Draw instructions on the left, leaving space for QR code
    instructions_width = qr_x - margin - 20  # Leave margin for QR code
    
    for i, line in enumerate(instruction_lines):
        if line.strip():  # Only draw non-empty lines
            line_y = instructions_start_y - (i * 14)
            # Center each instruction line in the available space
            if line.strip().startswith(('1.', '2.', '3.', '4.', '5.')):
                # For numbered items, add slight indent
                c.drawString(margin + 20, line_y, line.strip())
            else:
                # For headers, center them
                line_width = c.stringWidth(line.strip())
                if line_width < instructions_width:
                    line_x = margin + (instructions_width - line_width) / 2
                else:
                    line_x = margin + 20
                c.drawString(line_x, line_y, line.strip())
    
    # QR Code - positioned on the right with a border
    c.setStrokeColorRGB(0.6, 0.6, 0.6)  # Medium gray border for QR
    c.setFillColorRGB(1, 1, 1)  # White background for QR
    qr_border_size = qr_size + 10
    c.roundRect(qr_x - 5, qr_y - 5, qr_border_size, qr_border_size, 3, fill=1, stroke=1)
    
    c.drawImage(qr_image_reader, qr_x, qr_y, qr_size, qr_size)
    
    # QR Code label - centered under QR code
    c.setFont("Helvetica", 9)
    qr_label = "Scan to start test"
    qr_label_width = c.stringWidth(qr_label)
    qr_label_x = qr_x + (qr_size - qr_label_width) / 2
    c.drawString(qr_label_x, qr_y - 18, qr_label)


def generate_pdf(csv_file, output_file="placement_test_papers.pdf"):
    """Generate PDF with student information and QR codes."""
    # Load student data
    students_df = load_student_data(csv_file)
    
    # Try to register fonts that support Vietnamese characters
    font_registered = False
    font_paths = [
        # macOS system fonts that support Vietnamese
        ('/System/Library/Fonts/Arial Unicode MS.ttf', 'Arial-Unicode'),
        ('/System/Library/Fonts/Helvetica.ttc', 'Helvetica-Unicode'),
        ('/Library/Fonts/Arial Unicode MS.ttf', 'Arial-Unicode'),
        # Common font locations
        ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'DejaVu'),
    ]
    
    for font_path, font_name in font_paths:
        try:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont(font_name, font_path))
                pdfmetrics.registerFont(TTFont(f'{font_name}-Bold', font_path))  # Use same font for bold
                font_registered = font_name
                print(f"Using font: {font_name} from {font_path}")
                break
        except Exception as e:
            continue
    
    if not font_registered:
        print("No suitable Vietnamese font found, using default Helvetica")
    
    # Create PDF
    c = canvas.Canvas(output_file, pagesize=letter)
    page_width, page_height = letter
    
    # Instructions text (can be customized later)
    instructions = """Instructions:
1. Scan the QR code below to access your placement test
2. Do not refresh the browser or you will loose your work. 
3. Keep this paper with you.

Hướng dẫn:
1. Quét mã QR bên dưới để truy cập bài kiểm tra xếp lớp của bạn
2. Không làm mới trình duyệt, nếu không bạn sẽ mất bài làm.
3. Giữ tờ giấy này bên mình."""
    students_per_page = 3
    current_page_count = 0
    
    for index, row in students_df.iterrows():
        student_name = row['Name']
        student_number = row['Student Number']
        form_link = row['Form Link']
        
        # Create QR code for this student
        qr_img = create_qr_code(form_link)
        
        # Determine position on page (top, middle, or bottom third)
        position_on_page = current_page_count % students_per_page
        if position_on_page == 0:
            # Top third of page
            y_position = page_height - 30
        elif position_on_page == 1:
            # Middle third of page
            y_position = page_height - 280
        else:
            # Bottom third of page
            y_position = page_height - 530
        
        # Draw student section
        draw_student_section(c, student_name, student_number, qr_img, y_position, instructions, font_registered)
        
        current_page_count += 1
        
        # Start new page after every 3 students
        if current_page_count % students_per_page == 0:
            c.showPage()
    
    # Save the PDF
    c.save()
    print(f"PDF generated successfully: {output_file}")
    print(f"Total students processed: {len(students_df)}")
    print(f"Total pages generated: {(len(students_df) + students_per_page - 1) // students_per_page}")


if __name__ == "__main__":
    # Generate PDF using the student template
    generate_pdf("student_template.csv")