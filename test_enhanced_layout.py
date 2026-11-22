# -*- coding: utf-8 -*-
"""
Test script to generate mid-semester report with increased font size and proper spacing,
and inspect the resulting page layout and pagination.
"""

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from report_helpers import set_cell_margins, set_cell_background, set_table_borders

def create_report():
    doc = Document()

    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.15)
        section.right_margin = Inches(1.0)

        section.different_first_page_header_footer = True
        header = section.header
        p_head = header.paragraphs[0]
        p_head.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_head.paragraph_format.space_after = Pt(4)
        r_head = p_head.add_run("Indian Institute of Technology Patna  |  Mid-Semester Report")
        r_head.font.name = "Times New Roman"
        r_head.font.size = Pt(8.5)
        r_head.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

        footer = section.footer
        p_ft = footer.paragraphs[0]
        p_ft.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_ft.paragraph_format.space_before = Pt(4)
        p_ft.paragraph_format.space_after = Pt(0)
        r_ft = p_ft.add_run("IITP CET AI — Mid-Semester Capstone Report (CSDA Group 2)")
        r_ft.font.name = "Times New Roman"
        r_ft.font.size = Pt(8.5)
        r_ft.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # Enhanced Typography Helpers
    def add_para(text, bold_prefix="", italic=False, space_after=4.5, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.15, font_size=11.5):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if bold_prefix:
            r_bold = p.add_run(bold_prefix)
            r_bold.bold = True
            r_bold.font.name = "Times New Roman"
            r_bold.font.size = Pt(font_size)
            r_bold.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        r_text = p.add_run(text)
        r_text.italic = italic
        r_text.font.name = "Times New Roman"
        r_text.font.size = Pt(font_size)
        r_text.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        return p

    def add_h1(text, space_before=14, space_after=6):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(15)
        run.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        return p

    def add_h2(text, space_before=10, space_after=4):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        return p

    def add_h3(text, space_before=7, space_after=3):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(11.5)
        run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        return p

    def add_bullet(text, bold_prefix="", space_after=2.5, line_spacing=1.15, font_size=11.0):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.bold = True
            r_b.font.name = "Times New Roman"
            r_b.font.size = Pt(font_size)
            r_b.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        r_t = p.add_run(text)
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(font_size)
        r_t.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        return p

    def add_figure_image(img_path, fig_num, caption_text, description_text="", width=Inches(4.4), space_before=4, space_after=2):
        if not os.path.exists(img_path):
            print(f"Warning: Image not found {img_path}")
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(space_before)
        p_img.paragraph_format.space_after = Pt(space_after)
        p_img.paragraph_format.keep_with_next = True
        run = p_img.add_run()
        run.add_picture(img_path, width=width)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(2)
        p_cap.paragraph_format.keep_with_next = True
        r_cap_lbl = p_cap.add_run(f"Figure {fig_num}: ")
        r_cap_lbl.bold = True
        r_cap_lbl.font.name = "Times New Roman"
        r_cap_lbl.font.size = Pt(9.5)
        r_cap_lbl.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        r_cap_txt = p_cap.add_run(caption_text)
        r_cap_txt.font.name = "Times New Roman"
        r_cap_txt.font.size = Pt(9.5)
        r_cap_txt.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

        if description_text:
            p_desc = doc.add_paragraph()
            p_desc.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_desc.paragraph_format.space_before = Pt(1)
            p_desc.paragraph_format.space_after = Pt(4)
            r_desc = p_desc.add_run(description_text)
            r_desc.italic = True
            r_desc.font.name = "Times New Roman"
            r_desc.font.size = Pt(9.0)
            r_desc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    return doc, add_para, add_h1, add_h2, add_h3, add_bullet, add_figure_image

print("Enhanced layout helpers ready.")

