# -*- coding: utf-8 -*-
"""
IITP CET AI - Final Capstone Report Generator Core
Defines document styles, layout, and helper formatting functions.
"""

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from report_helpers import (
    set_cell_margins,
    set_cell_background,
    set_table_borders,
    add_callout_box,
    add_code_block
)

def create_report():
    doc = Document()
    
    # -------------------------------------------------------------
    # Page Setup (A4 with 1.15 in left margin, 1.0 in right/top/bottom)
    # -------------------------------------------------------------
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.15)
        section.right_margin = Inches(1.0)
        
        # Configure footer
        footer = section.footer
        p_ft = footer.paragraphs[0]
        p_ft.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_ft.paragraph_format.space_before = Pt(4)
        p_ft.paragraph_format.space_after = Pt(0)
        r_ft = p_ft.add_run("IIT Patna CET AI - Capstone Project Report (CSDA)")
        r_ft.font.name = "Times New Roman"
        r_ft.font.size = Pt(9)
        r_ft.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # Base styles
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(11.5)
    style_normal.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(4)

    def add_para(text, bold_prefix="", italic=False, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_bold = p.add_run(bold_prefix)
            r_bold.bold = True
            r_bold.font.name = "Times New Roman"
            r_bold.font.size = Pt(11.5)
            r_bold.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        r_text = p.add_run(text)
        r_text.italic = italic
        r_text.font.name = "Times New Roman"
        r_text.font.size = Pt(11.5)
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
        run.font.color.rgb = RGBColor(0x00, 0x21, 0x47) # IIT Patna Navy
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

    def add_bullet(text, bold_prefix="", space_after=2.5):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.bold = True
            r_b.font.name = "Times New Roman"
            r_b.font.size = Pt(11.5)
            r_b.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        r_t = p.add_run(text)
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(11.5)
        r_t.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
        return p

    def add_figure_image(img_path, fig_num, caption_text, description_text="", width=Inches(5.0)):
        if not os.path.exists(img_path):
            print(f"Warning: Image not found {img_path}")
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        run = p_img.add_run()
        run.add_picture(img_path, width=width)
        
        # Caption
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(2)
        p_cap.paragraph_format.keep_with_next = True
        r_cap_lbl = p_cap.add_run(f"Figure {fig_num}: ")
        r_cap_lbl.bold = True
        r_cap_lbl.font.name = "Times New Roman"
        r_cap_lbl.font.size = Pt(10)
        r_cap_lbl.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        r_cap_txt = p_cap.add_run(caption_text)
        r_cap_txt.font.name = "Times New Roman"
        r_cap_txt.font.size = Pt(10)
        r_cap_txt.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

        # Optional Short Explanation below figure
        if description_text:
            p_desc = doc.add_paragraph()
            p_desc.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_desc.paragraph_format.space_before = Pt(1)
            p_desc.paragraph_format.space_after = Pt(5)
            r_desc = p_desc.add_run(description_text)
            r_desc.italic = True
            r_desc.font.name = "Times New Roman"
            r_desc.font.size = Pt(9.5)
            r_desc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    return doc, add_para, add_h1, add_h2, add_h3, add_bullet, add_figure_image
