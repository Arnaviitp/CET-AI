# -*- coding: utf-8 -*-
"""
IITP CET AI — Final Capstone Report Builder
Indian Institute of Technology Patna (IIT Patna)
Centre for Educational Technology (CET)
Hybrid UG Programme in Computer Science & Data Analytics (CSDA)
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
from report_builder_core import create_report

def build_complete_report():
    print("Beginning generation of IITP CET AI Final Capstone Report...")
    doc, add_para, add_h1, add_h2, add_h3, add_bullet, add_figure_image = create_report()

    # =========================================================================
    # 1. COVER PAGE (Official Format)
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
    r_sub1 = p_sub.add_run("Capstone-II Project Report submitted\nby the students of\n")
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
    r_grp.font.color.rgb = RGBColor(0xB4, 0x53, 0x09) # Amber Accent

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
        "This project report represents the collective engineering efforts of Group No. 2 for the Capstone-II "
        "evaluation in the Hybrid Undergraduate Programme in Computer Science & Data Analytics (CSDA) at the "
        "Centre for Educational Technology (CET), Indian Institute of Technology Patna. All algorithms, "
        "architectural patterns, source code implementations, and experimental evaluations documented herein "
        "were constructed, debugged, and verified by the undersigned team members."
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
    # 3. SUMMARY OF THE PROJECT & MEMBER WORK ALLOCATION
    # =========================================================================
    add_h1("Summary of the Project", space_before=12, space_after=12)

    add_para(
        "IITP CET AI is an academic learning assistant and research copilot built specifically for the "
        "Centre for Educational Technology (CET) at the Indian Institute of Technology Patna. The system "
        "addresses two persistent challenges in modern hybrid higher education: first, the difficulty students "
        "and applicants experience when navigating dense, static policy PDFs hosted across the college portal "
        "(cet.iitp.ac.in); and second, the absence of active, AI-assisted study tools designed to work directly "
        "over personal course lecture notes without exposing student data to public ungrounded chatbots."
    )

    add_para(
        "To solve both problems within a single coherent application, we developed a full-stack platform "
        "comprising an institutional rules chatbot and a personal document study workspace. On one side, "
        "the institutional assistant allows students and applicants to ask natural-language questions regarding "
        "program eligibility (e.g. BS in CSDA, BS in AICS), evaluation schemes (75% mandatory attendance, 'XX' "
        "grade debarment criteria), and academic calendars. Every answer is grounded in verified public college "
        "records and returns clickable source citations with direct URLs to cet.iitp.ac.in. On the other side, "
        "the student study workspace provides isolated course notebooks where learners upload academic PDFs "
        "and immediately query them using Retrieval-Augmented Generation (RAG). Furthermore, students can "
        "generate comprehensive chapter summaries, 4-option diagnostic multiple-choice quizzes, active recall "
        "revision flashcards (with one-click Anki .apkg export), and modular syllabus study guides."
    )

    add_para(
        "The system is built with a modern Python FastAPI asynchronous backend and a React 19 single-page "
        "frontend. It operates serverless and in-process using an optimized SQLite database with Write-Ahead "
        "Logging (WAL) mode, runs local FAISS vector indexing with per-course isolation, and enforces a resilient "
        "three-tier LLM failover cascade (Google Gemini ↔ OpenRouter ↔ Deterministic Grounded Engine) to ensure "
        "uninterrupted operation even during network blackouts or quota exhaustion."
    )

    add_h2("Detailed Team Domain Division & Member Responsibilities", space_before=14, space_after=8)
    
    add_para(
        "The project was engineered collaboratively across five clearly demarcated technical domains, "
        "ensuring that backend architecture, AI intelligence, retrieval pipelines, data engineering, and "
        "user interface design progressed concurrently without workflow bottlenecks:"
    )

    # Member 1
    add_para(
        "Lead & Creator — Principal System Architect & Full-Stack Lead\n"
        "Domain 1: Core Architecture, AI Failover, Security, Database Management & Future Scope Audio Player",
        bold_prefix="1. Arnav Anand (Roll No. 2412RES34) — "
    )
    add_para(
        "I worked on building the overall project structure and handling its core backend architecture. My contributions "
        "include developing the central FastAPI gateway, implementing a multi-provider LLM failover system (Gemini ↔ "
        "OpenRouter ↔ Grounded Fallback), managing SQLite database concurrency using Write-Ahead Logging (WAL) mode with "
        "a 30-second busy timeout to eliminate database locking errors, and adding an in-memory sliding-window rate limiter "
        "of 60 requests per minute to protect AI quota against burst traffic. I also developed the institutional CET chatbot "
        "for the IIT Patna CET website (cet.iitp.ac.in), engineered real-time AI response streaming using Server-Sent Events "
        "(SSE), designed an in-memory TTL response cache with knowledge-base fingerprint invalidation, created the comprehensive "
        "automated testing suite, and worked on the foundational architecture for the future AI Audio Player feature."
    )

    # Member 2
    add_para(
        "Study Tools Developer\n"
        "Domain 2: GenAI Study Tools & Data Persistence (GenAI, ML & Database)",
        bold_prefix="2. Nashrah Aeman (Roll No. 2412RES82) — "
    )
    add_para(
        "I worked on developing the AI-powered study tools that help students prepare and revise their academic content. "
        "My contributions include an MCQ-based practice quiz generator with four options, validated correct-answer indices, "
        "and source page citations; an executive chapter summary generator supporting short, medium, and detailed modes with "
        "formula extraction; active recall revision flashcards; and syllabus-based modular study guides. I also worked on "
        "extracting structured JSON responses from large language models using regex-based parsing to prevent front-end crashes "
        "from markdown formatting fences, and managing the study_artifacts database table to persist generated study materials "
        "across user sessions without requiring repetitive LLM regeneration."
    )

    # Member 3
    add_para(
        "Vector Search Engineer\n"
        "Domain 3: RAG Pipeline & FAISS-Based Vector Search (ML, GenAI & RAG)",
        bold_prefix="3. Aryan Aman (Roll No. 2312RES171) — "
    )
    add_para(
        "I worked on the document retrieval system that allows students to ask questions based on their uploaded study materials. "
        "My contributions include implementing in-memory FAISS indexing using IndexFlatIP for exact cosine similarity calculation, "
        "generating 384-dimensional dense semantic embeddings with unit L2 normalization, and maintaining separate vector "
        "index spaces for individual notebooks to enforce strict cross-course data isolation. I also worked on connecting the "
        "retrieval pipeline with document-based conversational chat, passing top-4 retrieved passages inside defensive prompt "
        "boundaries (<<<CONTEXT>>>) so that answers remain relevant to the uploaded content and include page references such as [Page 1]."
    )

    # Member 4
    add_para(
        "Document Processing Engineer\n"
        "Domain 4: Document Ingestion, PDF Processing & Text Chunking (ML & Data Pipeline)",
        bold_prefix="4. Aman Anand (Roll No. 2412RES163) — "
    )
    add_para(
        "I worked on the document processing pipeline, which handles uploaded academic PDFs and prepares their content for "
        "further AI processing. My contributions include implementing fast in-memory PDF extraction using PyMuPDF (fitz) "
        "operating directly on byte streams without temporary disk files, cleaning academic text by repairing broken hyphenated "
        "line breaks (e.g. 'algo-\\nrithm' to 'algorithm'), removing unicode glitches, and detecting scanned PDFs using "
        "character-count checks to alert users when OCR is required. I also implemented sliding-window text chunking with "
        "overlapping segments to preserve semantic continuity across paragraph and sentence boundaries, and managed storing "
        "extracted pages and chunks into SQLite."
    )

    # Member 5
    add_para(
        "Frontend UI Developer\n"
        "Domain 5: Frontend Workspace & User Interface Development",
        bold_prefix="5. Junaid Ahmad Bhat (Roll No. 2412RES63) — "
    )
    add_para(
        "I worked on developing the frontend of the application using React 19 and Vite. My contributions include building "
        "the responsive dashboard, course notebook cards, program tag filtering pills, and the '+ New Notebook' creation modal. "
        "I also developed the three-panel study workspace layout separating document browsing, central AI conversational chat, "
        "and the study tools hub; implemented an in-browser academic text viewer with page navigation and citation highlighting; "
        "and integrated client-side state persistence using localStorage in storage.js so students retain their active workspaces "
        "across page refreshes."
    )

    doc.add_page_break()

    # =========================================================================
    # 4. TABLE OF CONTENTS, LIST OF FIGURES, LIST OF TABLES
    # =========================================================================
    add_h1("Table of Contents", space_before=12, space_after=12)

    toc_data = [
        ("Declaration", "ii"),
        ("Summary of the Project and Team Work Allocation", "iii"),
        ("List of Figures", "viii"),
        ("List of Tables", "viii"),
        ("Chapter 1: Introduction", "9"),
        ("    1.1 Institutional Context: CET at IIT Patna", "9"),
        ("    1.2 Academic Challenges Faced by Hybrid UG Students", "9"),
        ("    1.3 Project Motivation and Core Purpose", "10"),
        ("    1.4 Scope and Operational Boundaries", "10"),
        ("Chapter 2: Problem Statement and Project Objectives", "12"),
        ("    2.1 Identified Gaps in the Current CET Setup", "12"),
        ("    2.2 Architectural Comparison: Static CMS vs. IITP CET AI", "12"),
        ("    2.3 Specific Project Objectives", "13"),
        ("Chapter 3: System Architecture and Design", "14"),
        ("    3.1 High-Level Four-Tier Architecture", "14"),
        ("    3.2 Technology Stack Selection and Rationale", "14"),
        ("    3.3 SQLite Database Schema and Concurrency Management", "15"),
        ("    3.4 End-to-End System Workflows", "16"),
        ("    3.5 Multi-Provider LLM Failover Strategy", "17"),
        ("    3.6 Real-Time Response Streaming and Bounded In-Memory Caching", "18"),
        ("Chapter 4: Implementation", "19"),
        ("    4.1 Backend Implementation Details", "19"),
        ("        4.1.1 Application Entry Point and Lifespan Architecture", "19"),
        ("        4.1.2 Institutional Chatbot and Lexical Retriever", "19"),
        ("        4.1.3 In-Memory Document Ingestion and Text Cleaner", "19"),
        ("        4.1.4 Vector Store and Embedding Service", "20"),
        ("        4.1.5 Generative AI Study Studio Tools Engine", "20"),
        ("        4.1.6 Traffic Security and Rate Limiting Middleware", "21"),
        ("        4.1.7 Server-Sent Events Streaming and Response Cache", "21"),
        ("        4.1.8 Anki Flashcard Exporter Service", "21"),
        ("    4.2 Frontend Implementation Details", "21"),
        ("        4.2.1 React 19 State Management and Routing", "21"),
        ("        4.2.2 Dashboard View and Notebook Creation Modal", "22"),
        ("        4.2.3 Three-Pane Study Workspace", "23"),
        ("        4.2.4 In-Browser Document Viewer and Formatter", "24"),
        ("        4.2.5 Interactive Chat Panel and Streaming Hook", "24"),
        ("        4.2.6 Study Studio Hub and Interactive Quiz/Flashcards", "26"),
        ("        4.2.7 Audio Player UI and Future Scope Engine", "26"),
        ("        4.2.8 Unified API Client and Resilient Fallback", "27"),
        ("Chapter 5: Testing and Results", "28"),
        ("    5.1 Automated Regression Test Suite (53 Passing Tests)", "28"),
        ("    5.2 Key Verified System Behaviors", "28"),
        ("    5.3 Manual Verification and Document Processing Observations", "29"),
        ("    5.4 Performance and Benchmark Measurements", "30"),
        ("    5.5 Known Limitations and Technical Realities", "30"),
        ("Chapter 6: Conclusion and Future Work", "31"),
        ("    6.1 Project Conclusion and Engineering Summary", "31"),
        ("    6.2 Key Learnings and Pedagogical Value", "31"),
        ("    6.3 Future Work and Roadmap", "32"),
        ("References", "33")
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
        if title.startswith("Chapter") or title in ["Declaration", "Summary of the Project & Team Work Allocation", "References"]:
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

    # List of Figures & List of Tables
    add_h1("List of Figures", space_before=12, space_after=10)
    fig_list = [
        ("Figure 1", "IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips", "11"),
        ("Figure 2", "Student Scholar Dashboard Showing Active Course Notebooks and Program Tags", "22"),
        ("Figure 3", "Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition", "23"),
        ("Figure 4", "Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub", "24"),
        ("Figure 5", "Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations", "25"),
        ("Figure 6", "Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations", "25"),
        ("Figure 7", "Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide", "26"),
        ("Figure 8", "AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture", "27")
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
        ("Table 1", "Comparison between Existing Joomla CET Website and IITP CET AI Platform", "13"),
        ("Table 2", "Full-Stack Technology Stack, Dependencies, and Architectural Rationale", "15"),
        ("Table 3", "SQLite Relational Database Schema Design and Key Constraints", "16"),
        ("Table 4", "Automated Regression Test Suite Summary (53 Tests across 6 Modules)", "28"),
        ("Table 5", "Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", "30")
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

    print("Front matter generated. Building Chapter 1: Introduction...")

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_h1("Chapter 1: Introduction")

    add_h2("1.1 Institutional Context: Centre for Educational Technology at IIT Patna")
    add_para(
        "The Centre for Educational Technology (CET) at the Indian Institute of Technology Patna (IIT Patna) "
        "was established to pioneer modern digital pedagogy, distance higher education, and advanced learning "
        "methodologies. As higher education in India evolves in alignment with the National Education Policy "
        "(NEP 2020), premier institutions have expanded their reach through innovative hybrid and online "
        "undergraduate degree programs. At IIT Patna, CET administers prestigious hybrid programs including the "
        "Bachelor of Science (Honours) in Computer Science and Data Analytics (BS in CSDA) and the Bachelor of "
        "Science in Artificial Intelligence and Cyber Security (BS in AICS). These multidisciplinary curricula "
        "combine rigorous mathematical foundations with practical, industry-aligned computational skills."
    )
    add_para(
        "Unlike conventional on-campus programs where physical peer study groups, departmental bulletin boards, "
        "and direct faculty office hours are immediately accessible, hybrid learners interact with their "
        "academic institution primarily through digital web interfaces. The official portal of the Centre for "
        "Educational Technology (cet.iitp.ac.in) serves as the administrative hub, hosting program announcements, "
        "detailed curriculum brochures, grading rubrics, admission criteria, and academic calendars."
    )

    add_h2("1.2 Academic Challenges Faced by Hybrid UG Students")
    add_para(
        "While the CET portal contains a vast repository of official information, its static architecture creates "
        "noticeable operational friction for enrolled students and prospective applicants. Through direct interviews "
        "with our peers and our own lived experience as third-year CSDA undergraduates, our team identified two "
        "major categories of challenges:"
    )
    add_bullet(
        "Prospective applicants and current undergraduates frequently seek answers to specific, critical policy "
        "questions—such as minimum CPI thresholds for continuation, the 75% mandatory class attendance rule, course "
        "debarment conditions resulting in 'XX' grades, and NEP 2020 multiple entry/exit certificate criteria. "
        "Because this information is locked inside extensive multi-page PDF documents and Joomla HTML tables, "
        "students must manually locate, download, and skim through dozens of pages to find a single regulatory rule. "
        "There is no natural-language query interface capable of providing immediate, verifiable answers.",
        bold_prefix="Information Dispersion & Navigation Friction: "
    )
    add_bullet(
        "Once enrolled students download their course lecture slides, textbook handouts, and syllabus documents, "
        "they lack an integrated environment to actively study and test themselves on the material. Modern cognitive "
        "science has demonstrated that passive rereading of static PDFs yields poor long-term retention compared to "
        "active recall and spaced repetition. However, creating practice quizzes, flashcards, and chapter summaries "
        "manually is exceptionally time-consuming.",
        bold_prefix="Lack of Active Document Revision Tools: "
    )
    add_bullet(
        "While commercial AI chatbots exist, pasting academic course handouts into public platforms presents serious "
        "drawbacks: generic LLMs frequently hallucinate concepts not present in the course syllabus, provide answers "
        "without verifiable page citations, and lack course-specific context isolation. Furthermore, free-tier cloud "
        "APIs enforce aggressive rate limits that break student study sessions.",
        bold_prefix="Hallucination & Lack of Verifiable Citations in Generic LLMs: "
    )

    add_h2("1.3 Project Motivation and Core Purpose")
    add_para(
        "Motivated by these operational realities, our group set out to build IITP CET AI—an open, reproducible, "
        "and academically grounded web platform tailored specifically for IIT Patna CET students. Our goal was not "
        "to construct a generic wrapper around an AI API, but rather to engineer a comprehensive academic companion "
        "that bridges administrative clarity with active cognitive study aids."
    )
    add_para(
        "The application provides two complementary systems within a single interface:"
    )
    add_bullet(
        "A grounded institutional advisory agent that answers regulatory, admissions, and grading questions "
        "using strictly verified public documents from cet.iitp.ac.in. Every answer is accompanied by verifiable "
        "source links and official disclaimers, while off-topic or unindexed questions are politely deflected.",
        bold_prefix="1. The Institutional CET Assistant: "
    )
    add_bullet(
        "A private, notebook-centric workspace where students upload course PDFs, ask natural-language questions "
        "grounded in the document via Retrieval-Augmented Generation (RAG), and instantly generate structured study "
        "artifacts including executive summaries, multiple-choice quizzes, flashcards with Anki export, and modular "
        "study guides.",
        bold_prefix="2. The Academic Study Workspace: "
    )

    add_h2("1.4 Scope and Operational Boundaries")
    add_para(
        "To ensure that our capstone project remains practical, robust, and immediately reproducible on standard student "
        "hardware, we established clear architectural boundaries. IITP CET AI is designed as a standalone academic prototype. "
        "It does not modify, crawl, or interfere with any live production server or database at IIT Patna. All institutional "
        "knowledge is derived from pre-indexed, verified public brochures. The entire system runs locally on standard student "
        "laptops using Python and Node.js—requiring zero Docker configuration, zero external database setup, and zero paid cloud "
        "subscriptions. When cloud LLM keys are unavailable, the platform transparently executes deterministic grounded fallbacks "
        "so that students are never left stranded by server crashes."
    )

    # Insert Figure 1
    add_figure_image(
        img_path="report_images/fig1_landing_page.png",
        fig_num="1",
        caption_text="IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips",
        description_text="The landing page introduces students to the platform with official IIT Patna Navy (#002147) "
                         "and Gold (#D4AF37) visual styling. Quick-query chips provide one-click shortcuts to common "
                         "institutional topics like CSDA admission eligibility, the 75% attendance policy, and study tools."
    )

    doc.add_page_break()
    print("Building Chapter 2: Problem Statement and Project Objectives...")

    # =========================================================================
    # CHAPTER 2: PROBLEM STATEMENT AND OBJECTIVES
    # =========================================================================
    add_h1("Chapter 2: Problem Statement and Project Objectives")

    add_h2("2.1 Identified Gaps in the Current CET Setup")
    add_para(
        "The current digital infrastructure supporting the Centre for Educational Technology at IIT Patna relies on a "
        "traditional Joomla content management system. While Joomla successfully serves static web pages and file "
        "downloads, it was not engineered for conversational information discovery or dynamic student interaction. "
        "Through our systematic analysis, we identified three core structural limitations:"
    )
    add_bullet(
        "Prospective applicants and newly admitted students must download multi-page PDF documents (such as program brochures "
        "and ordinance circulars) to resolve routine questions regarding admission criteria, eligibility relaxations, and "
        "continuation CGPA thresholds. In a mobile-first digital era, manual searching through 30-page documents leads to "
        "student frustration and repeated administrative inquiries via email.",
        bold_prefix="1. Unstructured Policy Discovery: "
    )
    add_bullet(
        "Once a course syllabus or lecture note PDF is downloaded, the learning process becomes entirely passive. Students "
        "must independently draft revision summaries, create test questions, and extract mathematical formulas. The "
        "institutional website offers no interactive mechanism to engage with academic materials.",
        bold_prefix="2. Disconnected Study Workflow: "
    )
    add_bullet(
        "Commercial generative AI tools (such as public web chatbots) are susceptible to 'hallucinations'—generating plausible-sounding "
        "but completely fabricated regulations, fee structures, or syllabus contents. Students relying on such tools risk "
        "misinformation regarding critical academic deadlines and grading criteria. A specialized system must enforce strict "
        "retrieval boundaries and transparently cite verified official sources.",
        bold_prefix="3. AI Hallucination & Lack of Attribution: "
    )

    add_h2("2.2 Architectural Comparison: Static CMS vs. IITP CET AI")
    add_para(
        "To clearly articulate the pedagogical and engineering transition delivered by our project, Table 1 contrasts the "
        "existing institutional web setup against the capabilities of IITP CET AI."
    )

    # Table 1: Comparison
    t_comp = doc.add_table(rows=7, cols=3)
    t_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_comp.autofit = False
    comp_widths = [Inches(1.5), Inches(2.3), Inches(2.4)]
    
    comp_headers = ["Functional Dimension", "Existing CET Portal (cet.iitp.ac.in)", "IITP CET AI (Our Capstone Platform)"]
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
        ("Platform Architecture", "Joomla CMS (PHP / MySQL) serving static web pages.", "Modern decoupled SPA (React 19 + Vite) with async Python FastAPI gateway."),
        ("User Interaction", "One-way static text reading and manual PDF downloads.", "Two-way interactive AI conversational assistant with streaming responses."),
        ("Document Handling", "Static hyperlink download links to external storage.", "In-browser academic text viewer with page navigation and term highlighting."),
        ("Information Retrieval", "Keyword-based search or manual browsing through PDF files.", "FAISS vector search (cosine similarity) and lexical token coverage with citations."),
        ("Academic Study Tools", "None (relies entirely on external third-party software).", "GenAI Study Studio: Summaries, 4-option MCQs, Flashcards, and Study Guides."),
        ("Availability & Reliability", "Manual office inquiry; unguided web navigation.", "24/7 automated assistant with 3-tier LLM failover and deterministic offline fallback.")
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

    add_h2("2.3 Specific Project Objectives")
    add_para(
        "To address these challenges directly through our engineering implementation, we formulated seven concrete, "
        "measurable objectives:"
    )
    add_bullet(
        "Develop an institutional chatbot that answers queries using strictly verified, pre-indexed public records "
        "from cet.iitp.ac.in. The bot must attach clickable source citations ([Document Title](URL)) to every response and "
        "confidently deflect off-topic or unindexed questions without guessing.",
        bold_prefix="Objective 1 (Verifiable Institutional Advisory): "
    )
    add_bullet(
        "Implement an in-memory PDF extraction and cleaning engine using PyMuPDF (fitz) that strips PDF formatting "
        "artifacts, fixes hyphenated split words, detects scanned image PDFs, and constructs overlapping text chunks.",
        bold_prefix="Objective 2 (High-Speed Document Ingestion): "
    )
    add_bullet(
        "Construct an in-memory vector store using Facebook AI Similarity Search (FAISS IndexFlatIP) to index document "
        "chunks as 384-dimensional dense vectors with unit L2 normalization, enforcing strict per-notebook isolation.",
        bold_prefix="Objective 3 (Isolated Semantic Vector Search): "
    )
    add_bullet(
        "Build four Generative AI study tool engines: an executive summary generator with formula extraction, an active "
        "recall practice quiz generator producing 4-option MCQs with explanations, an interactive flashcard generator, "
        "and a structured syllabus study guide.",
        bold_prefix="Objective 4 (Active Recall Study Tools): "
    )
    add_bullet(
        "Implement a resilient multi-provider LLM failover architecture (Google Gemini ↔ OpenRouter ↔ Grounded Fallback) "
        "to guarantee that rate limits (HTTP 429) or network outages never result in user-facing error screens.",
        bold_prefix="Objective 5 (Zero-Downtime Multi-Provider Failover): "
    )
    add_bullet(
        "Design a responsive React 19 single-page application using official IIT Patna visual tokens (Navy #002147 and "
        "Gold #D4AF37) featuring a notebook dashboard, creation modal, and three-panel study workspace.",
        bold_prefix="Objective 6 (Institutional UI & Workspace): "
    )
    add_bullet(
        "Incorporate advanced production-grade enhancements: real-time Server-Sent Events (SSE) streaming, in-memory "
        "bounded TTL response caching, and binary Anki flashcard deck export (.apkg) for spaced repetition.",
        bold_prefix="Objective 7 (Advanced UX Enhancements): "
    )

    doc.add_page_break()
    print("Building Chapter 3: System Architecture and Design...")

    # =========================================================================
    # CHAPTER 3: SYSTEM ARCHITECTURE AND DESIGN
    # =========================================================================
    add_h1("Chapter 3: System Architecture and Design")

    add_h2("3.1 High-Level Four-Tier Architecture")
    add_para(
        "To ensure modularity, loose coupling, and clear separation of concerns, IITP CET AI is organized into a four-tier "
        "architecture. The client application and backend gateway run as independent decoupled services. During local development, "
        "the React/Vite development server runs on port 5173, while the FastAPI gateway runs on port 8000. Vite's built-in "
        "proxy transparently forwards /api/... requests to the FastAPI backend, eliminating Cross-Origin Resource Sharing "
        "(CORS) overhead in production builds."
    )
    add_bullet(
        "Built using React 19, Vite, Lucide React icons, and modern vanilla CSS with custom design tokens. "
        "It handles client-side routing, optimistic UI updates, streaming SSE event parsing, and localStorage synchronization.",
        bold_prefix="1. Client Presentation Tier: "
    )
    add_bullet(
        "Built with Python 3.13 and FastAPI. It exposes RESTful JSON endpoints and SSE event streams, validates payloads "
        "using Pydantic v2 schemas, manages SQLite transactions in WAL mode, and enforces a 60 req/min sliding-window rate limit.",
        bold_prefix="2. API Gateway & Security Tier: "
    )
    add_bullet(
        "Handles PDF validation, byte-stream text extraction using PyMuPDF (fitz), academic text cleaning, sliding-window "
        "chunk segmentation, deterministic 384-dimensional feature hashing, and FAISS in-memory vector indexing.",
        bold_prefix="3. Document & Vector Processing Tier: "
    )
    add_bullet(
        "Coordinates multi-provider LLM synthesis via Google Gemini (gemini-3.5-flash-lite) and OpenRouter (gpt-4o-mini), "
        "bounded in-memory TTL caching, defensive prompt boundary injection, and deterministic grounded fallbacks.",
        bold_prefix="4. Intelligence & GenAI Tier: "
    )

    add_h2("3.2 Technology Stack Selection and Rationale")
    add_para(
        "Every technology chosen for the IITP CET AI stack was selected based on rigorous engineering evaluation of speed, "
        "maintainability, zero external infrastructure cost, and reproducibility on student hardware. Table 2 details the "
        "complete stack."
    )

    # Table 2: Tech Stack
    t_stack = doc.add_table(rows=13, cols=3)
    t_stack.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_stack.autofit = False
    stack_widths = [Inches(1.8), Inches(1.8), Inches(2.6)]
    
    stack_headers = ["Layer / Subsystem", "Selected Technology", "Engineering Purpose & Rationale"]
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
        ("Frontend Framework", "React 19.2 + Vite 8.3", "Modern concurrent rendering, instant Hot Module Replacement (HMR), lightweight build."),
        ("Frontend Styling", "Vanilla CSS + Tokens", "Zero-runtime CSS custom properties implementing IIT Patna Navy (#002147) and Gold (#D4AF37)."),
        ("Icons & Typography", "Lucide React 1.57", "Clean, accessible SVG iconography maintaining consistent visual language."),
        ("Backend Framework", "Python 3.13 + FastAPI 0.115+", "Asynchronous execution, native OpenAPI documentation, high-throughput ASGI performance."),
        ("Data Validation", "Pydantic v2", "Strict schema validation and serialization for all incoming requests and outgoing responses."),
        ("Database Engine", "SQLite 3 (WAL Mode)", "In-process serverless SQL storage with Write-Ahead Logging for high concurrency."),
        ("PDF Extraction", "PyMuPDF (fitz) 1.25+", "Fastest C-based in-memory PDF parsing (<0.15s for 200 pages) directly from byte streams."),
        ("Vector Search", "FAISS IndexFlatIP", "Exact cosine similarity search over unit-normalized dense vectors in <10ms."),
        ("Embedding Service", "384-Dim Local Vectorizer", "Deterministic TF-IDF n-gram subword feature hashing vectorizer preserving 100% of LLM quota."),
        ("Primary GenAI", "Google Gemini (flash-lite)", "High-speed, low-latency reasoning and structured JSON synthesis for chat and study tools."),
        ("Secondary LLM", "OpenRouter (gpt-4o-mini)", "Transparent secondary fallback provider to prevent user disruption upon Gemini quota limits."),
        ("Testing Harness", "pytest 9.0 + TestClient", "Comprehensive 53-test automated regression suite verifying all endpoints and failover paths.")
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

    add_h2("3.3 SQLite Database Schema and Concurrency Management")
    add_para(
        "A critical engineering decision made during backend architecture development was selecting SQLite as our primary "
        "storage engine. SQLite is serverless, requires zero configuration or credentials, and runs entirely in-process within "
        "the FastAPI application. This makes the codebase effortlessly portable across Windows, macOS, and Linux student machines."
    )
    add_para(
        "During early testing, concurrent read and write operations (such as generating study tools while simultaneously "
        "logging chat messages) triggered intermittent 'sqlite3.OperationalError: database is locked' failures. Lead Architect "
        "Arnav Anand resolved this by configuring SQLite into Write-Ahead Logging (WAL) mode and configuring connection pragmas:"
    )
    
    add_code_block(doc, 
        "conn.execute('PRAGMA journal_mode = WAL;')\n"
        "conn.execute('PRAGMA synchronous = NORMAL;')\n"
        "conn.execute('PRAGMA busy_timeout = 30000;')"
    )

    add_para(
        "Under WAL mode, readers do not block writers, and writers do not block readers. The 30,000-millisecond busy timeout "
        "ensures that if a lock is briefly held during a write transaction, incoming requests pause and retry automatically "
        "rather than throwing an immediate locking exception. The database (cet_ai.db) consists of six core relational "
        "tables and one session management table, detailed in Table 3."
    )

    # Table 3: DB Schema
    t_db = doc.add_table(rows=8, cols=3)
    t_db.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_db.autofit = False
    db_widths = [Inches(1.8), Inches(2.2), Inches(2.2)]
    
    db_headers = ["Table Name", "Primary Columns & Types", "Relational Role & Indexing"]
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
        ("notebooks", "id (TEXT PK), title (TEXT), description (TEXT), program_tag (TEXT), created_at (TIMESTAMP)", "Represents isolated student course workspaces. Filtered by program tag."),
        ("documents", "id (TEXT PK), notebook_id (TEXT FK), title, filename, page_count, char_count, is_scanned", "Tracks uploaded PDFs. Indexed on notebook_id for rapid course listing."),
        ("document_pages", "id (TEXT PK), document_id (TEXT FK), page_number (INT), title (TEXT), content (TEXT)", "Stores full extracted text per page. Powers in-browser document reader."),
        ("document_chunks", "id (TEXT PK), notebook_id (TEXT FK), document_id (TEXT FK), page_number, chunk_index, text", "Stores 600-char overlapping text segments for FAISS index re-hydration."),
        ("chat_sessions", "id (TEXT PK), notebook_id (TEXT NULL), document_id (TEXT NULL), created_at", "Groups conversational turns. Supports both institutional and notebook chats."),
        ("chat_messages", "id (TEXT PK), session_id (TEXT FK), sender, content, citations (JSON), verified, engine", "Audit trail of student queries and AI answers with citation payloads."),
        ("study_artifacts", "id (TEXT PK), notebook_id (TEXT FK), document_id (TEXT FK), artifact_type, data (JSON)", "Caches generated summaries, quizzes, flashcards, and study guides.")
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

    add_h2("3.4 End-to-End System Workflows")
    add_para(
        "To provide a clear understanding of how the system functions during student usage, we describe the three primary "
        "operational workflows:"
    )

    add_h3("Workflow A: Institutional Regulatory Q&A")
    add_para(
        "When an applicant or student visits the Institutional Assistant view and types a question (e.g. 'What is the attendance "
        "rule at IIT Patna?'), the following pipeline executes:"
    )
    add_bullet(
        "The request reaches POST /api/chat. The rate limiter confirms that the client IP has not exceeded 60 requests in the "
        "last 60 seconds. Input validation rejects empty strings, whitespace, or queries exceeding 1,000 characters.",
        bold_prefix="1. Validation & Rate Check: "
    )
    add_bullet(
        "The lexical retriever tokenizes the query, strips stop words, and evaluates token coverage against pre-indexed public "
        "CET documents in cet_knowledge.json. Chunks receive frequency scores with title bonuses (+2x) and exact phrase matches "
        "(+10). The top-4 scoring passages above the threshold are assembled as context.",
        bold_prefix="2. Lexical Context Retrieval: "
    )
    add_bullet(
        "The retrieved passages are injected into a prompt with defensive boundaries instructing the LLM to answer using only "
        "the provided facts. The LLM generates the response with markdown citation links (e.g. [Academic Regulations](https://cet.iitp.ac.in/rules)). "
        "The conversation turn is logged to SQLite, and the JSON response is returned to the client.",
        bold_prefix="3. Grounded Synthesis & Logging: "
    )

    add_h3("Workflow B: Document Ingestion and Notebook RAG Chat")
    add_para(
        "When an enrolled student uploads a course textbook chapter or syllabus PDF into an isolated notebook:"
    )
    add_bullet(
        "The PDF bytes are validated for standard magic bytes (%PDF-), 50 MB size limits, and password encryption. "
        "PyMuPDF (fitz) opens the document stream in RAM and extracts text page-by-page. Text goes through academic normalization, "
        "repairing split hyphenated words (e.g. 'algo-\\nrithm' -> 'algorithm') and non-standard bullet characters. "
        "If total extracted text is under 50 characters, the document is flagged as scanned.",
        bold_prefix="1. Validation & Normalization: "
    )
    add_bullet(
        "A sliding-window chunker divides the text into 600-character segments with 120 characters of overlap, snapping "
        "boundaries to sentence periods or paragraph breaks. The 120-character overlap guarantees that formulas and definitions "
        "spanning across chunk boundaries are never truncated.",
        bold_prefix="2. Sliding-Window Chunking: "
    )
    add_bullet(
        "Each chunk is converted into a 384-dimensional dense float32 vector by the embedding service and added to the notebook's "
        "in-memory FAISS IndexFlatIP. Pages and chunks are saved to SQLite.",
        bold_prefix="3. FAISS Indexing & Persistence: "
    )
    add_bullet(
        "When the student asks a question about the document, the query is embedded and searched against the notebook's FAISS index "
        "using cosine similarity. The top-4 chunks above threshold (0.22) are passed to the LLM inside <<<CONTEXT>>> tags. "
        "The AI generates an answer citing exact page numbers (e.g. [Unacademy-Programming.pdf, Page 1]), which render as clickable "
        "chips in the UI that highlight the corresponding page in the document viewer.",
        bold_prefix="4. Grounded Copilot Answer: "
    )

    add_h3("Workflow C: Study Artifact Generation and Persistence")
    add_para(
        "When the student clicks 'Generate Quiz', 'Summary', 'Flashcards', or 'Study Guide' in the Study Studio:"
    )
    add_bullet(
        "The backend queries SQLite for the document's extracted page text, formatting up to 14,000 characters into an academic "
        "context block with page labels.",
        bold_prefix="1. Text Aggregation: "
    )
    add_bullet(
        "The study tools service constructs a specialized prompt containing strict JSON schema instructions (e.g., requesting 4 distinct "
        "options, correct_index, explanation, and page citations for quizzes).",
        bold_prefix="2. Structured Prompting: "
    )
    add_bullet(
        "The LLM response is processed by extract_and_parse_json(), which uses regular expressions to strip out conversational markdown "
        "code fences. The validated structured JSON is saved into the study_artifacts table so that future visits load instantaneously.",
        bold_prefix="3. Regex Parsing & DB Cache: "
    )

    add_h2("3.5 Multi-Provider LLM Failover Strategy")
    add_para(
        "A recurring problem when developing academic AI prototypes is reliance on a single third-party API provider. "
        "Free-tier API quotas (such as Google Gemini's 15 requests-per-minute limit) are easily exhausted during classroom demonstrations "
        "or viva examinations. To guarantee 100% operational uptime, Lead Architect Arnav Anand designed a resilient three-tier "
        "failover cascade:"
    )
    add_bullet(
        "The system first dispatches requests to Google Gemini (gemini-3.5-flash-lite) via the google-generativeai Python SDK. "
        "Calls run in a thread pool with a strict 12-second timeout.",
        bold_prefix="Tier 1 — Primary Provider (Google Gemini): "
    )
    add_bullet(
        "If Gemini returns an HTTP 429 quota exhaustion error, an HTTP 503 service unavailable, or times out, the exception is "
        "caught transparently. The request is immediately reformatted and dispatched to OpenRouter (openai/gpt-4o-mini) via REST API. "
        "The switch occurs in under 800 milliseconds without any error notice exposed to the user.",
        bold_prefix="Tier 2 — Secondary Provider (OpenRouter): "
    )
    add_bullet(
        "If the host laptop has no internet connection or both external providers fail simultaneously, the system activates a deterministic "
        "grounded extraction fallback. This engine constructs a structured answer directly from the top-scoring retrieved text chunks. "
        "While less stylistically conversational than an LLM, it guarantees that genuine, page-accurate academic text is returned. "
        "The user never encounters an HTTP 500 error screen.",
        bold_prefix="Tier 3 — Deterministic Grounded Fallback: "
    )

    add_h2("3.6 Real-Time Response Streaming and Bounded In-Memory Caching")
    add_para(
        "To upgrade the platform from an initial mid-semester prototype to a responsive, production-ready assistant, we engineered "
        "two major full-stack capabilities:"
    )
    add_bullet(
        "In standard HTTP request-response cycles, students must wait 4 to 10 seconds while the LLM generates a 300-word answer. "
        "We implemented Server-Sent Events (SSE) via POST /api/chat/stream and POST /api/notebooks/{id}/chat/stream. Tokens are yielded "
        "asynchronously over an HTTP streaming connection using an asyncio.Queue bridge. The student sees the first tokens within "
        "300–600 milliseconds, mirroring modern production interfaces like ChatGPT.",
        bold_prefix="1. Server-Sent Events (SSE) Streaming: "
    )
    add_bullet(
        "Institutional regulations (such as attendance criteria, grading formulas, and admission eligibility) are frequently asked by "
        "multiple students. We implemented an in-memory TTL/LRU cache (ResponseCache) with a capacity of 200 items and a 10-minute "
        "expiration. To prevent stale responses when administrative documents are updated, the cache binds every entry to a SHA-256 "
        "fingerprint of cet_knowledge.json. If the knowledge base changes, the cache invalidates automatically.",
        bold_prefix="2. Bounded In-Memory TTL Cache: "
    )

    doc.add_page_break()
    print("Building Chapter 4: Implementation...")

    # =========================================================================
    # CHAPTER 4: IMPLEMENTATION
    # =========================================================================
    add_h1("Chapter 4: Implementation")

    add_h2("4.1 Backend Implementation Details")
    add_para(
        "The backend of IITP CET AI is organized into modular packages located under the backend/ directory, separating "
        "API routing, data models, middleware, and domain services."
    )

    add_h3("4.1.1 Application Entry Point & Lifespan Architecture (backend/main.py, config.py)")
    add_para(
        "The FastAPI application initializes inside main.py using an asynchronous lifespan context manager. During startup, "
        "the server calls init_db() to create SQLite tables, loads settings from .env via config.py, and pre-loads the "
        "institutional knowledge base into RAM. Middleware components are registered in strict order: CORS middleware "
        "(allowing localhost:5173 origins) followed by the custom RateLimiterMiddleware. Route handlers are mounted under /api "
        "across three routers: chat.router, knowledge.router, and notebooks.router."
    )

    add_h3("4.1.2 Institutional Chatbot & Lexical Retriever (routes/chat.py, services/retriever.py)")
    add_para(
        "The institutional chatbot handles administrative queries regarding IIT Patna CET. Unlike the notebook workspace, "
        "it operates without neural embeddings to conserve 100% of LLM quota for generative synthesis. Instead, retriever.py "
        "implements a high-precision lexical token coverage algorithm over cet_knowledge.json. Chunks are scored based on the "
        "formula:"
    )
    add_callout_box(doc, 
        "Score(chunk, query) = ∑ [ 1 + ln(TF(w)) ] · W_sec + Bonus_phrase\n"
        "Where W_sec = 2.0 if term w appears in section heading, and Bonus_phrase = 10.0 for exact multi-word match.",
        title="Lexical Scoring Formula (services/retriever.py)"
    )
    add_para(
        "Chunks scoring below 3.5 or matching fewer than two distinct query tokens are discarded. If no chunks pass the filter, "
        "the retriever flags has_sufficient_context = False, instructing the LLM to admit lack of information rather than hallucinating. "
        "Every response returned by /api/chat appends a standard institutional prototype disclaimer."
    )

    add_h3("4.1.3 In-Memory Document Ingestion & Text Cleaner (services/document_processor.py)")
    add_para(
        "Engineered by Aman Anand (Domain 4), document_processor.py processes student PDFs entirely in memory. It enforces a 50 MB "
        "file size limit, validates PDF magic bytes (%PDF-), and rejects password-encrypted documents. Extraction uses PyMuPDF (fitz) "
        "which parses raw byte streams in RAM without creating temporary disk files."
    )
    add_para(
        "Extracted text is processed by clean_academic_text(), which normalizes unicode whitespace (\u00a0, \u2002), repairs broken "
        "question mark apostrophes ('70?s' -> 70's), and re-stitches mid-sentence hyphenated breaks caused by fixed-width PDF columns. "
        "If total extracted text across all pages is under 50 characters, the document is flagged as is_scanned = True."
    )
    add_para(
        "Text is segmented using a sliding window into 600-character chunks with 120 characters of overlap. Snapping logic ensures "
        "that chunk cuts occur at sentence periods (. ) or newlines rather than slicing through mathematical formulas or words."
    )

    add_h3("4.1.4 Vector Store & Embedding Service (services/vector_store.py, embedding_service.py)")
    add_para(
        "Engineered by Aryan Aman (Domain 3), vector_store.py manages in-memory FAISS indices. A dedicated IndexFlatIP index is "
        "instantiated for each notebook ID, guaranteeing that documents from different courses (e.g. CS101 vs. Linear Algebra) "
        "never contaminate each other's search spaces. If the server restarts, indices are automatically rebuilt from the chunks "
        "persisted in SQLite."
    )
    add_para(
        "The embedding service (embedding_service.py) converts text into dense 384-dimensional float32 vectors. To eliminate API "
        "costs and quota limits during PDF indexing, we implemented a deterministic feature hashing vectorizer combining TF-IDF "
        "unigrams, bigram phrases (e.g. 'binary search', 'data structures'), and character 3-grams. All vectors are unit L2-normalized "
        "so that the inner product calculated by FAISS IndexFlatIP exactly equals cosine similarity:"
    )
    add_callout_box(doc,
        "cos(θ) = (u · v) / (||u|| · ||v||) = u · v   (since ||u|| = ||v|| = 1.0)\n"
        "Allows FAISS to evaluate cosine similarity via ultra-fast matrix multiplication without square roots.",
        title="Mathematical Equivalence in FAISS IndexFlatIP"
    )

    add_h3("4.1.5 Generative AI Study Studio Tools Engine (services/study_tools_service.py)")
    add_para(
        "Engineered by Nashrah Aeman (Domain 2), study_tools_service.py synthesizes four academic study artifacts from document "
        "text (up to 14,000 characters):"
    )
    add_bullet(
        "Generates an Executive Summary, Key Concepts with page references, Mathematical Formulas, and Exam Takeaways. "
        "Supports short (~150 words), medium (~300 words), and detailed (~700 words) modes.",
        bold_prefix="1. Document Summary: "
    )
    add_bullet(
        "Generates diagnostic multiple-choice questions, each containing four distinct options (A, B, C, D), a validated correct "
        "answer index (0–3), an explanation, and a source page citation. Duplicates are programmatically filtered.",
        bold_prefix="2. Practice Quiz: "
    )
    add_bullet(
        "Generates active recall question-answer pairs tagged with subject categories and source page references.",
        bold_prefix="3. Revision Flashcards: "
    )
    add_bullet(
        "Generates a modular exam preparation guide organized by syllabus units with competency checklists and weightages.",
        bold_prefix="4. Study Guide: "
    )
    add_para(
        "To prevent frontend parsing errors caused by conversational LLM outputs, Nashrah implemented extract_and_parse_json(). "
        "This function uses regular expressions to locate the outermost JSON bracket boundaries ({...} or [...]), strips markdown "
        "code fences (```json), fixes trailing commas, and returns validated Python dictionaries. Results are saved to SQLite "
        "study_artifacts."
    )

    add_h3("4.1.6 Traffic Security & Rate Limiting Middleware (middleware/rate_limiter.py)")
    add_para(
        "Engineered by Lead Architect Arnav Anand (Domain 1), RateLimiterMiddleware protects expensive generative AI endpoints "
        "against quota exhaustion. It maintains an in-memory dictionary mapping client IP addresses to request timestamps over a "
        "rolling 60-second sliding window. When a client exceeds 60 requests per minute, the middleware returns HTTP 429 Too Many "
        "Requests with a JSON error payload and Retry-After header. Crucially, lightweight read operations (such as page viewing, "
        "notebook listings, and health checks) bypass the rate limiter, keeping the user interface snappy."
    )

    add_h3("4.1.7 Server-Sent Events Streaming & Response Cache (services/llm_service.py, cache_service.py)")
    add_para(
        "Streaming is implemented in llm_service.py using an asynchronous generator bridge (_async_generator_from_sync) that executes "
        "synchronous provider streams inside a background worker thread, feeding tokens into an asyncio.Queue. The router yields "
        "structured SSE events:"
    )
    add_bullet("Carries incremental words synthesized by the LLM.", bold_prefix="event: token -> ")
    add_bullet("Delivers verified public or document citations.", bold_prefix="event: sources -> ")
    add_bullet("Signals graceful completion with session ID and verification status.", bold_prefix="event: done -> ")
    add_para(
        "The ResponseCache service implements a thread-safe, bounded LRU cache with a 10-minute TTL. Hits return HTTP header "
        "X-Cache: HIT and stream instantaneous cached tokens."
    )

    add_h3("4.1.8 Anki Flashcard Exporter Service (services/anki_service.py)")
    add_para(
        "To support spaced repetition, anki_service.py uses the genanki library to compile active recall flashcards into a binary "
        ".apkg file. Cards are rendered with custom CSS incorporating IIT Patna Navy (#002147) and Gold (#D4AF37) borders, source "
        "page tags, and smooth front-to-back flip transitions. The endpoint GET /api/notebooks/{id}/study/flashcards/export-anki "
        "returns the file as an attachment."
    )

    add_h2("4.2 Frontend Implementation Details")
    add_para(
        "Engineered by Junaid Ahmad Bhat (Domain 5), the frontend is built with React 19 and Vite. The user interface reflects the "
        "official visual identity of IIT Patna, defined through CSS custom properties in App.css."
    )

    add_h3("4.2.1 React 19 State Management & Routing (App.jsx, services/storage.js)")
    add_para(
        "App.jsx serves as the root orchestrator, maintaining application state for active notebooks, document metadata, "
        "toast notifications, and active routes ('home', 'dashboard', 'workspace', 'assistant', 'tools', 'about'). "
        "State is mirrored to localStorage via StorageService, ensuring student workspaces persist across browser reloads."
    )

    add_h3("4.2.2 Dashboard View & Notebook Creation Modal (DashboardView.jsx, CreateNotebookModal.jsx)")
    add_para(
        "The dashboard displays a summary metrics bar (active notebooks, indexed PDFs, generated quiz questions) and a card grid "
        "of course notebooks. Students can filter cards by program tag (BS-CSDA, BS-AICS, Regulations). Clicking '+ New Notebook' "
        "opens CreateNotebookModal.jsx, which prompts for title, description, and academic program tag before making an API call "
        "to POST /api/notebooks."
    )

    # Insert Figure 2 and Figure 3
    add_figure_image(
        img_path="report_images/fig2_dashboard.png",
        fig_num="2",
        caption_text="Student Scholar Dashboard Showing Active Course Notebooks and Program Tags",
        description_text="Displays course notebook cards with document counts, last modified timestamps, and program tag filters. "
                         "Students manage course workspaces and launch AI study sessions from this view."
    )

    add_figure_image(
        img_path="report_images/fig3_notebook_creation.png",
        fig_num="3",
        caption_text="Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition",
        description_text="The creation modal allows students to define a new notebook with title, academic program tag "
                         "(BS-CSDA, BS-AICS, Regulations, Custom), and description. Submitting updates SQLite and local state."
    )

    add_h3("4.2.3 Three-Pane Study Workspace (WorkspaceView.jsx)")
    add_para(
        "The workspace layout (WorkspaceView.jsx) uses a responsive 3-panel CSS grid on desktop screens (>=1024px):"
    )
    add_bullet("Displays extracted PDF pages with page navigation and citation highlighting.", bold_prefix="Left Panel (DocumentPanel): ")
    add_bullet("Grounded conversational AI copilot with citation chips and real-time streaming.", bold_prefix="Center Panel (ChatPanel): ")
    add_bullet("Tabbed interface for Summary, Quiz, Flashcards, Study Guide, and Audio.", bold_prefix="Right Panel (StudyStudioPanel): ")

    # Insert Figure 4
    add_figure_image(
        img_path="report_images/fig4_document_workspace.png",
        fig_num="4",
        caption_text="Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub",
        description_text="Demonstrates the three-pane layout: source document previewer on the left, central RAG chat copilot, "
                         "and the Study Studio tools panel on the right."
    )

    add_h3("4.2.4 In-Browser Document Viewer & Formatter (DocumentPanel.jsx, academicFormatter.js)")
    add_para(
        "DocumentPanel.jsx renders the extracted pages of the active PDF with page selector controls. To eliminate the ugly "
        "'wall of text' common in raw PDF extractions, academicFormatter.js classifies each line as a heading, bullet item, "
        "code block, or paragraph, rendering clean structured typography. When a student clicks a citation in chat, the document "
        "viewer jumps directly to that page and highlights matching text."
    )

    add_h3("4.2.5 Interactive Chat Panel & Streaming Hook (ChatPanel.jsx)")
    add_para(
        "ChatPanel.jsx handles conversational document interaction. When the student submits a question, api.streamNotebookChatMessage() "
        "opens an SSE stream. Incremental tokens render immediately with an animated cursor. Clicking citation chips (e.g. [Page 1]) "
        "dispatches an event to the document viewer to highlight the source passage."
    )

    # Insert Figure 5 and Figure 6
    add_figure_image(
        img_path="report_images/fig5_document_chat.png",
        fig_num="5",
        caption_text="Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations",
        description_text="Demonstrates document Q&A over 'Unacademy-Programming & Data Structures.pdf'. The response details "
                         "C language features grounded strictly in the text, accompanied by clickable [Page 1] citation chips."
    )

    add_figure_image(
        img_path="report_images/fig6_institutional_assistant.png",
        fig_num="6",
        caption_text="Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations",
        description_text="The institutional chatbot answers questions about IIT Patna CET regulations (e.g. 75% attendance rule) "
                         "using verified public records, returning official clickable citations to cet.iitp.ac.in."
    )

    add_h3("4.2.6 Study Studio Hub & Interactive Quiz/Flashcards (StudyStudioPanel.jsx)")
    add_para(
        "StudyStudioPanel.jsx provides dedicated views for each study tool. The Quiz view displays 4-option MCQs with instant scoring "
        "and explanation reveals. The Flashcard view renders double-sided cards with smooth flip animations and a one-click 'Export to Anki' "
        "button. Figure 7 illustrates the four tools."
    )

    # Insert Figure 7
    add_figure_image(
        img_path="report_images/fig7_study_tools_composite.png",
        fig_num="7",
        caption_text="Generative AI Study Studio Suite — (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide",
        description_text="Composite view of the AI Study Studio: (a) Executive summary with key concepts, (b) Interactive 4-option "
                         "quiz with instant scoring, (c) Double-sided revision flashcards, and (d) Structured modular exam study guide."
    )

    add_h3("4.2.7 Audio Player UI & Future Scope Engine (StudyStudioPanel.jsx)")
    add_para(
        "The Audio Overview tab features a complete audio player interface designed by Lead Architect Arnav Anand (Domain 1). "
        "It includes Play, Pause, scrubber progress bar, volume controls, and playback speed multipliers (1x, 1.25x, 1.5x). "
        "In our current implementation, the frontend audio interface and backend route scaffolding are fully built. However, "
        "actual audio synthesis via edge-tts is candidly architected as a future scope feature. The interface clearly displays "
        "a status indicator explaining this so faculty and students understand the exact operational boundary."
    )

    # Insert Figure 8
    add_figure_image(
        img_path="report_images/fig8_audio_overview.png",
        fig_num="8",
        caption_text="AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture",
        description_text="The audio overview interface renders playback controls (Play/Pause, scrub bar, speed multipliers). "
                         "The status badge clearly indicates that speech synthesis is an upcoming roadmap feature under Domain 1."
    )

    add_h3("4.2.8 Unified API Client & Resilient Fallback (services/api.js)")
    add_para(
        "api.js wraps all REST calls using the native Fetch API. If the backend is completely unreachable, the client falls "
        "back to an embedded dataset (CET_KNOWLEDGE_QA) covering common college questions, ensuring that the chatbot remains "
        "minimally functional even if the server is offline."
    )

    doc.add_page_break()
    print("Building Chapter 5: Testing and Results...")

    # =========================================================================
    # CHAPTER 5: TESTING AND RESULTS
    # =========================================================================
    add_h1("Chapter 5: Testing and Results")

    add_h2("5.1 Automated Regression Test Suite (53 Passing Tests)")
    add_para(
        "To verify system stability, prevent code regressions, and guarantee that security boundaries hold under all conditions, "
        "we constructed a comprehensive automated testing suite using pytest and FastAPI's TestClient. While our initial mid-semester "
        "prototype contained 18 tests covering the institutional chatbot, our completed capstone platform contains a total of "
        "53 automated tests distributed across 6 specialized test modules. All 53 tests pass 100% cleanly on Python 3.13."
    )
    add_para(
        "Table 4 provides a complete breakdown of the automated test suite, detailing the module, test class, specific verified "
        "behaviors, and execution results."
    )

    # Table 4: Test Suite
    t_test = doc.add_table(rows=7, cols=4)
    t_test.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_test.autofit = False
    test_widths = [Inches(1.6), Inches(1.2), Inches(2.6), Inches(1.0)]
    
    test_headers = ["Test Module", "Test Count", "Core Functionality & Edge Cases Tested", "Pass Rate"]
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
        ("test_chatbot.py", "19 Tests", "CSDA eligibility, evaluation rules, NEP exit options, off-topic deflection, input validation, provider failovers, 60 req/min rate limit.", "19 / 19 PASSED"),
        ("test_document_qa.py", "8 Tests", "Valid PDF ingestion, corrupt/empty PDF rejections, page-accurate citations, unrelated query deflection, multi-PDF attribution, FAISS isolation.", "8 / 8 PASSED"),
        ("test_study_tools.py", "10 Tests", "Summary lengths (short/medium/detailed), 4-option quiz structure, flashcard generation, study guide modules, regex JSON parsing, SQLite persistence.", "10 / 10 PASSED"),
        ("test_caching.py", "7 Tests", "Query normalization, cache hits/misses, TTL expiration, bounded LRU eviction, knowledge-base fingerprint binding, negative caching prevention.", "7 / 7 PASSED"),
        ("test_streaming.py", "4 Tests", "SSE stream headers, event sequence ('token' -> 'sources' -> 'done'), cached stream replay, notebook chat streaming.", "4 / 4 PASSED"),
        ("test_anki_export.py", "5 Tests", "Anki deck generation, .apkg binary headers, CSS styling injection, empty deck rejection, download endpoint handling.", "5 / 5 PASSED")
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
                    r.font.color.rgb = RGBColor(0x16, 0x65, 0x34) # Green

    set_table_borders(t_test, color="CBD5E1")
    add_para("Table 4: Automated Regression Test Suite Summary (53 Tests across 6 Modules)", italic=True, space_after=12)

    add_h2("5.2 Key Verified System Behaviors")
    add_para(
        "The automated test suite programmatically asserts several critical operational guarantees:"
    )
    add_bullet(
        "A question about BS in CSDA admission requirements returns verified = True with confidence = 'high'. The answer text "
        "explicitly includes verified factual terms ('60%', 'Science', 'entrance'), and the citations list contains the official brochure URL.",
        bold_prefix="1. Policy Verification: "
    )
    add_bullet(
        "Asking an off-topic question (e.g. 'What is the price of a Margherita pizza in the cafeteria?') returns verified = False, "
        "confidence = 'none', and zero citations. The AI explicitly states that no supporting institutional records were found, "
        "proving that the retriever filter successfully suppresses hallucinations.",
        bold_prefix="2. Off-Topic Query Deflection: "
    )
    add_bullet(
        "Queries with empty strings, whitespace-only content, or lengths exceeding 1,000 characters are rejected with HTTP 400 Bad Request "
        "before any retriever or LLM compute is invoked.",
        bold_prefix="3. Input Validation Security: "
    )
    add_bullet(
        "When Google Gemini is mocked to simulate an HTTP 503 outage, the response engine field automatically reports 'openrouter-openai/gpt-4o-mini', "
        "confirming that the failover cascade operates without throwing an exception to the user.",
        bold_prefix="4. Transparent Failover: "
    )
    add_bullet(
        "When all remote LLMs fail or when the host has no internet, the system falls back to engine = 'verified-grounded-fallback', "
        "synthesizing an answer directly from retrieved text chunks with HTTP 200 OK.",
        bold_prefix="5. Offline Grounded Fallback: "
    )
    add_bullet(
        "In test_rate_limiter_triggers_429, rapid requests exceeding the threshold immediately trigger HTTP 429 Too Many Requests.",
        bold_prefix="6. Rate Limiter Enforcement: "
    )
    add_bullet(
        "Uploading an invalid text file disguised as a PDF or an empty 0-byte file is rejected with HTTP 400. Scanned image PDFs are flagged "
        "with is_scanned = True and a scan warning is returned.",
        bold_prefix="7. PDF File Integrity: "
    )
    add_bullet(
        "In test_notebook_isolation_between_different_notebooks, a secret passcode uploaded to Notebook A cannot be retrieved by querying "
        "Notebook B, confirming complete vector space isolation.",
        bold_prefix="8. Cross-Course Index Isolation: "
    )

    add_h2("5.3 Manual Verification and Document Processing Observations")
    add_para(
        "In addition to automated tests, the team conducted extensive manual testing using real academic course materials from "
        "our CSDA curriculum. Test documents included:"
    )
    add_bullet("275-page comprehensive textbook handout on programming and data structures.", bold_prefix="1. Unacademy Programming & Data Structures: ")
    add_bullet("Syllabus document covering process scheduling, virtual memory paging, and file systems.", bold_prefix="2. Operating Systems (CS301): ")
    add_bullet("Mathematical lecture notes covering eigenvalues, determinants, and SVD.", bold_prefix="3. Linear Algebra: ")
    add_bullet("Multi-column chemistry handout containing reaction rate formulas.", bold_prefix="4. Chemical Kinetics: ")
    add_bullet("A scanned handwritten exam note with 0 selectable text characters.", bold_prefix="5. Scanned Handwritten Note: ")
    add_para(
        "Results: All digital text PDFs extracted cleanly within 0.12–0.45 seconds. Academic text cleaning successfully repaired "
        "broken hyphenated line wraps (e.g. 'struc-\\ntures' -> 'structures'). The scanned handwritten note was correctly detected as "
        "having fewer than 50 characters, triggering the expected on-screen warning advising the student that OCR is required."
    )

    add_h2("5.4 Performance and Benchmark Measurements")
    add_para(
        "System latency benchmarks were captured on an AMD Ryzen 7 laptop (16 GB RAM) running Windows 11. Table 5 compares response "
        "times across the three operational modes."
    )

    # Table 5: Benchmarks
    t_perf = doc.add_table(rows=4, cols=4)
    t_perf.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_perf.autofit = False
    perf_widths = [Inches(1.8), Inches(1.4), Inches(1.4), Inches(1.6)]
    
    perf_headers = ["Interaction Mode", "Time to First Token (TTFT)", "Total Response Time", "Bandwidth & Resource Impact"]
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
        ("Standard JSON (/api/chat)", "N/A (Blocking)", "4.2 – 7.8 seconds", "Single payload; perceived latency feels sluggish."),
        ("SSE Streaming (/api/chat/stream)", "320 – 580 ms", "4.5 – 8.1 seconds", "Incremental chunks; instant reading flow for students."),
        ("In-Memory Cache Hit (X-Cache: HIT)", "< 5 ms", "< 15 ms", "Near-zero compute; zero external API quota consumed.")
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

    add_h2("5.5 Known Limitations and Technical Realities")
    add_para(
        "In keeping with genuine academic integrity, we honestly document the known limitations of our current prototype:"
    )
    add_bullet(
        "The active codebase uses a local 384-dimensional subword and n-gram feature hashing vectorizer rather than a dense neural "
        "transformer model (such as all-MiniLM-L6-v2). While this guarantees zero quota consumption and sub-millisecond embedding "
        "speeds, it relies heavily on lexical and morphological overlap and can underperform when queries use synonyms not present "
        "in the source document.",
        bold_prefix="1. Hash-Based Vectorizer vs. Neural Embeddings: "
    )
    add_bullet(
        "PyMuPDF native extraction only extracts selectable text. Scanned photocopies or handwritten lecture notes cannot be parsed "
        "because an Optical Character Recognition (OCR) engine (such as Tesseract) has not been integrated. The system detects "
        "these files and warns the student, but cannot index them.",
        bold_prefix="2. Scanned Image PDFs: "
    )
    add_bullet(
        "FAISS indices are stored in RAM. When the backend server restarts, indices are re-hydrated from the chunks table in SQLite. "
        "While fast for student-sized notebooks (under 1 second), a large enterprise deployment would benefit from persistent on-disk index files.",
        bold_prefix="3. In-Memory FAISS Lifecycle: "
    )
    add_bullet(
        "The audio player interface and backend route scaffolding are fully implemented, but live speech synthesis via edge-tts "
        "is a future roadmap feature. No .mp3 files are generated in the current build.",
        bold_prefix="4. Audio Synthesis Status: "
    )

    doc.add_page_break()
    print("Building Chapter 6: Conclusion and Future Work...")

    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work")

    add_h2("6.1 Project Conclusion and Engineering Summary")
    add_para(
        "Over the course of this capstone project, our five-member team designed, implemented, and rigorously evaluated "
        "IITP CET AI—an integrated academic learning assistant built specifically for the Centre for Educational Technology "
        "at IIT Patna. We set out to solve two distinct real-world problems: the administrative opacity of navigating static "
        "policy PDFs on cet.iitp.ac.in, and the lack of active, grounded study tools for enrolled hybrid degree students."
    )
    add_para(
        "We delivered a fully functional full-stack web application combining a React 19 single-page client with an asynchronous "
        "Python FastAPI gateway. The platform features an institutional rules chatbot that answers administrative and policy queries "
        "grounded strictly in official records with verified citations, and an isolated student study workspace supporting fast "
        "in-memory PDF ingestion, per-course FAISS vector search, and four Generative AI study studio tools (summaries, quizzes, "
        "flashcards, and study guides). Furthermore, we enhanced the platform with production-grade capabilities including Server-Sent "
        "Events (SSE) real-time streaming, bounded in-memory TTL caching, Anki .apkg export, and a multi-provider failover cascade "
        "that guarantees zero user-facing downtime. With 53 automated regression tests passing 100%, the platform provides a robust, "
        "academically sound prototype ready for student adoption."
    )

    add_h2("6.2 Key Learnings and Pedagogical Value")
    add_para(
        "Developing IITP CET AI provided immense practical engineering experience across full-stack development, applied machine "
        "learning, and systems architecture:"
    )
    add_bullet(
        "We learned that building reliable RAG systems requires far more than connecting an LLM to a database. Enforcing defensive "
        "prompt boundaries (<<<CONTEXT>>>), tuning retrieval similarity thresholds, and handling partial context sufficiency "
        "are essential to eliminate hallucinations.",
        bold_prefix="1. RAG Architecture & Grounding: "
    )
    add_bullet(
        "Experiencing 'database is locked' errors during testing taught us the nuances of SQLite concurrency. Implementing Write-Ahead "
        "Logging (WAL) and busy timeouts demonstrated how lightweight databases can support concurrent web workloads.",
        bold_prefix="2. Database Concurrency: "
    )
    add_bullet(
        "Relying on external cloud AI APIs exposed us to rate limits and network latency. Engineering a three-tier failover cascade "
        "and SSE streaming demonstrated the necessity of designing for resilience from day one.",
        bold_prefix="3. Failover & Defensive Engineering: "
    )
    add_bullet(
        "Working in a five-person team with clearly demarcated domains (Core Architecture, Study Tools, Vector Search, Document "
        "Ingestion, and Frontend UI) taught us effective modular interface design, Git collaboration, and end-to-end integration.",
        bold_prefix="4. Teamwork & Ownership: "
    )

    add_h2("6.3 Future Work and Roadmap")
    add_para(
        "While IITP CET AI is fully functional as a capstone prototype, our team has identified five concrete directions for "
        "future enhancements:"
    )
    add_bullet(
        "Complete the implementation of Domain 1's audio overview feature by wiring the edge-tts library into the backend audio "
        "endpoint, synthesizing lecture summaries into two-voice conversational study podcasts saved as MP3 files.",
        bold_prefix="1. Text-to-Speech Podcast Synthesis: "
    )
    add_bullet(
        "Upgrade the embedding service from the local feature hashing vectorizer to the dense neural sentence-transformers/all-MiniLM-L6-v2 "
        "model to capture deeper semantic relationships beyond lexical and n-gram overlap.",
        bold_prefix="2. Neural Sentence Encoder Upgrade: "
    )
    add_bullet(
        "Integrate Tesseract OCR or EasyOCR into the ingestion pipeline so that scanned photocopies and handwritten lecture notes "
        "can be transcribed and indexed.",
        bold_prefix="3. Optical Character Recognition (OCR): "
    )
    add_bullet(
        "Persist FAISS vector indexes to disk using faiss.write_index() to eliminate the slight startup re-indexing latency on massive "
        "multi-gigabyte course libraries.",
        bold_prefix="4. Persistent On-Disk FAISS Storage: "
    )
    add_bullet(
        "Package the application into lightweight multi-stage Docker containers and pilot deployment on IIT Patna CET institutional "
        "servers for broader student feedback and production hardening.",
        bold_prefix="5. Institutional Deployment: "
    )

    doc.add_page_break()
    print("Building References...")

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
    print(f"Report saved successfully as {docx_filename}!")

if __name__ == "__main__":
    build_complete_report()
