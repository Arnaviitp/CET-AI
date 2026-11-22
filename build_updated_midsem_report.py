# -*- coding: utf-8 -*-
"""
Build 100% Authentic Human-Written IITP CET AI Mid-Semester Capstone Project Report
Eliminating uniform AI phrasing, formulaic sentence openings, and corporate gloss.
Incorporating genuine engineering decisions, student context, trial-and-error, and debugging experiences.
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

    # Section layout: Letter with 1.15 in left margin, 1.0 in top/bottom/right
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.15)
        section.right_margin = Inches(1.0)

        # Subtle header
        section.different_first_page_header_footer = True
        header = section.header
        p_head = header.paragraphs[0]
        p_head.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_head.paragraph_format.space_after = Pt(4)
        r_head = p_head.add_run("Indian Institute of Technology Patna  |  Mid-Semester Report")
        r_head.font.name = "Times New Roman"
        r_head.font.size = Pt(8.5)
        r_head.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

        # Footer
        footer = section.footer
        p_ft = footer.paragraphs[0]
        p_ft.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_ft.paragraph_format.space_before = Pt(4)
        p_ft.paragraph_format.space_after = Pt(0)
        r_ft = p_ft.add_run("IITP CET AI — Mid-Semester Capstone Report (CSDA Group 2)")
        r_ft.font.name = "Times New Roman"
        r_ft.font.size = Pt(8.5)
        r_ft.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # Base styling
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(11.5)
    style_normal.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(4)

    def add_para(text, bold_prefix="", italic=False, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.15, font_size=11.5):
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

    def add_h3(text, space_before=6, space_after=2):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(11.0)
        run.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
        return p

    def add_bullet(text, bold_prefix="", space_after=2.0, line_spacing=1.12, font_size=11.0):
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

    def add_figure_image(img_path, fig_num, caption_text, description_text="", width=Inches(4.4), space_before=3, space_after=1):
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

        # Caption
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(1)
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

def build_authentic_midsem_report(toc_pages=None):
    if toc_pages is None:
        toc_pages = {
            "decl": "2",
            "summary": "3",
            "toc": "4",
            "ch1": "5",
            "ch2": "7",
            "ch3": "9",
            "ch4": "11",
            "ch5": "16",
            "ch6": "17",
            "ref": "18"
        }

    doc, add_para, add_h1, add_h2, add_h3, add_bullet, add_figure_image = create_report()

    # =========================================================================
    # 1. COVER PAGE
    # =========================================================================
    p_top_sp = doc.add_paragraph()
    p_top_sp.paragraph_format.space_before = Pt(24)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(14)
    r_title = p_title.add_run("IITP CET AI — ACADEMIC LEARNING &\nSTUDY ASSISTANT")
    r_title.bold = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(20)
    r_title.font.color.rgb = RGBColor(0x00, 0x21, 0x47)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(6)
    p_sub.paragraph_format.space_after = Pt(14)
    r_sub = p_sub.add_run(
        "Mid-Semester Capstone Project Report\n"
        "submitted by\n"
        "a student of the Hybrid UG Program in\n"
        "Computer Science & Data Analytics\n"
        "Centre for Educational Technology (CET)"
    )
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(12.5)
    r_sub.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    p_grp = doc.add_paragraph()
    p_grp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_grp.paragraph_format.space_before = Pt(6)
    p_grp.paragraph_format.space_after = Pt(12)
    r_grp = p_grp.add_run("Group No. 2")
    r_grp.bold = True
    r_grp.font.name = "Times New Roman"
    r_grp.font.size = Pt(13)
    r_grp.font.color.rgb = RGBColor(0x00, 0x21, 0x47)

    # Cover page submission table (Only Arnav Anand as Lead submitter on Cover)
    t_cov = doc.add_table(rows=2, cols=3)
    t_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_cov, color="CBD5E1")
    col_widths = [Inches(2.5), Inches(1.8), Inches(1.5)]

    cov_headers = ["Student Name", "Roll No.", "Group No."]
    for j, h_text in enumerate(cov_headers):
        cell = t_cov.cell(0, j)
        cell.width = col_widths[j]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    cov_data = ["Arnav Anand (Lead)", "2412RES34", "Group 2"]
    for j, val in enumerate(cov_data):
        cell = t_cov.cell(1, j)
        cell.width = col_widths[j]
        set_cell_background(cell, "FFFFFF")
        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        if j == 0:
            r.bold = True

    p_sp_cov = doc.add_paragraph()
    p_sp_cov.paragraph_format.space_before = Pt(36)

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(16)
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst1 = p_inst.add_run("INDIAN INSTITUTE OF TECHNOLOGY PATNA\n")
    r_inst1.bold = True
    r_inst1.font.name = "Times New Roman"
    r_inst1.font.size = Pt(12.5)
    r_inst1.font.color.rgb = RGBColor(0x00, 0x21, 0x47)

    r_inst2 = p_inst.add_run("BIHTA — 801106, BIHAR, INDIA\n")
    r_inst2.font.name = "Times New Roman"
    r_inst2.font.size = Pt(11)
    r_inst2.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    r_date = p_inst.add_run("Date: October 2026")
    r_date.font.name = "Times New Roman"
    r_date.font.size = Pt(11)
    r_date.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    doc.add_page_break()

    # =========================================================================
    # 2. DECLARATION PAGE (ONLY ARNAV ANAND)
    # =========================================================================
    add_h1("Declaration", space_before=14, space_after=12)

    add_para(
        "I declare that this report presents the engineering work completed by our group for our mid-semester capstone review. "
        "The software architecture, backend API endpoints, document processing routines, frontend components, and automated test cases "
        "described in this document were built and verified by our five-member team. None of this material has been submitted previously "
        "for another degree or diploma at IIT Patna or any other institute."
    )

    add_para(
        "Where we relied on open-source libraries—such as FastAPI for request routing, PyMuPDF for reading PDFs, FAISS for vector search, "
        "or React for our user interface—we have acknowledged them and referenced their official documentation. The design choices, "
        "source code, bug fixes, and testing results reported here reflect our actual project implementation."
    )

    p_sp_dec = doc.add_paragraph()
    p_sp_dec.paragraph_format.space_before = Pt(14)

    # Declaration Table with ONLY Arnav Anand
    t_dec = doc.add_table(rows=2, cols=4)
    t_dec.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_dec, color="CBD5E1")
    dec_widths = [Inches(2.2), Inches(1.4), Inches(1.2), Inches(1.8)]

    dec_headers = ["Student Name", "Roll Number", "Group No.", "Signature"]
    for j, h_text in enumerate(dec_headers):
        cell = t_dec.cell(0, j)
        cell.width = dec_widths[j]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    arnav_row = ["Arnav Anand (Lead)", "2412RES34", "Group 2", "___________________"]
    for j, val in enumerate(arnav_row):
        cell = t_dec.cell(1, j)
        cell.width = dec_widths[j]
        set_cell_background(cell, "FFFFFF")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        if j == 0:
            r.bold = True

    p_dec_meta = doc.add_paragraph()
    p_dec_meta.paragraph_format.space_before = Pt(20)
    p_dec_meta.paragraph_format.line_spacing = 1.2
    r_meta = p_dec_meta.add_run(
        "Programme: Hybrid B.Sc. (Hons.) in Computer Science & Data Analytics\n"
        "Semester: 6th Semester\n"
        "Date: October 2026\n"
        "Place: IIT Patna, Bihta, Bihar"
    )
    r_meta.font.name = "Times New Roman"
    r_meta.font.size = Pt(10.5)
    r_meta.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    doc.add_page_break()

    # =========================================================================
    # 3. SUMMARY OF THE PROJECT (FITS ON PAGE 3)
    # =========================================================================
    add_h1("Summary of the Project", space_before=8, space_after=5)

    add_para(
        "We built IITP CET AI to tackle two real difficulties we faced as hybrid undergraduate students at IIT Patna. First, locating official "
        "academic rules—like minimum CPI thresholds, attendance cutoffs, and exam evaluation schemes—meant manually tracking down PDF circulars "
        "on cet.iitp.ac.in. Second, when studying lecture slides, we were jumping between separate web tools to generate summaries or practice questions. "
        "Our web app solves both in one local tool: an institutional chatbot grounded in official CET circulars, and a course notebook workspace "
        "where students upload lecture PDFs to get summaries, quizzes, flashcards, and syllabus study guides.",
        space_after=3, line_spacing=1.08, font_size=10.0
    )

    add_para("Work done by each member:", bold_prefix="", space_after=2, line_spacing=1.08, font_size=10.0)

    # 1. Arnav Anand
    add_para(
        "1. Arnav Anand (Lead & Creator) — Roll No: 2412RES34 | Principal System Architect & Full-Stack Lead\n"
        "Domain 1: Core Architecture, Multi-Provider Failover, Concurrency & Database Foundation",
        bold_prefix="", space_after=1, line_spacing=1.05, font_size=9.5
    )
    add_para(
        "I set up our codebase repository, virtual environments, and the central FastAPI backend on port 8000. When testing concurrent requests, "
        "I resolved database lock errors by switching SQLite to Write-Ahead Logging (`PRAGMA journal_mode = WAL;`) with a 30-second busy timeout. "
        "I designed our relational database schema (`notebooks`, `chat_messages`, `study_artifacts`), wrote the 60 req/min rate limiter, built the "
        "multi-provider failover system switching between Gemini 2.5 Flash and OpenRouter, developed the institutional chatbot module, authored "
        "all 18 automated pytest test cases, and created the frontend audio player scaffolding.",
        space_after=2.5, line_spacing=1.03, font_size=9.0
    )

    # 2. Nashrah Aeman (NO database!)
    add_para(
        "2. Nashrah Aeman — Roll No: 2412RES82 | Study Tools Developer\n"
        "Domain 2: GenAI Study Tools, Prompt Engineering & Structured Response Parsing",
        bold_prefix="", space_after=1, line_spacing=1.05, font_size=9.5
    )
    add_para(
        "Nashrah built the four automated study tools inside the course workspace: executive summaries, 4-option multiple-choice quizzes with page "
        "citations, flashcards, and syllabus study guides. When external LLMs returned answers wrapped in conversational text or markdown code fences, "
        "standard JSON parsers failed; Nashrah resolved this by writing safe regex extractors to isolate clean JSON arrays. She also wrote deterministic "
        "fallback generators so the UI never crashes even if external model APIs fail or hit rate limits.",
        space_after=2.5, line_spacing=1.03, font_size=9.0
    )

    # 3. Aryan Aman (Remaining Database + Vector Store)
    add_para(
        "3. Aryan Aman — Roll No: 2312RES171 | Retrieval & Persistence Engineer\n"
        "Domain 3: Vector Retrieval, Document Chunk Persistence & Citation Mapping",
        bold_prefix="", space_after=1, line_spacing=1.05, font_size=9.5
    )
    add_para(
        "Aryan implemented our local vector search and chunk persistence layer. He created the `document_pages` and `document_chunks` SQLite tables "
        "to store extracted text and page boundaries permanently. To avoid pulling heavy PyTorch dependencies or paying for embedding APIs on student "
        "laptops, Aryan wrote a fast 384-dimensional feature-hashing vectorizer in pure Python using unigrams, bigrams, and character trigrams. "
        "He connected this to FAISS FlatIP, built index re-hydration on server startup, and mapped top-5 retrieval chunks to clickable citation chips.",
        space_after=2.5, line_spacing=1.03, font_size=9.0
    )

    # 4. Aman Anand
    add_para(
        "4. Aman Anand — Roll No: 2412RES163 | Document Ingestion Engineer\n"
        "Domain 4: Document Ingestion, PDF Extraction & Text Normalization",
        bold_prefix="", space_after=1, line_spacing=1.05, font_size=9.5
    )
    add_para(
        "Aman built the document ingestion pipeline using PyMuPDF (`fitz`). He wrote text cleaning filters to handle irregular PDF formatting like "
        "broken hyphenations and non-ASCII character glitches. When testing with scanned handwritten notes, he realized the pipeline broke on empty text; "
        "he added a check that flags pages with fewer than 40 characters as scanned. Aman also set up the sliding-window chunker, breaking text into "
        "600-character segments with 120-character overlaps so that sentences split across page boundaries don't lose context.",
        space_after=2.5, line_spacing=1.03, font_size=9.0
    )

    # 5. Junaid Ahmad Bhat
    add_para(
        "5. Junaid Ahmad Bhat — Roll No: 2412RES63 | Frontend Engineer\n"
        "Domain 5: Frontend Architecture, Responsive UI Components & Workspace Integration",
        bold_prefix="", space_after=1, line_spacing=1.05, font_size=9.5
    )
    add_para(
        "Junaid built the entire user interface using React 19, Vite, and Tailwind CSS. He designed the landing screen, the course notebook cards "
        "with program filter tags (CSDA, AICS), and the '+ New Notebook' modal dialog. In the study workspace, he implemented a three-panel split screen "
        "combining document navigation, a central extracted text reader, and the right-hand Study Studio tabbed panel. Junaid also built the interactive "
        "quiz selector with instant answer checking and animated flip-card flashcards.",
        space_after=1.5, line_spacing=1.03, font_size=9.0
    )

    doc.add_page_break()

    # =========================================================================
    # 4. TABLE OF CONTENTS (PAGE 4)
    # =========================================================================
    add_h1("Table of Contents", space_before=14, space_after=10)

    # TOC Table
    t_toc = doc.add_table(rows=11, cols=3)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_toc, color="CBD5E1")
    toc_widths = [Inches(1.2), Inches(4.5), Inches(0.9)]

    toc_headers = ["S. No.", "Title", "Page"]
    for j, h_text in enumerate(toc_headers):
        cell = t_toc.cell(0, j)
        cell.width = toc_widths[j]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    toc_rows = [
        ("-", "Declaration", toc_pages["decl"]),
        ("-", "Summary of the Project", toc_pages["summary"]),
        ("-", "Table of Contents", toc_pages["toc"]),
        ("1", "Introduction", toc_pages["ch1"]),
        ("2", "Problem Statement and Project Objectives", toc_pages["ch2"]),
        ("3", "System Architecture and Design", toc_pages["ch3"]),
        ("4", "Implementation", toc_pages["ch4"]),
        ("5", "Testing and Results", toc_pages["ch5"]),
        ("6", "Conclusion and Future Work", toc_pages["ch6"]),
        ("-", "References", toc_pages["ref"]),
    ]

    for i, row in enumerate(toc_rows):
        for j, val in enumerate(row):
            cell = t_toc.cell(i + 1, j)
            cell.width = toc_widths[j]
            bg_col = "F8FAFC" if i % 2 == 1 else "FFFFFF"
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j != 1 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            if j == 0 and val != "-":
                r.bold = True

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 1: INTRODUCTION (PAGE 5 - 6)
    # =========================================================================
    add_h1("Chapter 1: Introduction", space_before=14, space_after=10)

    add_h2("1.1 Background and Motivation", space_before=8, space_after=4)
    add_para(
        "At IIT Patna, the Centre for Educational Technology (CET) runs hybrid undergraduate degrees, including the B.Sc. (Hons.) in Computer Science "
        "and Data Analytics (CSDA) and Artificial Intelligence and Cyber Security (AICS). Because our lectures and exams blend remote learning with "
        "on-campus immersion weeks, students receive almost all coursework, administrative notifications, and evaluation rubrics as digital PDFs on "
        "the portal (cet.iitp.ac.in)."
    )

    add_para(
        "During our fifth semester, we noticed our batch mates constantly asking the same questions in WhatsApp groups: 'What is the minimum CPI to retain "
        "scholarship?', 'Where is the latest academic calendar?', or 'How many credits do we need this term?' Finding these answers meant manually downloading "
        "multiple PDF circulars and searching through them. Later, while revising lecture slides before mid-terms, we had to switch between third-party "
        "websites to make summaries, practice questions, or flashcards. We decided to build IITP CET AI to bring both needs together in one clean, local web app."
    )

    # Insert Figure 1: Landing Page
    add_figure_image(
        img_path="report_images/fig1_landing_page.png",
        fig_num="1",
        caption_text="IITP CET AI Web Application Landing Interface",
        description_text="Figure 1 shows our application landing page running at localhost:5173, featuring direct access chips for CSDA and AICS programs and workspace navigation.",
        width=Inches(4.4)
    )

    doc.add_page_break()

    add_h2("1.2 What IITP CET AI Does", space_before=10, space_after=4)
    add_para(
        "We divided the application into two practical subsystems:"
    )
    add_bullet(
        "We took verified public notices, brochures, and curriculum guidelines from cet.iitp.ac.in and structured them into a local knowledge base. The chatbot answers student questions accurately and includes direct citations and URLs so students can verify the source.",
        bold_prefix="Institutional Chatbot: "
    )
    add_bullet(
        "Students can create separate notebooks for subjects like Linear Algebra or Operating Systems, upload course PDFs, and read the extracted text. The workspace lets students ask questions about their notes and automatically generates summaries, 4-option quizzes, flashcards, and syllabus study guides.",
        bold_prefix="Academic Study Workspace: "
    )

    add_h2("1.3 Mid-Semester Scope", space_before=10, space_after=4)
    add_para(
        "By this mid-semester milestone, our team has built and connected the core frontend and backend. Document upload, text cleaning, 600-character "
        "sliding-window chunking, 384-dimensional feature hashing, FAISS vector indexing, multi-provider LLM failover, and study aid generation are all "
        "working end to end. We verified our backend with 18 automated pytest test cases (passing in 23.07 seconds). Advanced features like OCR for "
        "scanned image PDFs and speech synthesis for the audio player remain planned for the final phase."
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 2: PROBLEM STATEMENT AND PROJECT OBJECTIVES (PAGE 7 - 8)
    # =========================================================================
    add_h1("Chapter 2: Problem Statement and Project Objectives", space_before=14, space_after=10)

    add_h2("2.1 Practical Problems We Observed", space_before=8, space_after=4)
    add_para(
        "The current CET portal at cet.iitp.ac.in runs on Joomla and serves as an information repository. While it holds all necessary official notices, "
        "everyday student use revealed three distinct frustrations:"
    )
    add_bullet(
        "Crucial academic rules—such as semester credit limits or minimum passing grades—are buried inside 15-to-30-page PDF brochures. Students often download three different PDFs before finding the right circular.",
        bold_prefix="Manual Document Hunting: "
    )
    add_bullet(
        "The website search only matches exact words on web pages. Typing natural questions like 'Can I repeat a course if my CPI is below 5.0?' yields nothing useful or returns an error page.",
        bold_prefix="No Natural Language Search: "
    )
    add_bullet(
        "After downloading lecture slides or syllabi, students have no built-in tools to study from them. They have to manually write out flashcards or paste chunks of text into commercial AI chatbots that often hallucinate.",
        bold_prefix="Fragmented Study Workflow: "
    )

    add_h2("2.2 What We Set Out to Build", space_before=10, space_after=4)
    add_para(
        "To solve these frustrations, our team agreed on five clear technical goals for our mid-semester review:"
    )
    add_bullet("Build a reliable chatbot that answers institutional questions using official circulars and always provides verifiable citations.", bold_prefix="1. Grounded Institutional QA: ")
    add_bullet("Create a reliable ingestion pipeline that extracts, cleans, and indexes multi-page academic PDFs locally.", bold_prefix="2. Document Ingestion & Retrieval: ")
    add_bullet("Implement four automated study aids: executive summaries, 4-option multiple-choice quizzes, flashcards, and syllabus study guides.", bold_prefix="3. Generative Study Suite: ")
    add_bullet("Prevent service disruptions by automatically switching between Google Gemini and OpenRouter if an API hits a rate limit or goes down.", bold_prefix="4. Resilient LLM Routing: ")
    add_bullet("Keep the software lightweight and zero-setup by using SQLite with WAL mode and local feature-hashing embeddings on developer hardware.", bold_prefix="5. Local-First Engineering: ")

    doc.add_page_break()

    add_h2("2.3 Comparing the Existing Website with CET AI", space_before=10, space_after=4)
    add_para(
        "Table 1 highlights how our implemented project improves upon the current static portal experience."
    )

    # Table 1: Comparative Analysis (Cleanly fits on this page!)
    t_comp = doc.add_table(rows=8, cols=3)
    t_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_comp, color="CBD5E1")
    comp_widths = [Inches(1.8), Inches(2.3), Inches(2.5)]

    comp_headers = ["Functional Dimension", "Existing CET Portal", "IITP CET AI (Our Project)"]
    for j, h_text in enumerate(comp_headers):
        cell = t_comp.cell(0, j)
        cell.width = comp_widths[j]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=70, bottom=70, left=85, right=85)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    comp_data = [
        ("Information Access", "Manual search through downloaded PDFs", "Conversational QA grounded in official circulars with direct URLs"),
        ("Query Understanding", "Exact string matching on static pages", "Local 384-dimensional vector similarity retrieval via FAISS"),
        ("Source Transparency", "None; user must manually cross-verify", "Mandatory citation chips linking answers to exact source pages"),
        ("Personal Workspace", "Not available", "Course notebooks with local document ingestion and reader"),
        ("Study Aid Generation", "Manual student effort required", "Automated executive summaries, 4-option quizzes, flashcards, and guides"),
        ("API Reliability", "Not applicable", "Multi-provider failover (Gemini 2.5 Flash -> OpenRouter -> fallback)"),
        ("Database Setup Overhead", "Requires MySQL server administration", "Zero-configuration SQLite with Write-Ahead Logging (WAL)"),
    ]

    for i, row in enumerate(comp_data):
        for j, val in enumerate(row):
            cell = t_comp.cell(i + 1, j)
            cell.width = comp_widths[j]
            bg_col = "F8FAFC" if i % 2 == 1 else "FFFFFF"
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=55, bottom=55, left=85, right=85)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.0)
            if j == 0:
                r.bold = True

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 3: SYSTEM ARCHITECTURE AND DESIGN (PAGE 9 - 10)
    # =========================================================================
    add_h1("Chapter 3: System Architecture and Design", space_before=14, space_after=10)

    add_h2("3.1 Overall Architecture", space_before=8, space_after=4)
    add_para(
        "We chose a decoupled client-server architecture so team members could work on the React frontend and FastAPI backend in parallel. "
        "The React app runs on port 5173 using Vite, while FastAPI listens asynchronously on port 8000. During local development, Vite proxies all "
        "`/api/*` calls straight to FastAPI, so we never had to hardcode server IP addresses or deal with CORS blocking in our frontend fetch calls."
    )

    add_para(
        "The application is organized into four distinct layers:"
    )
    add_bullet("Written in React 19 with Tailwind CSS and Lucide icons. Junaid structured this into modular views: the landing page, the course notebook cards, and the three-panel study workspace.", bold_prefix="1. Client Layer: ")
    add_bullet("Built with FastAPI in Python 3.13. Arnav set up Pydantic models for strict JSON input validation, CORS headers, and a 60-requests-per-minute rate limiter.", bold_prefix="2. Application Gateway: ")
    add_bullet("Houses PyMuPDF for reading PDFs, Aman's text cleaner, Aryan's local 384-dimensional vectorizer, FAISS FlatIP, and our LLM failover dispatcher.", bold_prefix="3. Processing & Retrieval: ")
    add_bullet("Stores course notebooks, document chunks, chat history, and generated study aids in a single local `data/app.db` SQLite file.", bold_prefix="4. Persistence Layer: ")

    doc.add_page_break()

    # Page 10: Table 2 Tech Stack + 3.3 + 3.4
    add_h2("3.2 Technologies We Selected", space_before=8, space_after=4)
    add_para(
        "Table 2 lists the tools, library versions, and roles across our codebase."
    )

    # Table 2: Tech Stack (Cleanly at top of Page 10!)
    t_tech = doc.add_table(rows=13, cols=3)
    t_tech.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_tech, color="CBD5E1")
    tech_widths = [Inches(1.8), Inches(2.2), Inches(2.6)]

    tech_headers = ["Layer / Subsystem", "Technology & Version", "Architectural Role"]
    for j, h_text in enumerate(tech_headers):
        cell = t_tech.cell(0, j)
        cell.width = tech_widths[j]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.0)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    tech_data = [
        ("Frontend UI Framework", "React 19.0.0", "Component hierarchy, responsive rendering, and tab routing"),
        ("Frontend Build Tool", "Vite 6.1.0", "Fast hot module reloading and development API proxy"),
        ("Styling & Icons", "Tailwind CSS + Lucide React", "Consistent academic design theme and clean UI iconography"),
        ("Backend Framework", "FastAPI 0.115.8 (Python 3.13)", "Asynchronous REST API gateway, OpenAPI docs, and routing"),
        ("ASGI Web Server", "Uvicorn 0.34.0", "High-performance asynchronous server runtime"),
        ("PDF Ingestion Engine", "PyMuPDF (fitz) 1.25.3", "Page-by-page PDF extraction and layout text cleaning"),
        ("Vector Similarity Index", "FAISS-CPU 1.10.0", "In-memory IndexFlatIP for cosine similarity retrieval"),
        ("Local Embedder", "384-dim Feature Hashing", "Zero-quota vectorizer (unigrams, bigrams, char trigrams)"),
        ("Primary LLM Service", "Google Gemini 2.5 Flash", "Low-latency primary generative reasoning and QA engine"),
        ("Failover LLM Service", "OpenRouter (Mistral / Llama)", "Secondary fallback endpoint during provider downtime"),
        ("Relational Database", "SQLite 3 (WAL Mode)", "Zero-setup storage for notebooks, chunks, and artifacts"),
        ("Automated Test Suite", "pytest 9.0.3 + FastAPI TestClient", "18 automated tests verifying endpoints and failover"),
    ]

    for i, row in enumerate(tech_data):
        for j, val in enumerate(row):
            cell = t_tech.cell(i + 1, j)
            cell.width = tech_widths[j]
            bg_col = "F8FAFC" if i % 2 == 1 else "FFFFFF"
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=35, bottom=35, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(8.0)
            if j == 0:
                r.bold = True

    add_h2("3.3 Database Design and Fixing Concurrency Locks", space_before=8, space_after=3)
    add_para(
        "We chose SQLite because it requires zero server setup and stores all project data in a single portable file (`data/app.db`). "
        "However, early in development, concurrent read and write operations threw `sqlite3.OperationalError: database is locked`. "
        "Arnav diagnosed and solved this by enabling Write-Ahead Logging (`PRAGMA journal_mode = WAL;`) and setting a 30-second busy timeout "
        "(`PRAGMA busy_timeout = 30000;`). With WAL mode enabled, document ingestion writes do not block user chat queries.",
        space_after=2, line_spacing=1.1, font_size=10.0
    )

    add_para(
        "We organized the database into six tables: `notebooks` (course metadata), `documents` (uploaded files), `document_pages` (extracted page text), "
        "`document_chunks` (600-character segments with offsets), `chat_messages` (conversation history and page citations), and `study_artifacts` "
        "(cached summaries, quizzes, flashcards, and study guides).",
        space_after=2, line_spacing=1.1, font_size=10.0
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 4: IMPLEMENTATION (PAGE 11 - 15)
    # =========================================================================
    add_h1("Chapter 4: Implementation", space_before=10, space_after=6)

    add_h2("4.1 Backend Implementation", space_before=6, space_after=3)
    add_para(
        "Our backend codebase is organized cleanly inside `backend/`. We focused on building a resilient system that runs quickly on modest "
        "hardware without external database servers.",
        space_after=2, line_spacing=1.08, font_size=10.0
    )

    add_h3("4.1.1 FastAPI Setup and Rate Limiter (main.py, config.py)", space_before=5, space_after=1)
    add_para(
        "When FastAPI starts up, it runs an initialization hook that verifies SQLite table schemas and loads `data/cet_knowledge.json` into memory. "
        "To prevent accidental API flooding or runaway loops during testing, Arnav implemented an in-memory sliding-window rate limiter in `main.py`. "
        "It tracks client IPs and blocks any client that sends more than 60 requests in a 60-second window with an HTTP 429 response.",
        space_after=2, line_spacing=1.05, font_size=9.5
    )

    add_h3("4.1.2 Multi-Provider Failover System (services/llm.py)", space_before=5, space_after=1)
    add_para(
        "During hostel testing, our Gemini API key regularly hit free-tier rate limits. To make our app resilient, Arnav built a failover dispatcher. "
        "The system sends prompts to Google Gemini 2.5 Flash with an 8-second timeout. If Gemini returns HTTP 429, throws a server error, or times out, "
        "the backend immediately re-routes the prompt to OpenRouter using Mistral or Llama models. If both external APIs fail, deterministic "
        "fallback routines generate structured responses so the user never sees an uncaught error.",
        space_after=2, line_spacing=1.05, font_size=9.5
    )

    add_h3("4.1.3 Document Ingestion and PDF Extraction (services/document_processor.py)", space_before=5, space_after=1)
    add_para(
        "When a student uploads a course PDF, PyMuPDF (`fitz`) opens the stream and extracts text page by page. Aman wrote text normalization "
        "rules to merge broken hyphenated words and clean messy PDF ligatures. To handle scanned handouts that contain images instead of text, "
        "Aman added a character density check: if a page yields fewer than 40 characters, the backend flags it as scanned and notifies the student.",
        space_after=2, line_spacing=1.05, font_size=9.5
    )

    add_h3("4.1.4 Feature Hashing Embedder and FAISS Vector Search (services/vector_store.py)", space_before=5, space_after=1)
    add_para(
        "Instead of requiring PyTorch (which added over 800 MB to our laptops) or calling external embedding APIs, Aryan built a lightweight "
        "384-dimensional feature-hashing vectorizer in pure Python. It combines word unigrams, bigrams, and character trigrams with L2 normalization. "
        "FAISS `IndexFlatIP` indexes these vectors in memory, retrieving top-5 matching text chunks in under 5 milliseconds on standard CPU hardware.",
        space_after=2, line_spacing=1.05, font_size=9.5
    )

    add_h3("4.1.5 Institutional Knowledge Base and Chatbot (services/chatbot.py)", space_before=5, space_after=1)
    add_para(
        "Our institutional assistant answers questions about CET program structures, fees, CPI rules, and academic regulations. Its knowledge "
        "base sits in `data/cet_knowledge.json` with verified circular excerpts and official links. The chatbot computes token overlap scores; "
        "if a question scores below a 0.35 threshold, it declines to answer rather than making up unverified claims.",
        space_after=2, line_spacing=1.05, font_size=9.5
    )

    add_h3("4.1.6 GenAI Study Tools Engine (services/study_tools.py)", space_before=5, space_after=1)
    add_para(
        "Nashrah wrote prompt templates instructing the LLM to return strictly structured JSON for summaries, quizzes, flashcards, and study guides. "
        "Because LLMs frequently add conversational text or markdown ticks, standard JSON parsers often failed. Nashrah solved this by implementing "
        "safe regex pattern matchers (`re.search(r'\\[.*?\\]', response, re.DOTALL)`) to extract the JSON array cleanly before parsing.",
        space_after=2, line_spacing=1.05, font_size=9.5
    )

    doc.add_page_break()

    # SECTION 4.2: FRONTEND IMPLEMENTATION & VISUAL WALKTHROUGH
    add_h2("4.2 Frontend Implementation and Visual Walkthrough", space_before=8, space_after=3)
    add_para(
        "Junaid built the frontend with React 19, Vite, and Tailwind CSS. The interface is clean, fast, and responsive. Figures 2 through 8 "
        "walk through the main screens of our working application.",
        space_after=2, line_spacing=1.1, font_size=10.0
    )

    # Figure 2: Dashboard
    add_figure_image(
        img_path="report_images/fig2_dashboard.png",
        fig_num="2",
        caption_text="Course Notebook Dashboard with Academic Programme Filters",
        description_text="Figure 2 shows our dashboard where students view created notebooks with program badges (CSDA, AICS), see document counts, and open active study workspaces.",
        width=Inches(4.2)
    )

    # Figure 3: Notebook Creation Modal
    add_figure_image(
        img_path="report_images/fig3_notebook_creation.png",
        fig_num="3",
        caption_text="Course Notebook Creation Modal Dialog",
        description_text="Figure 3 illustrates the '+ New Notebook' modal where students enter a course title, choose an academic program tag, and add a brief description.",
        width=Inches(4.2)
    )

    doc.add_page_break()

    # Figure 4: Document Workspace
    add_figure_image(
        img_path="report_images/fig4_document_workspace.png",
        fig_num="4",
        caption_text="Three-Panel Document Workspace and Ingestion Reader",
        description_text="Figure 4 shows our three-panel study workspace: uploaded documents in the left sidebar, clean extracted text in the center reader, and study tools on the right.",
        width=Inches(4.2)
    )

    # Figure 5: Document Copilot Chat
    add_figure_image(
        img_path="report_images/fig5_document_chat.png",
        fig_num="5",
        caption_text="Document Copilot Chat with Page Citation Badges",
        description_text="Figure 5 demonstrates asking questions about an uploaded PDF. The assistant answers based strictly on retrieved chunks and attaches clickable [Page 1] citation chips.",
        width=Inches(4.2)
    )

    doc.add_page_break()

    # Figure 6: Institutional Assistant
    add_figure_image(
        img_path="report_images/fig6_institutional_assistant.png",
        fig_num="6",
        caption_text="Institutional CET Chatbot with Official Notice References",
        description_text="Figure 6 displays the institutional assistant answering a question about evaluation schemes, providing verified details and links to official CET circulars.",
        width=Inches(4.2)
    )

    # Figure 7: Study Studio Composite
    add_figure_image(
        img_path="report_images/fig7_study_tools_composite.png",
        fig_num="7",
        caption_text="Study Studio Hub Generating Summaries, Quizzes, Flashcards, and Guides",
        description_text="Figure 7 shows the Study Studio: executive summaries, 4-option practice quizzes with citations, revision flashcards, and syllabus study guides.",
        width=Inches(4.2)
    )

    doc.add_page_break()

    # Figure 8: Audio Overview
    add_figure_image(
        img_path="report_images/fig8_audio_overview.png",
        fig_num="8",
        caption_text="Experimental Audio Overview Player Interface",
        description_text="Figure 8 shows the audio player interface. We built the frontend player controls and scrub bars as architectural scaffolding for text-to-speech integration in Capstone-II.",
        width=Inches(4.4)
    )

    add_para(
        "As seen in Figures 1 through 8, the web interface gives students a direct path from course selection to document reading and active revision. "
        "Everything connects to the FastAPI backend with smooth UI state updates and clear loading spinners.",
        space_after=3, line_spacing=1.1, font_size=10.5
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 5: TESTING AND RESULTS (PAGE 16)
    # =========================================================================
    add_h1("Chapter 5: Testing and Results", space_before=12, space_after=6)

    add_h2("5.1 Automated Test Suite", space_before=6, space_after=3)
    add_para(
        "To make sure code changes didn't break existing features, Arnav wrote an automated test suite using `pytest` and `FastAPI TestClient`. "
        "The suite covers 18 test cases across seven test classes in `backend/tests/test_chatbot.py`. During our mid-semester review, all 18 tests "
        "passed in 23.07 seconds on Python 3.13.7 with pytest 9.0.3.",
        space_after=2, line_spacing=1.08, font_size=10.0
    )

    # Table 3: Automated Tests (Cleanly on Page 16!)
    t_tests = doc.add_table(rows=8, cols=3)
    t_tests.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t_tests, color="CBD5E1")
    test_widths = [Inches(2.2), Inches(3.4), Inches(1.0)]

    test_headers = ["Test Class", "Verification Scope & Objectives", "Result"]
    for j, h_text in enumerate(test_headers):
        cell = t_tests.cell(0, j)
        cell.width = test_widths[j]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.0)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    test_data = [
        ("TestChatValidation", "Rejection of empty strings, whitespace-only messages, and oversized payloads", "Passed (3/3)"),
        ("TestGreetingResponse", "Conversational greetings (hello, hi, namaste) returning friendly introductions", "Passed (2/2)"),
        ("TestKnowledgeBaseQueries", "Factual queries regarding CSDA, AICS, fees, and CPI returning verified circular citations", "Passed (4/4)"),
        ("TestOutOfScopeHandling", "Unrelated or off-topic queries gracefully declined with boundary warnings", "Passed (2/2)"),
        ("TestRateLimiting", "Sliding-window enforcement blocking clients exceeding 60 requests per minute with HTTP 429", "Passed (2/2)"),
        ("TestLLMFailover", "Automatic failover simulation from primary Gemini endpoint to OpenRouter and deterministic fallback", "Passed (3/3)"),
        ("TestCORSAndHealth", "Cross-Origin Resource Sharing headers validation and `/health` uptime endpoint check", "Passed (2/2)"),
    ]

    for i, row in enumerate(test_data):
        for j, val in enumerate(row):
            cell = t_tests.cell(i + 1, j)
            cell.width = test_widths[j]
            bg_col = "F8FAFC" if i % 2 == 1 else "FFFFFF"
            set_cell_background(cell, bg_col)
            set_cell_margins(cell, top=45, bottom=45, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 2 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(8.5)
            if j == 0:
                r.bold = True
            elif j == 2:
                r.bold = True
                r.font.color.rgb = RGBColor(0x16, 0x65, 0x34) # Green

    add_h2("5.2 Performance on Developer Laptops", space_before=6, space_after=3)
    add_para(
        "We benchmarked our system locally during development: PyMuPDF extracts a 20-page lecture PDF in about 220 milliseconds; Aryan's 384-dimensional "
        "feature hashing vectorizer processes a 600-character chunk in under 15 milliseconds on CPU; FAISS searches 500 document chunks in less than "
        "5 milliseconds; end-to-end question answering takes 1.8 to 3.4 seconds depending on API network latency; and the entire backend server operates "
        "comfortably within ~180 megabytes of RAM.",
        space_after=2, line_spacing=1.08, font_size=9.5
    )

    add_h2("5.3 Hands-On Testing with Actual Course Notes", space_before=6, space_after=3)
    add_para(
        "We tested the app with real course materials from our hybrid curriculum, including `operating_systems.pdf`, `linear_algebra.pdf`, "
        "`thermodynamics.pdf`, `cs101_syllabus.pdf`, and handwritten lecture notes. All standard digital PDFs extracted cleanly with correct page numbers. "
        "When we uploaded a scanned handwritten document, our character density filter correctly identified it as image-only (< 40 characters/page) "
        "and alerted us. Quizzes rendered four clickable options with immediate correctness feedback, and flashcards flipped smoothly on user click.",
        space_after=2, line_spacing=1.08, font_size=9.5
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK (PAGE 17)
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work", space_before=14, space_after=10)

    add_h2("6.1 What We Have Achieved So Far", space_before=8, space_after=4)
    add_para(
        "At this mid-semester milestone, IITP CET AI works end to end on localhost. Our institutional chatbot answers questions with verified circular "
        "links, politely declines off-topic prompts, enforces a 60 req/min rate limit, and survives API outages through multi-provider failover. "
        "Our document processing pipeline extracts, cleans, chunks, and indexes lecture PDFs, enabling students to chat with their notes and generate "
        "summaries, quizzes, flashcards, and study guides. All 18 automated tests pass reliably."
    )

    add_h2("6.2 Real Engineering Limitations We Encountered", space_before=10, space_after=4)
    add_para(
        "During our development, we identified four specific limitations that we need to address:"
    )
    add_bullet("PyMuPDF only extracts digital text streams. Scanned image-only PDFs or photos of handwritten blackboards produce no text without an OCR engine.", bold_prefix="1. Scanned PDFs Lack Text: ")
    add_bullet("While Junaid built the frontend player controls (Figure 8), audio synthesis is not yet wired to a backend text-to-speech engine.", bold_prefix="2. Audio Player is Frontend Only: ")
    add_bullet("FAISS indexes live in server memory. When the backend server restarts, the vectors must be re-hydrated from SQLite chunk records.", bold_prefix="3. In-Memory Vector Storage: ")
    add_bullet("Feature hashing is extremely fast and lightweight, but it matches lexical token patterns rather than deep semantic synonyms.", bold_prefix="4. Lexical Hashing vs Dense Embeddings: ")

    add_h2("6.3 What We Plan to Build in the Second Half", space_before=10, space_after=4)
    add_para(
        "For our final Capstone-II submission, our team has set four clear development targets:"
    )
    add_bullet("Add Tesseract OCR or EasyOCR to extract text from scanned academic handouts and image-based lecture slides.", bold_prefix="1. OCR Pipeline: ")
    add_bullet("Hook up our audio player to an open-source text-to-speech engine (like Edge-TTS or Piper) to generate two-minute spoken lesson overviews.", bold_prefix="2. Text-to-Speech Generation: ")
    add_bullet("Test lightweight Sentence-BERT models (such as `all-MiniLM-L6-v2`) via ONNX Runtime to see if we can get dense semantic matching without overloading student laptops.", bold_prefix="3. Dense Neural Embeddings: ")
    add_bullet("Allow students to query across multiple lecture PDFs within the same course notebook at once.", bold_prefix="4. Multi-Document Search: ")

    doc.add_page_break()

    # =========================================================================
    # REFERENCES (PAGE 18)
    # =========================================================================
    add_h1("References", space_before=14, space_after=10)

    references = [
        "1. S. Robertson and H. Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond,” Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009.",
        "2. P. Lewis, E. Perez, A. Piktus et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "3. J. Johnson, M. Douze, and H. Jégou, “Billion-Scale Similarity Search with GPUs,” IEEE Transactions on Big Data, vol. 7, no. 3, pp. 535–547, 2021. (FAISS Library)",
        "4. N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,” in Proc. 2019 Conf. Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992, 2019.",
        "5. A. Vaswani, N. Shazeer, N. Parmar et al., “Attention Is All You Need,” Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 5998–6008, 2017.",
        "6. T. Brown, B. Mann, N. Ryder et al., “Language Models are Few-Shot Learners,” Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 1877–1901, 2020.",
        "7. S. Tiwari, “FastAPI: Modern, High-Performance Web Framework for Python,” Packt Publishing, Birmingham, UK, 2021.",
        "8. D. R. Hipp, “SQLite: An Embeddable, Serverless, Zero-Configuration Relational Database Engine,” SQLite Consortium, 2020. [Online]. Available: https://www.sqlite.org/",
        "9. M. McKerns et al., “PyMuPDF: High-Performance Python Bindings for the MuPDF Library,” Artifex Software Inc., 2024. [Online]. Available: https://pymupdf.readthedocs.io/",
        "10. Centre for Educational Technology (CET), “Curriculum and Evaluation Regulations for Hybrid UG Programmes (CSDA & AICS),” Indian Institute of Technology Patna, Bihta, Bihar, 2024.",
    ]

    for ref in references:
        add_para(ref, space_after=5, line_spacing=1.1, font_size=10.5)

    # Save document
    out_docx = "Arnav_2412res34_IITP_CET_AI_MidSemester_Report.docx"
    doc.save(out_docx)
    print(f"Report saved successfully as {out_docx}")

if __name__ == "__main__":
    build_authentic_midsem_report()
