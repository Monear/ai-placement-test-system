#!/usr/bin/env python3
"""
Convert Markdown Documentation to Word Documents

This script converts all .md files in the placement_test_templates_v2 directory
to .docx Word documents for easy printing and distribution.

Usage:
    python convert_to_word.py

Requirements:
    pip install python-docx markdown
"""

import os
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import markdown
from html.parser import HTMLParser


class MarkdownToWordConverter(HTMLParser):
    """Convert Markdown HTML to Word Document"""

    def __init__(self, doc):
        super().__init__()
        self.doc = doc
        self.current_paragraph = None
        self.current_run = None
        self.in_code_block = False
        self.in_list = False
        self.list_level = 0
        self.bold = False
        self.italic = False
        self.code = False
        self.heading_level = 0

    def handle_starttag(self, tag, attrs):
        if tag.startswith('h') and len(tag) == 2 and tag[1].isdigit():
            self.heading_level = int(tag[1])
            self.current_paragraph = self.doc.add_heading(level=self.heading_level)
            self.current_paragraph.text = ''
        elif tag == 'p':
            self.current_paragraph = self.doc.add_paragraph()
        elif tag == 'strong' or tag == 'b':
            self.bold = True
        elif tag == 'em' or tag == 'i':
            self.italic = True
        elif tag == 'code':
            self.code = True
        elif tag == 'pre':
            self.in_code_block = True
        elif tag == 'ul' or tag == 'ol':
            self.in_list = True
        elif tag == 'li':
            self.current_paragraph = self.doc.add_paragraph(style='List Bullet')
        elif tag == 'table':
            pass  # Tables handled separately
        elif tag == 'hr':
            self.doc.add_paragraph('─' * 80)

    def handle_endtag(self, tag):
        if tag.startswith('h'):
            self.heading_level = 0
            self.current_paragraph = None
        elif tag == 'p':
            self.current_paragraph = None
        elif tag == 'strong' or tag == 'b':
            self.bold = False
        elif tag == 'em' or tag == 'i':
            self.italic = False
        elif tag == 'code':
            self.code = False
        elif tag == 'pre':
            self.in_code_block = False
        elif tag == 'ul' or tag == 'ol':
            self.in_list = False
        elif tag == 'li':
            self.current_paragraph = None

    def handle_data(self, data):
        if self.current_paragraph is None:
            return

        # Clean up whitespace
        data = data.strip()
        if not data:
            return

        # Add run to paragraph
        run = self.current_paragraph.add_run(data)

        # Apply formatting
        if self.bold:
            run.bold = True
        if self.italic:
            run.italic = True
        if self.code or self.in_code_block:
            run.font.name = 'Courier New'
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0, 0, 0)


def convert_markdown_to_word(md_file, output_dir):
    """
    Convert a single markdown file to Word document

    Args:
        md_file: Path to markdown file
        output_dir: Directory to save .docx file
    """
    print(f"Converting {md_file.name}...")

    # Read markdown content
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Create Word document
    doc = Document()

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Process markdown line by line for better control
    lines = md_content.split('\n')
    i = 0
    in_code_block = False
    in_table = False
    table_rows = []

    while i < len(lines):
        line = lines[i]

        # Handle code blocks
        if line.startswith('```'):
            if not in_code_block:
                in_code_block = True
                i += 1
                continue
            else:
                in_code_block = False
                i += 1
                continue

        if in_code_block:
            p = doc.add_paragraph(line)
            # Don't use 'Code' style, just format manually
            for run in p.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(50, 50, 50)
            p.paragraph_format.left_indent = Inches(0.3)
            i += 1
            continue

        # Handle headings
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            text = line.lstrip('#').strip()
            heading = doc.add_heading(text, level=min(level, 9))
            i += 1
            continue

        # Handle horizontal rules
        if line.strip() in ['---', '***', '___']:
            doc.add_paragraph('─' * 80)
            i += 1
            continue

        # Handle tables
        if '|' in line and line.strip().startswith('|'):
            if not in_table:
                in_table = True
                table_rows = []
            table_rows.append(line)
            i += 1
            # Check if next line is still part of table
            if i < len(lines) and '|' in lines[i]:
                continue
            else:
                # Process table
                process_table(doc, table_rows)
                in_table = False
                table_rows = []
                continue

        # Handle lists
        if re.match(r'^[\s]*[-*+]\s', line):
            text = re.sub(r'^[\s]*[-*+]\s', '', line)
            text = remove_markdown_formatting(text)
            doc.add_paragraph(text, style='List Bullet')
            i += 1
            continue

        if re.match(r'^[\s]*\d+\.\s', line):
            text = re.sub(r'^[\s]*\d+\.\s', '', line)
            text = remove_markdown_formatting(text)
            doc.add_paragraph(text, style='List Number')
            i += 1
            continue

        # Handle blockquotes
        if line.startswith('>'):
            text = line.lstrip('>').strip()
            text = remove_markdown_formatting(text)
            p = doc.add_paragraph(text)
            p.paragraph_format.left_indent = Inches(0.5)
            for run in p.runs:
                run.italic = True
                run.font.color.rgb = RGBColor(100, 100, 100)
            i += 1
            continue

        # Handle regular paragraphs
        if line.strip():
            text = remove_markdown_formatting(line)
            p = doc.add_paragraph(text)
            apply_inline_formatting(p)
        else:
            # Empty line
            doc.add_paragraph()

        i += 1

    # Save document
    output_file = output_dir / f"{md_file.stem}.docx"
    doc.save(output_file)
    print(f"  ✓ Saved to {output_file.name}")


def process_table(doc, table_rows):
    """Process table rows and add to document"""
    if len(table_rows) < 2:
        return

    # Parse table
    rows = []
    for row in table_rows:
        cells = [cell.strip() for cell in row.split('|')[1:-1]]
        # Skip separator rows
        if all(re.match(r'^[-:\s]+$', cell) for cell in cells):
            continue
        rows.append(cells)

    if not rows:
        return

    # Create table
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = 'Light Grid Accent 1'

    # Populate table
    for i, row_data in enumerate(rows):
        for j, cell_data in enumerate(row_data):
            cell = table.rows[i].cells[j]
            cell.text = remove_markdown_formatting(cell_data)
            # Bold header row
            if i == 0:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True


def remove_markdown_formatting(text):
    """Remove markdown formatting characters"""
    # Remove bold/italic
    text = re.sub(r'\*\*([^\*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^\*]+)\*', r'\1', text)
    text = re.sub(r'__([^_]+)__', r'\1', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    # Remove code
    text = re.sub(r'`([^`]+)`', r'\1', text)
    # Remove links
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    return text


def apply_inline_formatting(paragraph):
    """Apply bold/italic formatting to paragraph text"""
    text = paragraph.text
    paragraph.clear()

    # Pattern for bold, italic, code
    pattern = r'(\*\*[^\*]+\*\*|\*[^\*]+\*|`[^`]+`)'
    parts = re.split(pattern, text)

    for part in parts:
        if not part:
            continue

        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('*') and part.endswith('*'):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        elif part.startswith('`') and part.endswith('`'):
            run = paragraph.add_run(part[1:-1])
            run.font.name = 'Courier New'
            run.font.size = Pt(10)
        else:
            paragraph.add_run(part)


def main():
    """Convert all markdown files in templates directory to Word documents"""

    # Get script directory
    script_dir = Path(__file__).parent

    # Find all markdown files
    md_files = sorted(script_dir.glob('*.md'))

    if not md_files:
        print("No markdown files found in directory")
        return

    print(f"Found {len(md_files)} markdown files to convert\n")

    # Create output directory for Word documents
    output_dir = script_dir / 'word_documents'
    output_dir.mkdir(exist_ok=True)

    # Convert each file
    for md_file in md_files:
        try:
            convert_markdown_to_word(md_file, output_dir)
        except Exception as e:
            print(f"  ✗ Error converting {md_file.name}: {e}")

    print(f"\n✓ Conversion complete! Word documents saved to: {output_dir}")
    print(f"\nYou can now:")
    print(f"  1. Open the Word documents to review")
    print(f"  2. Print them for staff distribution")
    print(f"  3. Edit them as needed (markdown files remain the source)")


if __name__ == '__main__':
    main()
