import fitz
import re

doc = fitz.open("IITP_CET_AI_Final_Capstone_Report.pdf")

# Exact searches strictly in main body (page_idx >= 7, which is Page 8+)
subsections = [
    ("Chapter 1: Introduction", r"Chapter 1: Introduction"),
    ("    1.1 Background: How Hybrid Courses Run at IIT Patna CET", r"1\.1 Background: How Hybrid Courses Run"),
    ("    1.2 The Everyday Problems We Face as Students", r"1\.2 The Everyday Problems We Face"),
    ("    1.3 Why We Built CET AI", r"1\.3 Why We Built CET AI"),
    ("    1.4 Project Scope and How We Built It", r"1\.4 Project Scope and How We Built"),
    ("Chapter 2: Problem Statement and Project Objectives", r"Chapter 2: Problem Statement"),
    ("    2.1 The Specific Issues with the Current CET Website", r"2\.1 The Specific Issues with the Current CET"),
    ("    2.2 Comparing the Existing Portal with Our Application", r"2\.2 Comparing the Existing Portal"),
    ("    2.3 What We Set Out to Build", r"2\.3 What We Set Out to Build"),
    ("Chapter 3: System Architecture and Design", r"Chapter 3: System Architecture"),
    ("    3.1 Overall Architecture (The Four Layers)", r"3\.1 Overall Architecture"),
    ("    3.2 Tech Stack and Why We Picked Each Tool", r"3\.2 Tech Stack and Why We Picked"),
    ("    3.3 Database Setup and How We Fixed Database Lockups", r"3\.3 Database Setup and How We Fixed"),
    ("    3.4 What Happens Behind the Scenes (Workflows A, B, C)", r"3\.4 What Happens Behind the Scenes"),
    ("    3.5 Our Three-Tier LLM Failover System", r"3\.5 Our Three-Tier LLM Failover"),
    ("    3.6 Real-Time Streaming and Response Caching", r"3\.6 Real-Time Streaming and Response"),
    ("Chapter 4: Implementation", r"Chapter 4: Implementation"),
    ("    4.1 Backend Implementation Details", r"4\.1 Backend Implementation Details"),
    ("        4.1.1 FastAPI Server Setup and Lifecycle", r"4\.1\.1 FastAPI Server Setup"),
    ("        4.1.2 Institutional Chatbot and Lexical Search", r"4\.1\.2 Institutional Chatbot"),
    ("        4.1.3 In-Memory PDF Processing and Text Cleaning", r"4\.1\.3 In-Memory PDF Processing"),
    ("        4.1.4 FAISS Vector Search and Text Embeddings", r"4\.1\.4 FAISS Vector Search"),
    ("        4.1.5 Generative AI Study Tools and Safe JSON Parsing", r"4\.1\.5 Generative AI Study Tools"),
    ("        4.1.6 Traffic Security and 60 req/min Rate Limiting", r"4\.1\.6 Traffic Security and 60 req/min"),
    ("        4.1.7 Real-Time Streaming (SSE) and In-Memory Caching", r"4\.1\.7 Real-Time Streaming \(SSE\)"),
    ("        4.1.8 One-Click Anki Flashcard Export", r"4\.1\.8 One-Click Anki Flashcard Export"),
    ("    4.2 Frontend Implementation Details", r"4\.2 Frontend Implementation Details"),
    ("        4.2.1 React 19 Application State and Routing", r"4\.2\.1 React 19 Application State"),
    ("        4.2.2 Dashboard View and Notebook Creation Modal", r"4\.2\.2 Dashboard View and Notebook"),
    ("        4.2.3 Three-Pane Study Workspace Layout", r"4\.2\.3 Three-Pane Study Workspace"),
    ("        4.2.4 In-Browser Document Viewer and Text Formatter", r"4\.2\.4 In-Browser Document Viewer"),
    ("        4.2.5 Document Chat Panel with Page Citations", r"4\.2\.5 Document Chat Panel"),
    ("        4.2.6 Study Studio Hub", r"4\.2\.6 Study Studio Hub"),
    ("        4.2.7 Audio Player UI Foundation and Roadmap Status", r"4\.2\.7 Audio Player UI Foundation"),
    ("        4.2.8 Frontend API Client and Offline Fallback", r"4\.2\.8 Frontend API Client"),
    ("Chapter 5: Testing and Results", r"Chapter 5: Testing and Results"),
    ("    5.1 Automated Test Suite (53 Passing Tests)", r"5\.1 Automated Test Suite"),
    ("    5.2 Key Verified Behaviors from Testing", r"5\.2 Key Verified Behaviors"),
    ("    5.3 Manual Testing with Real Course Documents", r"5\.3 Manual Testing with Real Course"),
    ("    5.4 Performance and Speed Measurements", r"5\.4 Performance and Speed"),
    ("    5.5 What Problems and Limitations Remain?", r"5\.5 What Problems and Limitations Remain"),
    ("Chapter 6: Conclusion and Future Work", r"Chapter 6: Conclusion and Future Work"),
    ("    6.1 What We Accomplished", r"6\.1 What We Accomplished"),
    ("    6.2 What We Learned as Engineering Students", r"6\.2 What We Learned"),
    ("    6.3 What Do We Plan to Improve Next?", r"6\.3 What Do We Plan to Improve Next"),
    ("References", r"References")
]

results = []
for title, pat in subsections:
    page_found = None
    for p in range(7, len(doc)):
        text = doc[p].get_text()
        if re.search(pat, text):
            page_found = p + 1
            break
    results.append((title, page_found))
    print(f'("{title}", "{page_found}"),')
