with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# Replace TOC
start_toc = text.find("    toc_data = [")
end_toc = text.find("    t_toc = doc.add_table", start_toc)
assert start_toc != -1 and end_toc != -1, "TOC block not found"

new_toc_block = '''    toc_data = [
        ("Declaration", "ii"),
        ("Summary of the Project and Team Work Allocation", "iii"),
        ("List of Figures", "vii"),
        ("List of Tables", "vii"),
        ("Chapter 1: Introduction", "8"),
        ("    1.1 Background: How Hybrid Courses Run at IIT Patna CET", "8"),
        ("    1.2 The Everyday Problems We Face as Students", "8"),
        ("    1.3 Why We Built CET AI", "8"),
        ("    1.4 Project Scope and How We Built It", "9"),
        ("Chapter 2: Problem Statement and Project Objectives", "10"),
        ("    2.1 The Specific Issues with the Current CET Website", "10"),
        ("    2.2 Comparing the Existing Portal with Our Application", "10"),
        ("    2.3 What We Set Out to Build", "10"),
        ("Chapter 3: System Architecture and Design", "11"),
        ("    3.1 Overall Architecture (The Four Layers)", "11"),
        ("    3.2 Tech Stack and Why We Picked Each Tool", "11"),
        ("    3.3 Database Setup and How We Fixed Database Lockups", "12"),
        ("    3.4 What Happens Behind the Scenes (Workflows A, B, C)", "13"),
        ("    3.5 Our Three-Tier LLM Failover System", "14"),
        ("    3.6 Real-Time Streaming and Response Caching", "14"),
        ("Chapter 4: Implementation", "15"),
        ("    4.1 Backend Implementation Details", "15"),
        ("        4.1.1 FastAPI Server Setup and Lifecycle", "15"),
        ("        4.1.2 Institutional Chatbot and Lexical Search", "15"),
        ("        4.1.3 In-Memory PDF Processing and Text Cleaning", "15"),
        ("        4.1.4 FAISS Vector Search and Text Embeddings", "15"),
        ("        4.1.5 Generative AI Study Tools and Safe JSON Parsing", "16"),
        ("        4.1.6 Traffic Security and 60 req/min Rate Limiting", "16"),
        ("        4.1.7 Real-Time Streaming (SSE) and In-Memory Caching", "16"),
        ("        4.1.8 One-Click Anki Flashcard Export", "16"),
        ("    4.2 Frontend Implementation Details", "16"),
        ("        4.2.1 React 19 Application State and Routing", "16"),
        ("        4.2.2 Dashboard View and Notebook Creation Modal", "16"),
        ("        4.2.3 Three-Pane Study Workspace Layout", "17"),
        ("        4.2.4 In-Browser Document Viewer and Text Formatter", "18"),
        ("        4.2.5 Document Chat Panel with Page Citations", "18"),
        ("        4.2.6 Study Studio Hub", "19"),
        ("        4.2.7 Audio Player UI Foundation and Roadmap Status", "19"),
        ("        4.2.8 Frontend API Client and Offline Fallback", "20"),
        ("Chapter 5: Testing and Results", "21"),
        ("    5.1 Automated Test Suite (53 Passing Tests)", "21"),
        ("    5.2 Key Verified Behaviors from Testing", "21"),
        ("    5.3 Manual Testing with Real Course Documents", "22"),
        ("    5.4 Performance and Speed Measurements", "22"),
        ("    5.5 What Problems and Limitations Remain?", "22"),
        ("Chapter 6: Conclusion and Future Work", "23"),
        ("    6.1 What We Accomplished", "23"),
        ("    6.2 What We Learned as Engineering Students", "23"),
        ("    6.3 What Do We Plan to Improve Next?", "23"),
        ("References", "24")
    ]

'''

text = text[:start_toc] + new_toc_block + text[end_toc:]

# Replace fig_list
start_fig = text.find("    fig_list = [")
end_fig = text.find("    for f_id, f_title, f_pg in fig_list:", start_fig)
assert start_fig != -1 and end_fig != -1, "fig_list block not found"

new_fig_block = '''    fig_list = [
        ("Figure 1", "IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips", "9"),
        ("Figure 2", "Student Scholar Dashboard Showing Active Course Notebooks and Program Tags", "17"),
        ("Figure 3", "Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition", "17"),
        ("Figure 4", "Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub", "18"),
        ("Figure 5", "Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations", "18"),
        ("Figure 6", "Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations", "19"),
        ("Figure 7", "Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide", "19"),
        ("Figure 8", "AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture", "20")
    ]
'''

text = text[:start_fig] + new_fig_block + text[end_fig:]

# Replace tbl_list
start_tbl = text.find("    tbl_list = [")
end_tbl = text.find("    for t_id, t_title, t_pg in tbl_list:", start_tbl)
assert start_tbl != -1 and end_tbl != -1, "tbl_list block not found"

new_tbl_block = '''    tbl_list = [
        ("Table 1", "Comparison between Existing Joomla CET Website and IITP CET AI Platform", "10"),
        ("Table 2", "Full-Stack Technology Stack, Dependencies, and Architectural Rationale", "12"),
        ("Table 3", "SQLite Relational Database Schema Design and Key Constraints", "12"),
        ("Table 4", "Automated Regression Test Suite Summary (53 Tests across 6 Modules)", "21"),
        ("Table 5", "Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", "22")
    ]
'''

text = text[:start_tbl] + new_tbl_block + text[end_tbl:]

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated TOC, Figures, and Tables page numbers to exact 24-page synchronization!")

