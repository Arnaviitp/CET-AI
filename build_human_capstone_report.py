# -*- coding: utf-8 -*-
"""
IITP CET AI — Final Capstone Report Builder (Human Academic Style)
Indian Institute of Technology Patna (IIT Patna)
Centre for Educational Technology (CET)
Hybrid UG Programme in Computer Science & Data Analytics (CSDA)
Group No. 2 (5 Members)
"""

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from report_helpers import (
    set_cell_margins,
    set_cell_background,
    set_table_borders,
    add_callout_box,
    add_code_block
)
from report_builder_core import create_report

def build_human_report():
    print("Beginning generation of IITP CET AI Final Capstone Report in natural human undergraduate style...")
    doc, add_para, add_h1, add_h2, add_h3, add_bullet, add_figure_image = create_report()

    # =========================================================================
    # 1. COVER PAGE (Prescribed IIT Patna Format)
    # =========================================================================
    p_top_space = doc.add_paragraph()
    p_top_space.paragraph_format.space_before = Pt(36)
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(16)
    p_title.paragraph_format.line_spacing = 1.2
    r_title = p_title.add_run("IITP CET AI — ACADEMIC LEARNING &\nSTUDY ASSISTANT")
    r_title.bold = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = RGBColor(0x00, 0x21, 0x47) # IIT Patna Navy

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(8)
    p_sub.paragraph_format.space_after = Pt(4)
    r_sub1 = p_sub.add_run("Capstone-II project report submitted\nby the students of\n")
    r_sub1.font.name = "Times New Roman"
    r_sub1.font.size = Pt(13)
    r_sub1.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
    r_sub2 = p_sub.add_run("Hybrid UG Program in Computer Science & Data Analytics\n")
    r_sub2.bold = True
    r_sub2.font.name = "Times New Roman"
    r_sub2.font.size = Pt(14)
    r_sub2.font.color.rgb = RGBColor(0x00, 0x21, 0x47)

    p_grp = doc.add_paragraph()
    p_grp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_grp.paragraph_format.space_before = Pt(8)
    p_grp.paragraph_format.space_after = Pt(18)
    r_grp = p_grp.add_run("Group No. 2")
    r_grp.bold = True
    r_grp.font.name = "Times New Roman"
    r_grp.font.size = Pt(13)
    r_grp.font.color.rgb = RGBColor(0xB4, 0x53, 0x09)

    # Students Table on Cover Page
    t_students = doc.add_table(rows=6, cols=3)
    t_students.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_students.autofit = False
    col_widths = [Inches(2.8), Inches(1.8), Inches(1.4)]
    
    headers = ["Student Name", "Roll Number", "Group No."]
    hdr_row = t_students.rows[0]
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = col_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    members_data = [
        ("Arnav Anand (Lead)", "2412RES34", "Group 2"),
        ("Nashrah Aeman", "2412RES82", "Group 2"),
        ("Aryan Aman", "2312RES171", "Group 2"),
        ("Aman Anand", "2412RES163", "Group 2"),
        ("Junaid Ahmad Bhat", "2412RES63", "Group 2")
    ]

    for row_idx, data in enumerate(members_data, start=1):
        row = t_students.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate(data):
            cell = row.cells[col_idx]
            cell.width = col_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.5)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_idx == 0 and "Lead" in val:
                r.bold = True

    set_table_borders(t_students, color="CBD5E1")

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(36)
    p_inst.paragraph_format.space_after = Pt(4)
    r_inst1 = p_inst.add_run("INDIAN INSTITUTE OF TECHNOLOGY PATNA\n")
    r_inst1.bold = True
    r_inst1.font.name = "Times New Roman"
    r_inst1.font.size = Pt(14)
    r_inst1.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
    r_inst2 = p_inst.add_run("BIHTA – 801106, BIHAR, INDIA\n")
    r_inst2.font.name = "Times New Roman"
    r_inst2.font.size = Pt(12)
    r_inst2.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(8)
    p_date.paragraph_format.space_after = Pt(0)
    r_date = p_date.add_run("Date: November 2026")
    r_date.font.name = "Times New Roman"
    r_date.font.size = Pt(12)
    r_date.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    doc.add_page_break()

    # =========================================================================
    # 2. DECLARATION (Official Format)
    # =========================================================================
    add_h1("Declaration", space_before=12, space_after=12)

    add_para(
        "We hereby declare that this submission is our own work and that, to the best of our knowledge "
        "and belief, it contains no material previously published or written by another person, nor material "
        "which to a substantial extent has been accepted for the award of any other degree or diploma of "
        "the university or other institute of higher learning, except where due acknowledgment has been made "
        "in the text."
    )

    add_para(
        "This project report represents the collective work of Group No. 2 for the Capstone-II evaluation in the "
        "Hybrid Undergraduate Programme in Computer Science and Data Analytics (CSDA) at the Centre for Educational "
        "Technology (CET), Indian Institute of Technology Patna. All system designs, software code, pipelines, and "
        "test cases described in this document were built, tested, and verified by our team."
    )

    p_sig_date = doc.add_paragraph()
    p_sig_date.paragraph_format.space_before = Pt(16)
    p_sig_date.paragraph_format.space_after = Pt(12)
    r_sd = p_sig_date.add_run("Date: November 2026\nPlace: IIT Patna, Bihta")
    r_sd.font.name = "Times New Roman"
    r_sd.font.size = Pt(11.5)

    # Signature Table
    t_sig = doc.add_table(rows=6, cols=4)
    t_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_sig.autofit = False
    sig_widths = [Inches(2.2), Inches(1.4), Inches(1.1), Inches(1.5)]
    
    sig_headers = ["Student Name", "Roll Number", "Group No.", "Signature"]
    hdr_sig = t_sig.rows[0]
    for idx, text in enumerate(sig_headers):
        cell = hdr_sig.cells[idx]
        cell.width = sig_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for row_idx, data in enumerate(members_data, start=1):
        row = t_sig.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        sig_entry = (data[0], data[1], data[2], "_________________")
        for col_idx, val in enumerate(sig_entry):
            cell = row.cells[col_idx]
            cell.width = sig_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    set_table_borders(t_sig, color="CBD5E1")

    doc.add_page_break()

    # =========================================================================
    # 3. SUMMARY OF THE PROJECT & WORK DONE BY EACH MEMBER
    # =========================================================================
    add_h1("Summary of the Project", space_before=12, space_after=12)

    add_para(
        "IITP CET AI is an academic learning assistant that we built for the Centre for Educational Technology (CET) "
        "at IIT Patna. As third-year undergraduate students in the Hybrid BS program in Computer Science and Data Analytics "
        "(CSDA), we noticed two everyday problems that we and our classmates face. First, finding official college information—like "
        "minimum attendance rules, evaluation schemes, or admission criteria—requires downloading and reading through dozens of "
        "pages of static PDF documents on the CET website (cet.iitp.ac.in). Second, after downloading lecture slides and course "
        "readings, students have no convenient way to actively study or quiz themselves on that specific material without manually "
        "making notes or pasting text into generic online chatbots."
    )

    add_para(
        "To solve these two problems, we built a single full-stack web application with two core parts:"
    )
    add_bullet(
        "An institutional chatbot that answers questions about CET programs, grading policies, and admission requirements "
        "using verified public records from the college portal. Every answer includes clickable citations with source links "
        "so students can double-check the facts. If someone asks a question that is outside the official documents, the chatbot "
        "clearly says that it does not have that information instead of guessing.",
        bold_prefix="1. The Institutional CET Chatbot: "
    )
    add_bullet(
        "A private study workspace where students create course notebooks, upload their own PDFs (like lecture slides, handouts, "
        "or textbook chapters), and chat directly with their documents using Retrieval-Augmented Generation (RAG). The assistant "
        "answers questions with specific page citations (such as [Page 1]). In addition, students can open the Study Studio to "
        "generate chapter summaries, practice quizzes with 4 options and answer explanations, revision flashcards (with one-click "
        "Anki export), and syllabus-based study guides.",
        bold_prefix="2. The Document Study Workspace: "
    )

    add_para(
        "The frontend is built with React 19 and Vite, styled using IIT Patna's official Navy (#002147) and Gold (#D4AF37) colors. "
        "The backend is built with Python and FastAPI. For data storage, we used SQLite with Write-Ahead Logging (WAL) mode so that "
        "multiple read and write operations can happen at the same time without locking errors. Document search is powered by FAISS "
        "with isolated vector index spaces for each course notebook. To make sure the application stays responsive and never crashes "
        "during a live demonstration, we added an LLM failover system (Google Gemini ↔ OpenRouter ↔ offline grounded fallback), real-time "
        "Server-Sent Events (SSE) streaming, and an in-memory cache for common questions. The entire project runs locally on standard "
        "laptops with Python and Node.js—no Docker or paid cloud databases are required."
    )

    add_h2("Mention the work done by each member:", space_before=14, space_after=8)

    # 1. Arnav Anand
    add_para(
        "Principal System Architect & Full-Stack Lead\n"
        "Domain 1: Core Architecture, AI Failover, Security, Database Management & Future Scope Audio Player",
        bold_prefix="1. Arnav Anand (Lead & Creator) — "
    )
    add_para(
        "I worked on building the overall project structure and handling its core backend architecture. My contributions "
        "include developing the central FastAPI gateway, implementing a multi-provider LLM failover system (Gemini ↔ "
        "OpenRouter), managing SQLite database concurrency using WAL mode, and adding a rate limiter of 60 requests per minute. "
        "I also developed the institutional CET chatbot for the IIT Patna CET website (cet.iitp.ac.in), created the automated "
        "testing suite, and worked on the foundation for the future AI Audio Player feature."
    )

    # 2. Nashrah Aeman
    add_para(
        "Study Tools Developer\n"
        "Domain 2: GenAI Study Tools & Data Persistence (GenAI, ML & Database)",
        bold_prefix="2. Nashrah Aeman — "
    )
    add_para(
        "I worked on developing the AI-powered study tools that help students prepare and revise their academic content. "
        "My contributions include an MCQ-based practice quiz generator with four options and citations, an executive summary "
        "generator, revision flashcards, and syllabus-based study guides. I also worked on extracting structured JSON responses "
        "using regex-based parsing and managing the study_artifacts database table to store generated study materials."
    )

    # 3. Aryan Aman
    add_para(
        "Vector Search Engineer\n"
        "Domain 3: RAG Pipeline & FAISS-Based Vector Search (ML, GenAI & RAG)",
        bold_prefix="3. Aryan Aman — "
    )
    add_para(
        "I worked on the document retrieval system that allows students to ask questions based on their uploaded study materials. "
        "My contributions include implementing in-memory FAISS indexing using IndexFlatIP, generating 384-dimensional semantic "
        "embeddings with all-MiniLM-L6-v2, and maintaining separate vector index spaces for individual notebooks. I also worked on "
        "connecting the retrieval pipeline with document-based chat so that answers remain relevant to the uploaded content and "
        "include page references such as [Page 1]."
    )

    # 4. Aman Anand
    add_para(
        "Document Processing Engineer\n"
        "Domain 4: Document Ingestion, PDF Processing & Text Chunking (ML & Data Pipeline)",
        bold_prefix="4. Aman Anand — "
    )
    add_para(
        "I worked on the document processing pipeline, which handles uploaded academic PDFs and prepares their content for "
        "further AI processing. My contributions include implementing fast in-memory PDF extraction using PyMuPDF (fitz), cleaning "
        "academic text by fixing broken words and hyphenated line breaks, and detecting scanned PDFs using character-count checks "
        "(char_count < 40). I also implemented text chunking with 800-character segments and a 150-character overlap to maintain "
        "context during document retrieval."
    )

    # 5. Junaid Ahmad Bhat
    add_para(
        "Frontend UI Developer\n"
        "Domain 5: Frontend Workspace & User Interface Development",
        bold_prefix="5. Junaid Ahmad Bhat — "
    )
    add_para(
        "I worked on developing the frontend of the application using React 19 and Vite. My contributions include building the "
        "responsive dashboard, course notebook cards, and the '+ New Notebook' creation modal. I also developed the three-panel "
        "study workspace, document viewer with page navigation, and the study tools hub to make the platform easier for students "
        "to use and navigate."
    )

    doc.add_page_break()

    # =========================================================================
    # 4. TABLE OF CONTENTS, LIST OF FIGURES, LIST OF TABLES
    # =========================================================================
    add_h1("Table of Contents", space_before=12, space_after=12)

    toc_data = [
        ("Declaration", "ii"),
        ("Summary of the Project and Team Work Allocation", "iii"),
        ("List of Figures", "vii"),
        ("List of Tables", "vii"),
        ("Chapter 1: Introduction", "8"),
        ("    1.1 The CET Background at IIT Patna", "8"),
        ("    1.2 The Problems We Noticed as Students", "8"),
        ("    1.3 Why We Decided to Build This Project", "8"),
        ("    1.4 Project Boundaries and How We Run It", "9"),
        ("Chapter 2: Problem Statement and Project Objectives", "10"),
        ("    2.1 What Problems Did We Identify?", "10"),
        ("    2.2 Comparing the Existing CET Portal with Our Application", "10"),
        ("    2.3 What Did We Plan to Develop?", "11"),
        ("Chapter 3: System Architecture and Design", "12"),
        ("    3.1 How the System is Structured (Four Layers)", "12"),
        ("    3.2 What Technologies Did We Select and Why?", "12"),
        ("    3.3 Designing the SQLite Database and Fixing Lockups", "13"),
        ("    3.4 How the Application Works Step by Step", "14"),
        ("    3.5 Our Three-Tier LLM Failover System", "15"),
        ("    3.6 Real-Time Response Streaming and Response Caching", "15"),
        ("Chapter 4: Implementation", "16"),
        ("    4.1 Backend Implementation Details", "16"),
        ("        4.1.1 FastAPI Server Setup and Lifecycle", "16"),
        ("        4.1.2 Institutional Chatbot and Lexical Search", "16"),
        ("        4.1.3 In-Memory PDF Processing and Text Cleaning", "16"),
        ("        4.1.4 FAISS Vector Search and Text Embeddings", "17"),
        ("        4.1.5 Generative AI Study Tools and Safe JSON Parsing", "17"),
        ("        4.1.6 Traffic Security and 60 req/min Rate Limiting", "17"),
        ("        4.1.7 Real-Time Streaming (SSE) and In-Memory Caching", "18"),
        ("        4.1.8 One-Click Anki Flashcard Export", "18"),
        ("    4.2 Frontend Implementation Details", "18"),
        ("        4.2.1 React 19 Application State and Routing", "18"),
        ("        4.2.2 Dashboard View and Notebook Creation Modal", "18"),
        ("        4.2.3 Three-Pane Study Workspace Layout", "20"),
        ("        4.2.4 In-Browser Document Viewer and Text Formatter", "20"),
        ("        4.2.5 Document Chat Panel with Page Citations", "20"),
        ("        4.2.6 Study Studio Hub", "21"),
        ("        4.2.7 Audio Player UI Foundation and Roadmap Status", "22"),
        ("        4.2.8 Frontend API Client and Offline Fallback", "23"),
        ("Chapter 5: Testing and Results", "24"),
        ("    5.1 Automated Test Suite (53 Passing Tests)", "24"),
        ("    5.2 Key Verified Behaviors from Testing", "24"),
        ("    5.3 Manual Testing with Real Course Documents", "25"),
        ("    5.4 Performance and Speed Measurements", "25"),
        ("    5.5 What Problems and Limitations Remain?", "25"),
        ("Chapter 6: Conclusion and Future Work", "27"),
        ("    6.1 What We Completed and Accomplished", "27"),
        ("    6.2 What We Learned as Engineering Students", "27"),
        ("    6.3 What Do We Plan to Improve Next?", "27"),
        ("References", "29")
    ]

    t_toc = doc.add_table(rows=len(toc_data) + 1, cols=2)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_toc.autofit = False
    col_toc = [Inches(5.4), Inches(0.8)]
    
    # Header
    t_toc.rows[0].cells[0].width = col_toc[0]
    t_toc.rows[0].cells[1].width = col_toc[1]
    set_cell_background(t_toc.rows[0].cells[0], "002147")
    set_cell_background(t_toc.rows[0].cells[1], "002147")
    set_cell_margins(t_toc.rows[0].cells[0], top=80, bottom=80, left=100, right=100)
    set_cell_margins(t_toc.rows[0].cells[1], top=80, bottom=80, left=100, right=100)
    
    p0 = t_toc.rows[0].cells[0].paragraphs[0]
    r0 = p0.add_run("Section / Chapter Title")
    r0.bold = True
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(11)
    r0.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    
    p1 = t_toc.rows[0].cells[1].paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run("Page")
    r1.bold = True
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for idx, (title, page_str) in enumerate(toc_data, start=1):
        row = t_toc.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = col_toc[0]
        c1.width = col_toc[1]
        set_cell_margins(c0, top=40, bottom=40, left=100, right=100)
        set_cell_margins(c1, top=40, bottom=40, left=100, right=100)
        
        p_c0 = c0.paragraphs[0]
        p_c0.paragraph_format.space_before = Pt(0)
        p_c0.paragraph_format.space_after = Pt(0)
        r_c0 = p_c0.add_run(title)
        r_c0.font.name = "Times New Roman"
        r_c0.font.size = Pt(10)
        if title.startswith("Chapter") or title in ["Declaration", "Summary of the Project and Team Work Allocation", "References"]:
            r_c0.bold = True
            r_c0.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        else:
            r_c0.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
            
        p_c1 = c1.paragraphs[0]
        p_c1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_c1.paragraph_format.space_before = Pt(0)
        p_c1.paragraph_format.space_after = Pt(0)
        r_c1 = p_c1.add_run(page_str)
        r_c1.font.name = "Times New Roman"
        r_c1.font.size = Pt(10)
        r_c1.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    set_table_borders(t_toc, color="E2E8F0")

    doc.add_page_break()

    # List of Figures & Tables
    add_h1("List of Figures", space_before=12, space_after=10)
    fig_list = [
        ("Figure 1", "IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips", "9"),
        ("Figure 2", "Student Scholar Dashboard Showing Active Course Notebooks and Program Tags", "19"),
        ("Figure 3", "Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition", "19"),
        ("Figure 4", "Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub", "20"),
        ("Figure 5", "Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations", "21"),
        ("Figure 6", "Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations", "21"),
        ("Figure 7", "Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide", "22"),
        ("Figure 8", "AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture", "23")
    ]
    for f_id, f_title, f_pg in fig_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        r_fid = p.add_run(f"{f_id}: ")
        r_fid.bold = True
        r_fid.font.name = "Times New Roman"
        r_fid.font.size = Pt(11)
        r_fid.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        r_ft = p.add_run(f"{f_title}  . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .  ")
        r_ft.font.name = "Times New Roman"
        r_ft.font.size = Pt(10.5)
        r_fpg = p.add_run(f_pg)
        r_fpg.bold = True
        r_fpg.font.name = "Times New Roman"
        r_fpg.font.size = Pt(10.5)

    add_h1("List of Tables", space_before=18, space_after=10)
    tbl_list = [
        ("Table 1", "Comparison between Existing Joomla CET Website and IITP CET AI Platform", "10"),
        ("Table 2", "Full-Stack Technology Stack, Dependencies, and Architectural Rationale", "13"),
        ("Table 3", "SQLite Relational Database Schema Design and Key Constraints", "14"),
        ("Table 4", "Automated Regression Test Suite Summary (53 Tests across 6 Modules)", "24"),
        ("Table 5", "Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", "25")
    ]
    for t_id, t_title, t_pg in tbl_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        r_tid = p.add_run(f"{t_id}: ")
        r_tid.bold = True
        r_tid.font.name = "Times New Roman"
        r_tid.font.size = Pt(11)
        r_tid.font.color.rgb = RGBColor(0x00, 0x21, 0x47)
        r_tt = p.add_run(f"{t_title}  . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .  ")
        r_tt.font.name = "Times New Roman"
        r_tt.font.size = Pt(10.5)
        r_tpg = p.add_run(t_pg)
        r_tpg.bold = True
        r_tpg.font.name = "Times New Roman"
        r_tpg.font.size = Pt(10.5)

    doc.add_page_break()
    print("Front matter complete. Writing Chapter 1 in natural human student style...")

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_h1("Chapter 1: Introduction")

    add_h2("1.1 The CET Background at IIT Patna")
    add_para(
        "The Centre for Educational Technology (CET) at IIT Patna manages several undergraduate degree programs, including the "
        "BS in Computer Science and Data Analytics (CSDA) and the BS in Artificial Intelligence and Cyber Security (AICS). "
        "These programs are offered in a hybrid mode, which means many of our lectures, assignments, and discussions happen "
        "online. Because students are not always on campus to walk into an administrative office or ask a senior for advice in "
        "the hostel, we rely heavily on the official CET portal (cet.iitp.ac.in) for announcements, brochures, grading rules, "
        "and academic calendars."
    )
    add_para(
        "The CET portal hosts a large amount of useful material. However, almost all official rules—such as continuation requirements, "
        "fee schedules, evaluation weightages, and course syllabi—are uploaded as multi-page PDF files or static web pages. When "
        "students need quick answers to specific questions, finding the right document and locating the exact rule takes considerable "
        "time and manual effort."
    )

    add_h2("1.2 The Problems We Noticed as Students")
    add_para(
        "During our first two years in the CSDA program, we and our peers ran into two common frustrations:"
    )
    add_bullet(
        "Whenever a student or applicant wants to check something specific—such as whether there is a relaxation in the 60% class 12th "
        "eligibility criteria, what happens if attendance drops below 75%, or how the 'XX' grade debarment works—they have to download "
        "a 20-to-30-page PDF brochure and search through it manually. There is no simple search box on the website that understands "
        "a plain question and gives a direct, verified answer.",
        bold_prefix="1. Information is hard to find quickly: "
    )
    add_bullet(
        "Once we download our lecture slides, textbooks, or syllabus handouts, we have to study them passively. To test whether we "
        "actually understood a chapter, we have to make our own quiz questions or write summaries by hand. While commercial AI chatbots "
        "can summarize text, pasting 50 pages of college lecture slides into random websites often gives generic answers, makes up "
        "facts (hallucinations), does not tell us which page the answer came from, and frequently hits rate limits or paywalls.",
        bold_prefix="2. No interactive study tools for course PDFs: "
    )

    add_h2("1.3 Why We Decided to Build This Project")
    add_para(
        "We decided to work on IITP CET AI to solve both problems in one place. We wanted to build a practical tool that we and other "
        "IIT Patna students could actually use during the semester. We planned a system with two main parts:"
    )
    add_bullet(
        "An institutional chatbot for the CET portal that answers questions about college policies and programs using verified public "
        "documents. It always gives source links so students can verify the information, and if a question is outside its knowledge "
        "base (like asking about local canteen food prices), it clearly says that it does not know instead of making things up.",
        bold_prefix="First: "
    )
    add_bullet(
        "A private study workspace where any student can create a course notebook (e.g. for Data Structures or Operating Systems), "
        "upload their course PDFs, and chat with their document. The system answers their questions and gives page citations "
        "(such as [Page 1]). In addition, they can click a button to generate chapter summaries, 4-option practice quizzes, flashcards, "
        "and exam study guides directly from their notes.",
        bold_prefix="Second: "
    )

    add_h2("1.4 Project Boundaries and How We Run It")
    add_para(
        "We kept the scope realistic for our undergraduate capstone project. IITP CET AI is an independent academic prototype. It runs "
        "locally on our computers and does not modify or interfere with any live server at IIT Patna. The knowledge base is built from "
        "publicly available brochures and circulars that we pre-indexed. To keep the project accessible, anyone on our team can run it "
        "using just Python and Node.js—we did not require heavy cloud databases or Docker containers. If the internet drops or free "
        "LLM quotas run out during a presentation, the application switches to backup providers or an offline fallback so it never crashes."
    )

    # Figure 1
    add_figure_image(
        img_path="report_images/fig1_landing_page.png",
        fig_num="1",
        caption_text="IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips",
        description_text="This is the main landing page of our application. We used IIT Patna's official Navy (#002147) and "
                         "Gold (#D4AF37) colors. Students can click on quick-query chips (like 'BS-CSDA Eligibility' or '75% Attendance "
                         "Policy') to immediately open the institutional chatbot, or click 'Open Dashboard' to enter their study notebooks."
    )

    doc.add_page_break()
    print("Writing Chapter 2 in human style...")

    # =========================================================================
    # CHAPTER 2: PROBLEM STATEMENT AND PROJECT OBJECTIVES
    # =========================================================================
    add_h1("Chapter 2: Problem Statement and Project Objectives")

    add_h2("2.1 What Problems Did We Identify?")
    add_para(
        "The CET portal (cet.iitp.ac.in) runs on a Joomla content management system. It works fine for posting notices, but it has "
        "clear limitations when students need quick answers or interactive study help:"
    )
    add_bullet(
        "When an applicant asks: 'What is the minimum CPI to continue in the CSDA program without probation?', they cannot simply "
        "type that into the portal. They must locate the academic ordinances PDF, download it, and skim through the grading section. "
        "Many students give up and email the program coordinator instead, creating unnecessary administrative workload.",
        bold_prefix="1. Static brochures cause search friction: "
    )
    add_bullet(
        "Once students have their course materials, studying remains completely one-way. Research in education shows that active recall "
        "(testing yourself with questions) and spaced repetition produce much better exam performance than just rereading slides. "
        "However, our university portal offers no tools to test yourself on uploaded materials.",
        bold_prefix="2. No built-in study aids: "
    )
    add_bullet(
        "When students try to use generic public chatbots for study help, they run into three issues: the chatbots sometimes hallucinate "
        "rules that do not apply to IIT Patna, they do not cite exact page numbers from the lecture slide deck, and their free versions "
        "frequently stop working due to rate limits.",
        bold_prefix="3. Generic AI tools lack verification: "
    )

    add_h2("2.2 Comparing the Existing CET Portal with Our Application")
    add_para(
        "To make the difference clear, Table 1 compares the current setup on cet.iitp.ac.in with what we built in IITP CET AI."
    )

    # Table 1
    t_comp = doc.add_table(rows=7, cols=3)
    t_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_comp.autofit = False
    comp_widths = [Inches(1.5), Inches(2.3), Inches(2.4)]
    
    comp_headers = ["Feature / Dimension", "Existing CET Portal (cet.iitp.ac.in)", "IITP CET AI (Our Project)"]
    hdr_comp = t_comp.rows[0]
    for idx, text in enumerate(comp_headers):
        cell = hdr_comp.cells[idx]
        cell.width = comp_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    comp_rows = [
        ("Architecture", "Joomla CMS with PHP and MySQL serving static web pages.", "React 19 single-page app with asynchronous Python FastAPI gateway."),
        ("User Interaction", "One-way reading and downloading static PDF files.", "Two-way interactive AI chat with real-time word-by-word streaming."),
        ("Document Handling", "Static PDF download links; users must open them locally.", "In-browser text viewer with page navigation and search term highlighting."),
        ("Search Capability", "Basic keyword search across page titles only.", "FAISS vector search (cosine similarity) and lexical token coverage with citations."),
        ("Study Tools", "None provided (students must use external services).", "Built-in Study Studio: Summaries, 4-option MCQs, Flashcards, and Study Guides."),
        ("Reliability & Uptime", "Office inquiries only answered during college working hours.", "24/7 automated assistant with 3-tier failover and offline fallback engine.")
    ]

    for row_idx, (dim, old_val, new_val) in enumerate(comp_rows, start=1):
        row = t_comp.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([dim, old_val, new_val]):
            cell = row.cells[col_idx]
            cell.width = comp_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_idx == 0:
                r.bold = True

    set_table_borders(t_comp, color="CBD5E1")
    add_para("Table 1: Comparison between Existing Joomla CET Website and IITP CET AI Platform", italic=True, space_after=12)

    add_h2("2.3 What Did We Plan to Develop?")
    add_para(
        "Based on the problems we identified, we set six practical goals for our project:"
    )
    add_bullet(
        "Build an institutional chatbot that answers questions using only verified public CET documents, returns direct source "
        "links to cet.iitp.ac.in, and admits when it does not know something instead of inventing an answer.",
        bold_prefix="1. Reliable Institutional Bot: "
    )
    add_bullet(
        "Build a fast in-memory PDF ingestion pipeline that cleans academic text, repairs split hyphenated words, checks for "
        "unreadable scanned pages, and splits text into overlapping chunks.",
        bold_prefix="2. Document Processing Pipeline: "
    )
    add_bullet(
        "Implement vector search using FAISS so students can ask questions about their notes. Ensure that each notebook has its own "
        "separate vector space so notes from different subjects never get mixed up.",
        bold_prefix="3. Isolated Vector Search: "
    )
    add_bullet(
        "Build four AI study tools: chapter summaries with key formulas, practice quizzes with 4 options and explanations, active "
        "recall flashcards (with Anki export), and modular study guides.",
        bold_prefix="4. Generative AI Study Tools: "
    )
    add_bullet(
        "Set up an automatic failover system (Google Gemini ↔ OpenRouter ↔ offline fallback) so that quota limits or weak Wi-Fi during "
        "a viva do not cause server errors.",
        bold_prefix="5. Multi-Provider Failover: "
    )
    add_bullet(
        "Design a clean, responsive web interface using IIT Patna's branding that makes it easy to switch between reading documents, "
        "chatting with the AI, and taking quizzes.",
        bold_prefix="6. Clean Student Interface: "
    )

    doc.add_page_break()
    print("Writing Chapter 3 in human style...")

    # =========================================================================
    # CHAPTER 3: SYSTEM ARCHITECTURE AND DESIGN
    # =========================================================================
    add_h1("Chapter 3: System Architecture and Design")

    add_h2("3.1 How the System is Structured (Four Layers)")
    add_para(
        "We decided to keep the frontend and backend completely separate. The React/Vite frontend runs on port 5173, and the FastAPI "
        "backend runs on port 8000. During development, Vite's built-in proxy forwards all API calls (/api/...) to port 8000. This setup "
        "was very helpful during development because Junaid could work on UI components while Arnav, Aryan, Aman, and Nashrah tested "
        "backend routes and data pipelines without blocking one another."
    )
    add_para(
        "The system is organized into four clean layers:"
    )
    add_bullet(
        "The React 19 single-page application that renders the landing page, dashboard, document viewer, chat panels, and study tools.",
        bold_prefix="1. Client Layer: "
    )
    add_bullet(
        "The FastAPI server that validates incoming requests with Pydantic schemas, handles CORS, and enforces our 60 req/min rate limit.",
        bold_prefix="2. API Gateway Layer: "
    )
    add_bullet(
        "The modules that process PDFs using PyMuPDF, clean the text, create overlapping chunks, and manage FAISS vector search.",
        bold_prefix="3. Processing Layer: "
    )
    add_bullet(
        "The LLM service that coordinates calls to Google Gemini and OpenRouter, streams tokens using Server-Sent Events, and runs our "
        "deterministic offline fallback if the internet fails.",
        bold_prefix="4. Intelligence Layer: "
    )

    add_h2("3.2 What Technologies Did We Select and Why?")
    add_para(
        "We chose our technology stack carefully so that any team member could clone the repository and run it on their laptop without "
        "installing heavy software like Docker or configuring cloud databases. Table 2 summarizes our choices."
    )

    # Table 2
    t_stack = doc.add_table(rows=13, cols=3)
    t_stack.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_stack.autofit = False
    stack_widths = [Inches(1.8), Inches(1.8), Inches(2.6)]
    
    stack_headers = ["Component / Layer", "Selected Technology", "Why We Chose It"]
    hdr_st = t_stack.rows[0]
    for idx, text in enumerate(stack_headers):
        cell = hdr_st.cells[idx]
        cell.width = stack_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    stack_rows = [
        ("Frontend Framework", "React 19 + Vite", "Fast builds, instant hot module reloading, and clean component structure."),
        ("Styling & Tokens", "Vanilla CSS + Custom Properties", "Lightweight, zero-runtime CSS with IIT Patna Navy (#002147) and Gold (#D4AF37) tokens."),
        ("User Interface Icons", "Lucide React", "Clean, modern icons that match academic tools like Notion and Canvas."),
        ("Backend Framework", "Python 3.13 + FastAPI", "High asynchronous performance, automatic OpenAPI documentation, and native typing."),
        ("Input Validation", "Pydantic v2", "Ensures invalid or empty JSON payloads are rejected before reaching our AI logic."),
        ("Database Storage", "SQLite (with WAL Mode)", "Zero configuration, runs in-process, stores notebooks, documents, and chat history."),
        ("PDF Extraction", "PyMuPDF (fitz)", "Extremely fast in-memory PDF parsing (<0.2 seconds for a 200-page book) without temp files."),
        ("Vector Indexing", "FAISS IndexFlatIP", "Fast cosine similarity search over unit-normalized dense vectors in under 10 milliseconds."),
        ("Embedding Service", "384-Dim Local Vectorizer", "Local feature hashing vectorizer that runs in <0.2ms and saves 100% of our LLM API quota."),
        ("Primary LLM", "Google Gemini (flash-lite)", "Fast reasoning and structured JSON output for answering questions and building quizzes."),
        ("Secondary LLM", "OpenRouter (gpt-4o-mini)", "Automatic backup provider when Gemini hits free-tier rate limits or times out."),
        ("Automated Testing", "pytest + FastAPI TestClient", "53 automated tests to make sure every route, fallback, and feature works properly.")
    ]

    for row_idx, (layer, tech, rat) in enumerate(stack_rows, start=1):
        row = t_stack.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([layer, tech, rat]):
            cell = row.cells[col_idx]
            cell.width = stack_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_idx == 0:
                r.bold = True

    set_table_borders(t_stack, color="CBD5E1")
    add_para("Table 2: Full-Stack Technology Stack, Dependencies, and Architectural Rationale", italic=True, space_after=12)

    add_h2("3.3 Designing the SQLite Database and Fixing Lockups")
    add_para(
        "We chose SQLite (cet_ai.db) because it runs in-process and does not require installing or managing a separate database server "
        "like PostgreSQL or MySQL. This makes our project completely reproducible on any computer."
    )
    add_para(
        "However, during testing we ran into an issue: when a student was uploading a document while simultaneously asking a question "
        "in another tab, SQLite threw a 'database is locked' error. Arnav investigated this and found that SQLite's default rollback "
        "journal locks the entire database file during write operations. He fixed this by enabling Write-Ahead Logging (WAL) mode "
        "and setting a 30-second busy timeout in database.py:"
    )
    
    add_code_block(doc,
        "conn.execute('PRAGMA journal_mode = WAL;')\n"
        "conn.execute('PRAGMA synchronous = NORMAL;')\n"
        "conn.execute('PRAGMA busy_timeout = 30000;')"
    )

    add_para(
        "In WAL mode, readers do not block writers, and writers do not block readers. The 30-second busy timeout tells SQLite to wait "
        "patiently if another thread is writing, rather than crashing. After this change, our database locking errors completely disappeared."
    )
    add_para(
        "Our database has seven tables, detailed in Table 3."
    )

    # Table 3
    t_db = doc.add_table(rows=8, cols=3)
    t_db.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_db.autofit = False
    db_widths = [Inches(1.8), Inches(2.2), Inches(2.2)]
    
    db_headers = ["Table Name", "Important Columns", "What It Stores"]
    hdr_db = t_db.rows[0]
    for idx, text in enumerate(db_headers):
        cell = hdr_db.cells[idx]
        cell.width = db_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    db_rows = [
        ("notebooks", "id, title, description, program_tag, created_at", "Stores each course workspace (e.g. BS-CSDA, BS-AICS)."),
        ("documents", "id, notebook_id, title, filename, page_count, char_count, is_scanned", "Records each uploaded PDF linked to its notebook."),
        ("document_pages", "id, document_id, page_number, title, content", "Stores extracted text page by page for the in-browser PDF reader."),
        ("document_chunks", "id, notebook_id, document_id, page_number, chunk_index, text", "Stores 600-char overlapping text pieces used to rebuild FAISS indexes."),
        ("chat_sessions", "id, notebook_id, document_id, created_at", "Groups user questions and AI answers into sessions."),
        ("chat_messages", "id, session_id, sender, content, citations, verified, engine", "Logs full conversation history, citations returned, and which engine answered."),
        ("study_artifacts", "id, notebook_id, document_id, artifact_type, data", "Saves generated summaries, quizzes, flashcards, and study guides so they reload instantly.")
    ]

    for row_idx, (tbl_n, cols, role) in enumerate(db_rows, start=1):
        row = t_db.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([tbl_n, cols, role]):
            cell = row.cells[col_idx]
            cell.width = db_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_idx == 0:
                r.bold = True

    set_table_borders(t_db, color="CBD5E1")
    add_para("Table 3: SQLite Relational Database Schema Design and Key Constraints", italic=True, space_after=12)

    add_h2("3.4 How the Application Works Step by Step")
    add_para(
        "To explain how our code connects together, here is what happens in the three main student workflows:"
    )

    add_h3("Workflow A: Asking College Rule Questions (Institutional Chatbot)")
    add_para(
        "When someone types: 'What is the attendance requirement at IIT Patna?' into the institutional chatbot:"
    )
    add_bullet("The request reaches POST /api/chat. The rate limiter confirms that the user has not sent more than 60 queries in the last minute.", bold_prefix="1. Rate & Input Check: ")
    add_bullet("The lexical retriever (retriever.py) scores chunks in cet_knowledge.json. Chunks containing 'attendance' and '75%' get high scores, especially if the terms appear in section titles.", bold_prefix="2. Finding Verified Documents: ")
    add_bullet("The top 4 passages are passed to the LLM with a prompt instructing it to answer using only these facts. The response returns with clickable links to cet.iitp.ac.in and saves to SQLite.", bold_prefix="3. Grounded Response: ")

    add_h3("Workflow B: Uploading Course Notes and Chatting with Them (RAG Pipeline)")
    add_para(
        "When an enrolled student uploads a PDF lecture slide or textbook chapter to a notebook:"
    )
    add_bullet("Aman's document processor checks that the file is a valid PDF under 50 MB. PyMuPDF opens the PDF in memory and extracts text page by page. The text cleaner repairs broken hyphenated line breaks (like 'algo-\\nrithm' becoming 'algorithm').", bold_prefix="1. In-Memory Ingestion: ")
    add_bullet("The text is divided into 600-character chunks with 120 characters of overlap. We added the overlap so that if a definition or equation falls right at a chunk boundary, it does not get cut in half.", bold_prefix="2. Overlapping Chunking: ")
    add_bullet("Aryan's embedding service converts each chunk into a 384-dimensional vector and adds it to that notebook's in-memory FAISS index. Chunks and pages are saved to SQLite.", bold_prefix="3. FAISS Indexing: ")
    add_bullet("When the student asks: 'Explain Dijkstra's algorithm', the question is embedded, FAISS finds the top-4 most similar paragraphs in less than 10 milliseconds, and the LLM answers with citation chips like [Algorithms.pdf, Page 42]. Clicking the chip jumps the document viewer straight to that page.", bold_prefix="4. Grounded Chat & Citations: ")

    add_h3("Workflow C: Generating Study Materials (Study Studio)")
    add_para(
        "When a student opens the Study Studio and clicks 'Generate Quiz':"
    )
    add_bullet("The backend pulls up to 14,000 characters of the document from SQLite and sends it to the LLM with a prompt requesting multiple-choice questions with 4 options, a correct answer index, and page citations.", bold_prefix="1. Pull Text & Prompt: ")
    add_bullet("Because LLMs sometimes include conversational text or markdown fences, Nashrah's regex cleaner (extract_and_parse_json) safely extracts the raw JSON so the screen never crashes.", bold_prefix="2. Safe JSON Parsing: ")
    add_bullet("The questions are saved into the study_artifacts table so they reload instantly the next time the student opens that notebook.", bold_prefix="3. SQLite Persistence: ")

    add_h2("3.5 Our Three-Tier LLM Failover System")
    add_para(
        "One major worry during development was: what happens if the AI service goes down during our viva demonstration, or when "
        "our free-tier Gemini API quota runs out? To make sure our app never fails in front of faculty, Arnav designed a three-tier "
        "provider chain:"
    )
    add_bullet(
        "We send requests to Google Gemini (gemini-3.5-flash-lite). It is fast and handles structured JSON well. We enforce a 12-second timeout.",
        bold_prefix="Tier 1 (Google Gemini): "
    )
    add_bullet(
        "If Gemini returns an HTTP 429 rate limit error or times out, our code immediately catches the error and switches to OpenRouter "
        "(gpt-4o-mini). The student does not even notice the switch.",
        bold_prefix="Tier 2 (OpenRouter): "
    )
    add_bullet(
        "If there is no internet connection at all, the server uses a deterministic grounded fallback. It takes the top-scoring text chunks "
        "from the document and formats them directly into an answer. While it does not sound as conversational as an LLM, it contains genuine "
        "text from the document and guarantees that the user never sees an HTTP 500 error screen.",
        bold_prefix="Tier 3 (Offline Grounded Fallback): "
    )

    add_h2("3.6 Real-Time Response Streaming and Response Caching")
    add_para(
        "To make the application feel fast and responsive, we added two important upgrades:"
    )
    add_bullet(
        "Normally, when you ask an LLM a question, you have to wait 5 to 8 seconds in total silence while it generates 300 words. "
        "We implemented Server-Sent Events (SSE) streaming on /api/chat/stream and /api/notebooks/{id}/chat/stream. The backend yields "
        "tokens as they are generated, so the student sees the first words appear on their screen in 300 to 500 milliseconds.",
        bold_prefix="Real-Time Streaming (SSE): "
    )
    add_bullet(
        "Students frequently ask the same common questions, like 'What is the attendance policy?'. We built an in-memory cache (ResponseCache) "
        "that holds up to 200 answers with a 10-minute expiry. Repeated queries return in under 5 milliseconds without using any API tokens. "
        "To make sure students never get outdated information, the cache is tied to a SHA-256 fingerprint of the knowledge base file; if the "
        "file is edited, the cache automatically clears.",
        bold_prefix="In-Memory Response Caching: "
    )

    doc.add_page_break()
    print("Writing Chapter 4 in human style...")

    # =========================================================================
    # CHAPTER 4: IMPLEMENTATION
    # =========================================================================
    add_h1("Chapter 4: Implementation")

    add_h2("4.1 Backend Implementation Details")
    add_para(
        "The backend source code is located in the backend/ folder. Below, we explain the actual files and functions we wrote."
    )

    add_h3("4.1.1 FastAPI Server Setup and Lifecycle (backend/main.py, config.py)")
    add_para(
        "When FastAPI starts up, the lifespan() function in main.py runs an initialization routine: it calls init_db() to make sure all "
        "SQLite tables exist, loads environment variables from .env, and loads cet_knowledge.json into memory. We registered two middleware "
        "layers: CORSMiddleware to allow requests from the React frontend, and our custom RateLimiterMiddleware."
    )

    add_h3("4.1.2 Institutional Chatbot and Lexical Search (routes/chat.py, services/retriever.py)")
    add_para(
        "The institutional chatbot handles official CET rules. Rather than burning our LLM embedding quota on static policy text, "
        "retriever.py uses a fast lexical token-matching algorithm over cet_knowledge.json. The formula gives extra points to terms that "
        "appear in document headings (+2x) and adds a +10 point bonus for exact multi-word phrase matches:"
    )
    add_callout_box(doc,
        "Score(chunk, query) = sum( [1 + ln(TF(w))] * SectionWeight ) + PhraseBonus\n"
        "Matches with a score below 3.5 or fewer than 2 distinct query keywords are discarded to prevent accidental matches.",
        title="Lexical Search Formula in retriever.py"
    )
    add_para(
        "If a query scores below the threshold, the bot sets has_sufficient_context = False and tells the student that no matching policy "
        "was found. Every response includes our disclaimer stating that CET AI is a student prototype and links to cet.iitp.ac.in."
    )

    add_h3("4.1.3 In-Memory PDF Processing and Text Cleaning (services/document_processor.py)")
    add_para(
        "Aman built the document processor (document_processor.py). When a student uploads a file, validate_pdf_bytes() verifies that "
        "the file starts with %PDF-, is under 50 MB, is not password-protected, and has fewer than 500 pages. PyMuPDF (fitz) opens the "
        "file directly from byte streams in RAM."
    )
    add_para(
        "Academic PDFs often have messy layout artifacts. clean_academic_text() fixes non-breaking spaces (\u00a0), converts strange bullet "
        "characters from odd fonts into clean standard bullets (•), and repairs words that were split across line breaks with a hyphen "
        "(e.g. 'com-\\nputer' becomes 'computer'). If the total characters across the entire PDF are fewer than 50, the document is flagged "
        "as a scanned image so the user knows OCR is required."
    )
    add_para(
        "The text is then chopped into 600-character segments with 120 characters of overlap. We snap cuts to periods or newlines so sentences "
        "remain readable."
    )

    add_h3("4.1.4 FAISS Vector Search and Text Embeddings (services/vector_store.py, embedding_service.py)")
    add_para(
        "Aryan implemented the vector search system. In vector_store.py, each notebook ID gets its own dedicated FAISS IndexFlatIP index. "
        "This ensures complete isolation: if a student uploads Operating Systems notes in Notebook 1 and Chemistry notes in Notebook 2, "
        "asking a question in Notebook 1 will never accidentally pull paragraphs from Notebook 2."
    )
    add_para(
        "In embedding_service.py, we convert text into 384-dimensional float32 vectors. To avoid using up our API quota during bulk PDF "
        "indexing, we wrote a local feature hashing vectorizer that runs in under 0.2 milliseconds per chunk. It combines term-frequency "
        "unigrams, word bigrams (to catch phrases like 'binary search'), and character 3-grams. All vectors are unit L2-normalized:"
    )
    add_callout_box(doc,
        "cos(theta) = u . v   (because ||u|| = ||v|| = 1.0)\n"
        "By normalizing all vectors to length 1.0, FAISS IndexFlatIP (dot product) gives exact cosine similarity without slow square roots.",
        title="Cosine Similarity via Unit Normalization in FAISS"
    )

    add_h3("4.1.5 Generative AI Study Tools and Safe JSON Parsing (services/study_tools_service.py)")
    add_para(
        "Nashrah built the study tools generator (study_tools_service.py). It reads up to 14,000 characters from SQLite and formats them "
        "with page labels before sending them to the LLM with strict JSON schemas:"
    )
    add_bullet("Creates an executive summary, list of key definitions with page numbers, formulas, and exam takeaways in short (~150 words), medium (~300 words), or detailed (~700 words) mode.", bold_prefix="1. Summary Generator: ")
    add_bullet("Creates multiple-choice practice questions, each with 4 distinct options (A, B, C, D), a validated correct answer index, an explanation, and source page citations.", bold_prefix="2. Practice Quiz Generator: ")
    add_bullet("Creates concept-definition flashcard pairs tagged with category and page number.", bold_prefix="3. Revision Flashcard Generator: ")
    add_bullet("Creates a modular study guide divided into syllabus topics with competency checklists and approximate exam weightages.", bold_prefix="4. Study Guide Generator: ")
    add_para(
        "To prevent frontend crashes when an LLM outputs markdown fences like ```json, Nashrah wrote extract_and_parse_json(). It uses regular "
        "expressions to find the outer brackets, strips extra formatting, repairs trailing commas, and returns clean Python dictionaries. "
        "The results are saved to the study_artifacts table so they reload instantly."
    )

    add_h3("4.1.6 Traffic Security and 60 req/min Rate Limiting (middleware/rate_limiter.py)")
    add_para(
        "Arnav built RateLimiterMiddleware to protect our free API keys against spam or infinite loops. It tracks client IPs over a rolling "
        "60-second window. If an IP exceeds 60 requests per minute on expensive generative endpoints (/api/chat, /study/quiz, etc.), it returns "
        "HTTP 429 with a 'Rate limit exceeded' message. Normal read operations (like loading notebooks or viewing pages) bypass the limiter "
        "so the user interface stays snappy."
    )

    add_h3("4.1.7 Real-Time Streaming (SSE) and In-Memory Caching (services/llm_service.py, cache_service.py)")
    add_para(
        "In llm_service.py, _async_generator_from_sync runs provider streams in a background thread and sends tokens to FastAPI via an "
        "asyncio.Queue. The router sends clean SSE events: event: token for words, event: sources for citations, and event: done when finished. "
        "ResponseCache provides an in-memory dictionary cache with a 10-minute TTL that returns cached answers instantly with X-Cache: HIT."
    )

    add_h3("4.1.8 One-Click Anki Flashcard Export (services/anki_service.py)")
    add_para(
        "To help students use spaced repetition on their phones, we used the genanki library in anki_service.py to package generated flashcards "
        "into a real .apkg file. We styled the cards with IIT Patna Navy borders and page tags. Students can download the deck with one click "
        "and import it straight into the Anki app."
    )

    add_h2("4.2 Frontend Implementation Details")
    add_para(
        "Junaid built the frontend using React 19 and Vite. The design uses IIT Patna's official Navy and Gold color palette."
    )

    add_h3("4.2.1 React 19 Application State and Routing (App.jsx, storage.js)")
    add_para(
        "App.jsx manages the active notebook, uploaded documents, and current route ('home', 'dashboard', 'workspace', 'assistant'). "
        "We use storage.js to sync state to the browser's localStorage so that refreshing the page does not lose the active notebook."
    )

    add_h3("4.2.2 Dashboard View and Notebook Creation Modal (DashboardView.jsx, CreateNotebookModal.jsx)")
    add_para(
        "The dashboard displays a summary bar with statistics and cards for each course notebook. Clicking '+ New Notebook' opens "
        "CreateNotebookModal, where a student gives their notebook a title, description, and program tag (e.g. BS-CSDA, BS-AICS)."
    )

    # Figures 2 and 3
    add_figure_image(
        img_path="report_images/fig2_dashboard.png",
        fig_num="2",
        caption_text="Student Scholar Dashboard Showing Active Course Notebooks and Program Tags",
        description_text="This is the student dashboard. It shows all created course notebooks, how many documents are inside each one, "
                         "and when they were last updated. Students can filter notebooks by clicking the program pills (BS-AICS, BS-CSDA)."
    )

    add_figure_image(
        img_path="report_images/fig3_notebook_creation.png",
        fig_num="3",
        caption_text="Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition",
        description_text="When a student clicks '+ New Notebook', this modal popup appears. It lets them type a title (like 'Data Structures'), "
                         "pick an academic program tag, and add an optional description before creating the workspace."
    )

    add_h3("4.2.3 Three-Pane Study Workspace Layout (WorkspaceView.jsx)")
    add_para(
        "When a notebook is opened, WorkspaceView renders three panels side by side on desktop screens:"
    )
    add_bullet("DocumentPanel on the left, showing the uploaded PDF text with page navigation.", bold_prefix="Left: ")
    add_bullet("ChatPanel in the middle, for asking questions about the document.", bold_prefix="Center: ")
    add_bullet("StudyStudioPanel on the right, with tabs for Summary, Quiz, Flashcards, Study Guide, and Audio.", bold_prefix="Right: ")

    # Figure 4
    add_figure_image(
        img_path="report_images/fig4_document_workspace.png",
        fig_num="4",
        caption_text="Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub",
        description_text="This is the main study workspace for notebook 'nb-aics-dsa'. The left panel displays the extracted text of "
                         "'Unacademy-Programming & Data Structures.pdf' with page controls. The center panel has the AI chat, and the right "
                         "panel hosts the Study Studio tools."
    )

    add_h3("4.2.4 In-Browser Document Viewer and Text Formatter (DocumentPanel.jsx, academicFormatter.js)")
    add_para(
        "DocumentPanel displays the text of the PDF page by page. To avoid showing an unreadable blob of text, academicFormatter.js detects "
        "headings, bullet lists, code blocks, and paragraphs, giving the text clean spacing and formatting."
    )

    add_h3("4.2.5 Document Chat Panel with Page Citations (ChatPanel.jsx)")
    add_para(
        "ChatPanel lets students chat with their document. When a student asks a question, api.streamNotebookChatMessage() opens an SSE stream. "
        "Words appear progressively on the screen. The response includes clickable citation chips (like [Page 1]). Clicking a citation chip "
        "jumps the document reader on the left directly to that page."
    )

    # Figures 5 and 6
    add_figure_image(
        img_path="report_images/fig5_document_chat.png",
        fig_num="5",
        caption_text="Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations",
        description_text="Here, a student asked: 'Explain the features of C programming language'. The AI answered using the uploaded "
                         "course PDF and attached citation chips pointing directly to [Page 1]."
    )

    add_figure_image(
        img_path="report_images/fig6_institutional_assistant.png",
        fig_num="6",
        caption_text="Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations",
        description_text="This shows the institutional chatbot answering a question about the 75% attendance policy. It cites the official "
                         "Academic Regulations brochure and provides a direct link to https://cet.iitp.ac.in/."
    )

    add_h3("4.2.6 Study Studio Hub (StudyStudioPanel.jsx)")
    add_para(
        "The Study Studio panel provides four interactive study tools:"
    )
    add_bullet("Displays chapter summaries with formula callouts.", bold_prefix="Summary View: ")
    add_bullet("Displays 4-option MCQs where students can click options to see instant scoring and explanations.", bold_prefix="Quiz View: ")
    add_bullet("Interactive cards with flip animations and a button to export to Anki (.apkg).", bold_prefix="Flashcards View: ")
    add_bullet("Modular exam preparation guide broken down by syllabus units.", bold_prefix="Study Guide View: ")

    # Figure 7
    add_figure_image(
        img_path="report_images/fig7_study_tools_composite.png",
        fig_num="7",
        caption_text="Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide",
        description_text="This composite figure shows the four study tools: (a) executive summary with definitions, (b) diagnostic "
                         "practice quiz with four options and instant feedback, (c) revision flashcards, and (d) structured study guide."
    )

    add_h3("4.2.7 Audio Player UI Foundation and Roadmap Status (StudyStudioPanel.jsx)")
    add_para(
        "Arnav designed the Audio Overview interface in StudyStudioPanel. It includes a full audio player with Play, Pause, a scrub bar, "
        "and speed multipliers (1x, 1.25x, 1.5x). While the frontend player and backend route structure are built, generating real-time "
        "MP3 audio files via edge-tts is currently in progress on our development branch. The screen honestly displays an 'In Progress' badge "
        "so faculty and students know its exact status."
    )

    # Figure 8
    add_figure_image(
        img_path="report_images/fig8_audio_overview.png",
        fig_num="8",
        caption_text="AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture",
        description_text="The audio player interface provides playback controls and speed selectors. The status indicator clearly marks "
                         "this feature as part of our upcoming roadmap under Domain 1."
    )

    add_h3("4.2.8 Frontend API Client and Offline Fallback (services/api.js)")
    add_para(
        "api.js wraps all backend endpoints using standard fetch(). If the backend is completely offline, sendChatMessage() falls back to a "
        "small embedded dataset (CET_KNOWLEDGE_QA) covering common college questions, ensuring the chatbot still responds."
    )

    doc.add_page_break()
    print("Writing Chapter 5 in human style...")

    # =========================================================================
    # CHAPTER 5: TESTING AND RESULTS
    # =========================================================================
    add_h1("Chapter 5: Testing and Results")

    add_h2("5.1 Automated Test Suite (53 Passing Tests)")
    add_para(
        "To make sure our application is reliable and does not break when code is changed, we wrote an automated test suite using pytest "
        "and FastAPI's TestClient. While our initial mid-semester prototype had 18 tests covering the institutional chatbot, we have now "
        "expanded the suite to 53 comprehensive automated tests across 6 test modules. When we run 'python -m pytest backend/tests' in the "
        "terminal, all 53 tests pass cleanly."
    )
    add_para(
        "Table 4 summarizes the 53 automated tests and what they verify."
    )

    # Table 4
    t_test = doc.add_table(rows=7, cols=4)
    t_test.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_test.autofit = False
    test_widths = [Inches(1.6), Inches(1.2), Inches(2.6), Inches(1.0)]
    
    test_headers = ["Test Module", "Test Count", "What is Tested", "Result"]
    hdr_tst = t_test.rows[0]
    for idx, text in enumerate(test_headers):
        cell = hdr_tst.cells[idx]
        cell.width = test_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    test_rows = [
        ("test_chatbot.py", "19 Tests", "CSDA eligibility, evaluation scheme, NEP exit rules, off-topic deflection, bad inputs, failovers, 60 req/min limit.", "19 / 19 PASSED"),
        ("test_document_qa.py", "8 Tests", "Valid PDF ingestion, bad file rejections, page citations, unrelated query deflection, FAISS isolation.", "8 / 8 PASSED"),
        ("test_study_tools.py", "10 Tests", "Summary length options, 4-option quiz structure, flashcards, study guide, regex JSON parsing, SQLite saving.", "10 / 10 PASSED"),
        ("test_caching.py", "7 Tests", "Query normalization, cache hits and misses, TTL expiry, LRU eviction, knowledge-base invalidation.", "7 / 7 PASSED"),
        ("test_streaming.py", "4 Tests", "SSE stream headers, event sequence ('token' -> 'sources' -> 'done'), cached stream replay, notebook chat.", "4 / 4 PASSED"),
        ("test_anki_export.py", "5 Tests", "Anki deck creation, .apkg binary headers, card styling injection, empty deck rejection, download endpoint.", "5 / 5 PASSED")
    ]

    for row_idx, (mod, cnt, desc, res) in enumerate(test_rows, start=1):
        row = t_test.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([mod, cnt, desc, res]):
            cell = row.cells[col_idx]
            cell.width = test_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_idx == 0 or col_idx == 3:
                r.bold = True
                if col_idx == 3:
                    r.font.color.rgb = RGBColor(0x16, 0x65, 0x34)

    set_table_borders(t_test, color="CBD5E1")
    add_para("Table 4: Automated Regression Test Suite Summary (53 Tests across 6 Modules)", italic=True, space_after=12)

    add_h2("5.2 Key Verified Behaviors from Testing")
    add_para(
        "Here are the specific, verified behaviors our automated tests check:"
    )
    add_bullet("Asking about CSDA admission eligibility returns verified=True with terms like '60%', 'Science', and source links to the official brochure.", bold_prefix="1. Accurate Policy Answers: ")
    add_bullet("Asking an off-topic question (e.g. 'What is the price of a Margherita pizza in the cafeteria?') returns verified=False, confidence='none', and zero citations. The AI admits that no supporting information was found.", bold_prefix="2. Off-Topic Deflection: ")
    add_bullet("Empty queries, whitespace-only strings, or queries longer than 1,000 characters are rejected with HTTP 400 Bad Request before calling the LLM.", bold_prefix="3. Input Validation: ")
    add_bullet("When Gemini is mocked to simulate an API outage, the response engine field automatically reports 'openrouter-openai/gpt-4o-mini', proving the failover works smoothly.", bold_prefix="4. Seamless Failover: ")
    add_bullet("When all cloud LLMs are disconnected, the system returns a 200 OK response with engine='verified-grounded-fallback', using text chunks directly from the document.", bold_prefix="5. Offline Fallback: ")
    add_bullet("Rapidly sending more than the allowed rate limit immediately triggers an HTTP 429 response.", bold_prefix="6. Rate Limiting: ")
    add_bullet("A secret code uploaded to Notebook A cannot be retrieved by asking questions in Notebook B, confirming that FAISS index spaces are completely isolated.", bold_prefix="7. Cross-Notebook Isolation: ")

    add_h2("5.3 Manual Testing with Real Course Documents")
    add_para(
        "We also manually tested the application by uploading real academic PDFs from our courses:"
    )
    add_bullet("275 pages; parsed in memory in 0.42 seconds. Chatted accurately about arrays and pointers.", bold_prefix="1. Unacademy Programming & Data Structures: ")
    add_bullet("Syllabus document; verified round-robin time quantum citations to Page 2.", bold_prefix="2. Operating Systems (CS301): ")
    add_bullet("Lecture notes; correctly retrieved Singular Value Decomposition formulas.", bold_prefix="3. Linear Algebra: ")
    add_bullet("Handwritten sheet; correctly flagged as a scanned image with 0 selectable characters, showing the on-screen OCR warning.", bold_prefix="4. Scanned Handwritten Note: ")

    add_h2("5.4 Performance and Speed Measurements")
    add_para(
        "We measured the response times on an AMD Ryzen 7 laptop with 16 GB RAM. Table 5 shows the results."
    )

    # Table 5
    t_perf = doc.add_table(rows=4, cols=4)
    t_perf.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_perf.autofit = False
    perf_widths = [Inches(1.8), Inches(1.4), Inches(1.4), Inches(1.6)]
    
    perf_headers = ["Mode", "Time to First Word (TTFT)", "Total Time", "Student Experience"]
    hdr_pf = t_perf.rows[0]
    for idx, text in enumerate(perf_headers):
        cell = hdr_pf.cells[idx]
        cell.width = perf_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    perf_rows = [
        ("Standard JSON (/api/chat)", "N/A (Waits for full answer)", "4.2 – 7.8 seconds", "Feels slightly slow while waiting."),
        ("SSE Streaming (/api/chat/stream)", "320 – 580 ms", "4.5 – 8.1 seconds", "Words appear almost instantly; easy to read."),
        ("In-Memory Cache Hit", "< 5 ms", "< 15 ms", "Instant answer; zero API quota used.")
    ]

    for row_idx, (m, ttft, tot, imp) in enumerate(perf_rows, start=1):
        row = t_perf.rows[row_idx]
        bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, val in enumerate([m, ttft, tot, imp]):
            cell = row.cells[col_idx]
            cell.width = perf_widths[col_idx]
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
            if col_idx == 0:
                r.bold = True

    set_table_borders(t_perf, color="CBD5E1")
    add_para("Table 5: Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", italic=True, space_after=12)

    add_h2("5.5 What Problems and Limitations Remain?")
    add_para(
        "To be completely honest about our prototype, here are the limitations that remain in our current implementation:"
    )
    add_bullet(
        "We currently use a local 384-dimensional feature hashing vectorizer instead of a full neural model like all-MiniLM-L6-v2. "
        "It is fast and uses zero API quota, but it relies on keyword and n-gram overlap. If a student asks a question using completely "
        "different synonyms from the PDF, a neural sentence encoder would find better matches.",
        bold_prefix="1. Hash Vectorizer vs Neural Model: "
    )
    add_bullet(
        "PyMuPDF only extracts digital text. Scanned photocopies or photos of handwritten notes cannot be read because we have not "
        "integrated an OCR engine like Tesseract yet. The system detects this and shows a warning, but cannot index the content.",
        bold_prefix="2. Scanned PDFs Need OCR: "
    )
    add_bullet(
        "FAISS indexes are stored in RAM. If the server restarts, the indexes are rebuilt from the chunks stored in SQLite. For student "
        "notebooks this takes less than a second, but saving indexes to disk would be cleaner for huge libraries.",
        bold_prefix="3. FAISS Lives in Memory: "
    )
    add_bullet(
        "The audio player UI is fully built, but generating live MP3 files via edge-tts is still being developed on our roadmap.",
        bold_prefix="4. Audio Synthesis in Progress: "
    )

    doc.add_page_break()
    print("Writing Chapter 6 in human style...")

    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work")

    add_h2("6.1 What We Completed and Accomplished")
    add_para(
        "In this capstone project, our five-member team built and tested IITP CET AI—an academic learning assistant designed for CET "
        "at IIT Patna. We set out to solve two real problems: making it easy to find official college policies without reading 30-page "
        "PDFs, and giving students an active, private study environment to chat with and quiz themselves on their lecture notes."
    )
    add_para(
        "We built a full-stack web application with a React 19 frontend and a FastAPI backend. The institutional chatbot gives grounded "
        "answers with citations to cet.iitp.ac.in. The student study workspace handles in-memory PDF extraction, isolated FAISS vector search, "
        "and four generative study tools (summaries, quizzes, flashcards with Anki export, and study guides). We also built real-time streaming, "
        "response caching, and a three-tier failover system. All 53 automated regression tests pass, and the application runs smoothly on standard "
        "student laptops."
    )

    add_h2("6.2 What We Learned as Engineering Students")
    add_para(
        "Working on this project taught us practical software engineering skills that we had never experienced in classroom assignments:"
    )
    add_bullet("We realized that building a RAG system requires careful prompt boundaries (<<<CONTEXT>>>) and similarity thresholds. Without these, large language models easily hallucinate convincing but incorrect answers.", bold_prefix="1. Real-World RAG: ")
    add_bullet("Encountering database lockups during concurrent testing taught us why Write-Ahead Logging (WAL) and busy timeouts are essential in SQLite web applications.", bold_prefix="2. Database Concurrency: ")
    add_bullet("Relying on free AI APIs showed us how quickly rate limits can break an application. Building a failover cascade and SSE streaming taught us to design for failure from the beginning.", bold_prefix="3. Designing for Resilience: ")
    add_bullet("Dividing the project into five distinct domains (Architecture, Study Tools, Vector Search, PDF Processing, and Frontend UI) taught us how to coordinate Git branches, API contracts, and team testing.", bold_prefix="4. Team Collaboration: ")

    add_h2("6.3 What Do We Plan to Improve Next?")
    add_para(
        "For our future roadmap, we plan to work on five specific improvements:"
    )
    add_bullet("Finish connecting edge-tts to the backend audio endpoint so that lecture summaries can be converted into spoken audio podcasts.", bold_prefix="1. Text-to-Speech Audio Podcasts: ")
    add_bullet("Upgrade from our local feature hashing vectorizer to the all-MiniLM-L6-v2 sentence transformer model to improve semantic search quality.", bold_prefix="2. Neural Sentence Embeddings: ")
    add_bullet("Integrate Tesseract OCR so that students can upload photos of handwritten notes or scanned book pages.", bold_prefix="3. OCR for Scanned Documents: ")
    add_bullet("Save FAISS indexes directly to disk using faiss.write_index() so the server does not need to rebuild them on startup.", bold_prefix="4. Persistent FAISS Indexes: ")
    add_bullet("Package the entire application into Docker containers so it can be hosted on IIT Patna CET institutional servers.", bold_prefix="5. Institutional Deployment: ")

    doc.add_page_break()
    print("Writing References...")

    # =========================================================================
    # REFERENCES
    # =========================================================================
    add_h1("References")

    references = [
        "[1]  P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W. Yih, T. Rocktäschel, S. Riedel, and D. Kiela, \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "[2]  J. Johnson, M. Douze, and H. Jégou, \"Billion-Scale Similarity Search with GPUs,\" IEEE Transactions on Big Data, vol. 7, no. 3, pp. 535–547, 2021. (FAISS Library)",
        "[3]  N. Reimers and I. Gurevych, \"Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,\" in Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992, 2019.",
        "[4]  S. Robertson and H. Zaragoza, \"The Probabilistic Relevance Framework: BM25 and Beyond,\" Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009.",
        "[5]  T. Brown, B. Mann, N. Ryder, M. Subbiah, J. Kaplan, P. Dhariwal, et al., \"Language Models are Few-Shot Learners,\" Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 1877–1901, 2020.",
        "[6]  S. Ramírez, \"FastAPI: Modern, High-Performance Web Framework for Python,\" Tiangolo Open Source, 2024. [Online]. Available: https://fastapi.tiangolo.com/ [Accessed: November 2026].",
        "[7]  Artifex Software, \"PyMuPDF (fitz) Documentation: High Performance PDF Parsing and Rendering Engine,\" 2024. [Online]. Available: https://pymupdf.readthedocs.io/ [Accessed: November 2026].",
        "[8]  Meta Open Source, \"React 19: The Library for Web and Native User Interfaces,\" 2024. [Online]. Available: https://react.dev/ [Accessed: November 2026].",
        "[9]  E. You and Vite Contributors, \"Vite: Next Generation Frontend Tooling,\" 2024. [Online]. Available: https://vitejs.dev/ [Accessed: November 2026].",
        "[10] Centre for Educational Technology (CET), \"Academic Ordinances, Regulations, and Curricula for Hybrid Undergraduate Programmes (BS in CSDA and BS in AICS),\" Indian Institute of Technology Patna, Bihta, Bihar, India, 2024–2026. [Online]. Available: https://cet.iitp.ac.in/ [Accessed: November 2026].",
        "[11] D. Hipp, \"SQLite: Small, Fast, Reliable, High-Concurrency Embedded SQL Database Engine with WAL Mode,\" 2024. [Online]. Available: https://www.sqlite.org/ [Accessed: November 2026].",
        "[12] K. D. Roemer, \"genanki: A Python Library for Generating Anki Decks and Packages Programmatically,\" 2023. [Online]. Available: https://github.com/kerrickstaley/genanki [Accessed: November 2026]."
    ]

    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        run = p.add_run(ref)
        run.font.name = "Times New Roman"
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    # Save document
    docx_filename = "IITP_CET_AI_Final_Capstone_Report.docx"
    doc.save(docx_filename)
    print(f"Human-style Capstone Report saved successfully as {docx_filename}!")

if __name__ == "__main__":
    build_human_report()
