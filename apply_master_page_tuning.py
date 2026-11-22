with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# 1. In Chapter 2, tighten headings and paragraph spacing so everything fits on Page 10 with safety margin
old_ch2_start = '''    # =========================================================================
    # CHAPTER 2: PROBLEM STATEMENT AND PROJECT OBJECTIVES
    # =========================================================================
    add_h1("Chapter 2: Problem Statement and Project Objectives")

    add_h2("2.1 The Specific Issues with the Current CET Website")
    add_para(
        "The CET portal at cet.iitp.ac.in runs on Joomla. As an administrative notice board for announcements, it serves its purpose. "
        "But when a student actually needs to study or find an urgent regulation, the site falls short:"
    )'''

new_ch2_start = '''    # =========================================================================
    # CHAPTER 2: PROBLEM STATEMENT AND PROJECT OBJECTIVES
    # =========================================================================
    add_h1("Chapter 2: Problem Statement and Project Objectives", space_before=8, space_after=3)

    add_h2("2.1 The Specific Issues with the Current CET Website", space_before=6, space_after=2)
    add_para(
        "The CET portal at cet.iitp.ac.in runs on Joomla. As an administrative notice board for announcements, it serves its purpose. "
        "But when a student actually needs to study or find an urgent regulation, the site falls short:",
        space_after=2
    )'''

assert old_ch2_start in text, "old_ch2_start not found"
text = text.replace(old_ch2_start, new_ch2_start)

# Tighten Chapter 2 subheadings
text = text.replace('add_h2("2.2 Comparing the Existing Portal with Our Application")',
                    'add_h2("2.2 Comparing the Existing Portal with Our Application", space_before=6, space_after=2)')
text = text.replace('add_h2("2.3 What We Set Out to Build")',
                    'add_h2("2.3 What We Set Out to Build", space_before=6, space_after=2)')

# In Chapter 2 bullets, space_after=1.5
old_ch2_b1 = 'add_bullet("Build a rules chatbot that answers college questions with verified links and refuses to guess when it lacks data.", bold_prefix="1. Honest college bot: ")'
new_ch2_b1 = 'add_bullet("Build a rules chatbot that answers college questions with verified links and refuses to guess when it lacks data.", bold_prefix="1. Honest college bot: ", space_after=1.5)'
text = text.replace(old_ch2_b1, new_ch2_b1)

old_ch2_b2 = 'add_bullet("Write an in-memory PDF extraction script that handles multi-column layouts, fixes split words, and flags unreadable scans.", bold_prefix="2. Fast PDF ingestion: ")'
new_ch2_b2 = 'add_bullet("Write an in-memory PDF extraction script that handles multi-column layouts, fixes split words, and flags unreadable scans.", bold_prefix="2. Fast PDF ingestion: ", space_after=1.5)'
text = text.replace(old_ch2_b2, new_ch2_b2)

old_ch2_b3 = 'add_bullet("Use FAISS to index paragraphs in memory, keeping courses strictly separated so notes never mix up.", bold_prefix="3. Isolated vector search: ")'
new_ch2_b3 = 'add_bullet("Use FAISS to index paragraphs in memory, keeping courses strictly separated so notes never mix up.", bold_prefix="3. Isolated vector search: ", space_after=1.5)'
text = text.replace(old_ch2_b3, new_ch2_b3)

old_ch2_b4 = 'add_bullet("Create study tools that produce summaries, 4-option quizzes, flashcards (with Anki export), and study guides.", bold_prefix="4. Useful study tools: ")'
new_ch2_b4 = 'add_bullet("Create study tools that produce summaries, 4-option quizzes, flashcards (with Anki export), and study guides.", bold_prefix="4. Useful study tools: ", space_after=1.5)'
text = text.replace(old_ch2_b4, new_ch2_b4)

old_ch2_b5 = 'add_bullet("Add an automatic backup provider so API rate limits or bad Wi-Fi do not break the app during presentations.", bold_prefix="5. Provider failover: ")'
new_ch2_b5 = 'add_bullet("Add an automatic backup provider so API rate limits or bad Wi-Fi do not break the app during presentations.", bold_prefix="5. Provider failover: ", space_after=1.5)'
text = text.replace(old_ch2_b5, new_ch2_b5)

old_ch2_b6 = 'add_bullet("Design a responsive user interface with IIT Patna\'s colors that lets students switch between reading, chatting, and quizzing.", bold_prefix="6. Clean UI: ")'
new_ch2_b6 = 'add_bullet("Design a responsive user interface with IIT Patna\'s colors that lets students switch between reading, chatting, and quizzing.", bold_prefix="6. Clean UI: ", space_after=1.5)'
text = text.replace(old_ch2_b6, new_ch2_b6)

# 2. In Chapter 6, tighten bullet spacing and headings so bullet 5 pulls onto Page 24
text = text.replace('add_h2("6.2 What We Learned as Engineering Students")',
                    'add_h2("6.2 What We Learned as Engineering Students", space_before=6, space_after=2)')
text = text.replace('add_h2("6.3 What Do We Plan to Improve Next?")',
                    'add_h2("6.3 What Do We Plan to Improve Next?", space_before=6, space_after=2)')

# Replace Chapter 6 bullets with space_after=1.5
for b_prefix in ["1. Real-World RAG: ", "2. Database Concurrency: ", "3. Designing for Resilience: ", "4. Team Collaboration: ",
                "1. Text-to-Speech Audio Podcasts: ", "2. Neural Sentence Embeddings: ", "3. OCR for Scanned Documents: ",
                "4. Persistent FAISS Indexes: ", "5. Institutional Deployment: "]:
    # find lines with bold_prefix=b_prefix
    pattern = f'bold_prefix="{b_prefix}"'
    if pattern in text:
        text = text.replace(f', bold_prefix="{b_prefix}")', f', bold_prefix="{b_prefix}", space_after=1.5)')

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Applied master page tuning to build_100_percent_human_report.py!")

