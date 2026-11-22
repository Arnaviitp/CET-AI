# -*- coding: utf-8 -*-
with open('build_full_capstone_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

new_toc = '''    toc_data = [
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
    ]'''

start_idx = text.find('    toc_data = [')
end_idx = text.find('    t_toc = doc.add_table')
text = text[:start_idx] + new_toc + '\n\n' + text[end_idx:]

new_figs = '''    fig_list = [
        ("Figure 1", "IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips", "11"),
        ("Figure 2", "Student Scholar Dashboard Showing Active Course Notebooks and Program Tags", "22"),
        ("Figure 3", "Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition", "23"),
        ("Figure 4", "Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub", "24"),
        ("Figure 5", "Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations", "25"),
        ("Figure 6", "Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations", "25"),
        ("Figure 7", "Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide", "26"),
        ("Figure 8", "AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture", "27")
    ]'''

start_f = text.find('    fig_list = [')
end_f = text.find('    for f_id, f_title, f_pg in fig_list:')
text = text[:start_f] + new_figs + '\n' + text[end_f:]

new_tbls = '''    tbl_list = [
        ("Table 1", "Comparison between Existing Joomla CET Website and IITP CET AI Platform", "13"),
        ("Table 2", "Full-Stack Technology Stack, Dependencies, and Architectural Rationale", "15"),
        ("Table 3", "SQLite Relational Database Schema Design and Key Constraints", "16"),
        ("Table 4", "Automated Regression Test Suite Summary (53 Tests across 6 Modules)", "28"),
        ("Table 5", "Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", "30")
    ]'''

start_t = text.find('    tbl_list = [')
end_t = text.find('    for t_id, t_title, t_pg in tbl_list:')
text = text[:start_t] + new_tbls + '\n' + text[end_t:]

with open('build_full_capstone_report.py', 'w', encoding='utf-8') as f:
    f.write(text)

print('Updated build_full_capstone_report.py successfully.')

