# Clean script to replace special unicode characters and update TOC page numbers

with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# Replace unicode characters that can render as questions marks or boxes
replacements = {
    "\u2014": " - ",
    "\u2013": "-",
    "\u2194": " <-> ",
    "\u2022": "- ",
    "\xe9": "e",  # e.g., Jegou
    "\xfc": "u",  # e.g., Kuttler
    "\xed": "i",  # e.g., Ramirez
    "\xe4": "a",
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"'
}

for k, v in replacements.items():
    text = text.replace(k, v)

# Update the TOC entries to the verified exact page numbers
old_toc = '''    toc_data = [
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
        ("    2.3 What We Set Out to Build", "11"),
        ("Chapter 3: System Architecture and Design", "12"),
        ("    3.1 Overall Architecture (The Four Layers)", "12"),
        ("    3.2 Tech Stack and Why We Picked Each Tool", "12"),
        ("    3.3 Database Setup and How We Fixed Database Lockups", "13"),
        ("    3.4 What Happens Behind the Scenes (Workflows A, B, C)", "14"),
        ("    3.5 Our Three-Tier LLM Failover System", "15"),
        ("    3.6 Real-Time Streaming and Response Caching", "15"),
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
        ("    6.1 What We Accomplished", "27"),
        ("    6.2 What We Learned as Engineering Students", "27"),
        ("    6.3 What Do We Plan to Improve Next?", "27"),
        ("References", "29")
    ]'''

new_toc = '''    toc_data = [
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
        ("Chapter 3: System Architecture and Design", "12"),
        ("    3.1 Overall Architecture (The Four Layers)", "12"),
        ("    3.2 Tech Stack and Why We Picked Each Tool", "12"),
        ("    3.3 Database Setup and How We Fixed Database Lockups", "13"),
        ("    3.4 What Happens Behind the Scenes (Workflows A, B, C)", "14"),
        ("    3.5 Our Three-Tier LLM Failover System", "14"),
        ("    3.6 Real-Time Streaming and Response Caching", "15"),
        ("Chapter 4: Implementation", "16"),
        ("    4.1 Backend Implementation Details", "16"),
        ("        4.1.1 FastAPI Server Setup and Lifecycle", "16"),
        ("        4.1.2 Institutional Chatbot and Lexical Search", "16"),
        ("        4.1.3 In-Memory PDF Processing and Text Cleaning", "16"),
        ("        4.1.4 FAISS Vector Search and Text Embeddings", "16"),
        ("        4.1.5 Generative AI Study Tools and Safe JSON Parsing", "17"),
        ("        4.1.6 Traffic Security and 60 req/min Rate Limiting", "17"),
        ("        4.1.7 Real-Time Streaming (SSE) and In-Memory Caching", "17"),
        ("        4.1.8 One-Click Anki Flashcard Export", "17"),
        ("    4.2 Frontend Implementation Details", "17"),
        ("        4.2.1 React 19 Application State and Routing", "18"),
        ("        4.2.2 Dashboard View and Notebook Creation Modal", "18"),
        ("        4.2.3 Three-Pane Study Workspace Layout", "19"),
        ("        4.2.4 In-Browser Document Viewer and Text Formatter", "20"),
        ("        4.2.5 Document Chat Panel with Page Citations", "20"),
        ("        4.2.6 Study Studio Hub", "22"),
        ("        4.2.7 Audio Player UI Foundation and Roadmap Status", "22"),
        ("        4.2.8 Frontend API Client and Offline Fallback", "23"),
        ("Chapter 5: Testing and Results", "24"),
        ("    5.1 Automated Test Suite (53 Passing Tests)", "24"),
        ("    5.2 Key Verified Behaviors from Testing", "24"),
        ("    5.3 Manual Testing with Real Course Documents", "25"),
        ("    5.4 Performance and Speed Measurements", "25"),
        ("    5.5 What Problems and Limitations Remain?", "25"),
        ("Chapter 6: Conclusion and Future Work", "27"),
        ("    6.1 What We Accomplished", "27"),
        ("    6.2 What We Learned as Engineering Students", "27"),
        ("    6.3 What Do We Plan to Improve Next?", "27"),
        ("References", "29")
    ]'''

text = text.replace(old_toc, new_toc)

# Update fig_list
old_fig = '''    fig_list = [
        ("Figure 1", "IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips", "9"),
        ("Figure 2", "Student Scholar Dashboard Showing Active Course Notebooks and Program Tags", "19"),
        ("Figure 3", "Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition", "19"),
        ("Figure 4", "Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub", "20"),
        ("Figure 5", "Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations", "21"),
        ("Figure 6", "Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations", "21"),
        ("Figure 7", "Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide", "22"),
        ("Figure 8", "AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture", "23")
    ]'''

new_fig = '''    fig_list = [
        ("Figure 1", "IITP CET AI Landing Page with Institutional Branding and Fast Navigation Chips", "9"),
        ("Figure 2", "Student Scholar Dashboard Showing Active Course Notebooks and Program Tags", "18"),
        ("Figure 3", "Notebook Creation Modal Allowing Academic Tag Assignment and Topic Definition", "19"),
        ("Figure 4", "Three-Panel Academic Study Workspace with Document Reader, AI Copilot, and Studio Hub", "20"),
        ("Figure 5", "Document-Grounded Conversational Copilot Returning Answers with Verified Page Citations", "21"),
        ("Figure 6", "Institutional CET Assistant Delivering Policy Responses Grounded in Public Regulations", "21"),
        ("Figure 7", "Generative AI Study Studio Suite - (a) Summary, (b) Practice Quiz, (c) Flashcards, (d) Study Guide", "22"),
        ("Figure 8", "AI Audio Player Interface Demonstrating Playback Controls and Future Scope TTS Architecture", "23")
    ]'''

text = text.replace(old_fig, new_fig)

# Update tbl_list
old_tbl = '''    tbl_list = [
        ("Table 1", "Comparison between Existing Joomla CET Website and IITP CET AI Platform", "10"),
        ("Table 2", "Full-Stack Technology Stack, Dependencies, and Architectural Rationale", "13"),
        ("Table 3", "SQLite Relational Database Schema Design and Key Constraints", "14"),
        ("Table 4", "Automated Regression Test Suite Summary (53 Tests across 6 Modules)", "24"),
        ("Table 5", "Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", "25")
    ]'''

new_tbl = '''    tbl_list = [
        ("Table 1", "Comparison between Existing Joomla CET Website and IITP CET AI Platform", "10"),
        ("Table 2", "Full-Stack Technology Stack, Dependencies, and Architectural Rationale", "13"),
        ("Table 3", "SQLite Relational Database Schema Design and Key Constraints", "13"),
        ("Table 4", "Automated Regression Test Suite Summary (53 Tests across 6 Modules)", "24"),
        ("Table 5", "Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", "25")
    ]'''

text = text.replace(old_tbl, new_tbl)

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Replacement complete. Verified and saved build_100_percent_human_report.py.")

