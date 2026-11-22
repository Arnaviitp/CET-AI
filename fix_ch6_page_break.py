with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# Tighten Chapter 6 heading spacing so bullet 5 ends comfortably on Page 23
old_ch6 = '''    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work", space_before=8, space_after=3)

    add_h2("6.1 What We Accomplished", space_before=6, space_after=2)'''

new_ch6 = '''    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work", space_before=5, space_after=2)

    add_h2("6.1 What We Accomplished", space_before=4, space_after=1)'''

assert old_ch6 in text, "old_ch6 not found"
text = text.replace(old_ch6, new_ch6)

text = text.replace('add_h2("6.2 What We Learned as Engineering Students", space_before=6, space_after=2)',
                    'add_h2("6.2 What We Learned as Engineering Students", space_before=4, space_after=1)')
text = text.replace('add_h2("6.3 What Do We Plan to Improve Next?", space_before=6, space_after=2)',
                    'add_h2("6.3 What Do We Plan to Improve Next?", space_before=4, space_after=1)')

# Set bullet space_after to 1.0 in Chapter 6
for b_prefix in ["1. Real-World RAG: ", "2. Database Concurrency: ", "3. Designing for Resilience: ", "4. Team Collaboration: ",
                "1. Text-to-Speech Audio Podcasts: ", "2. Neural Sentence Embeddings: ", "3. OCR for Scanned Documents: ",
                "4. Persistent FAISS Indexes: ", "5. Institutional Deployment: "]:
    text = text.replace(f'bold_prefix="{b_prefix}", space_after=1.5)', f'bold_prefix="{b_prefix}", space_after=1.0)')

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Applied Chapter 6 spacing fix!")

