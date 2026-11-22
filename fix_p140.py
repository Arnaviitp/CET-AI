with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

old_p140 = '''add_para(
        "In clean_academic_text(), Aman stripped out invisible non-breaking spaces, normalized corrupted bullet symbols into standard "
        "ASCII hyphens (- ), and reconnected hyphenated words split across line breaks. If a PDF has fewer than 50 extracted characters, "
        "we flag it immediately as a scanned image so the student knows it needs an OCR pass."
    )'''

new_p140 = '''add_para(
        "In clean_academic_text(), Aman cleaned up messy formatting. The function strips out invisible non-breaking spaces, "
        "normalizes corrupted bullet fonts into standard ASCII hyphens (- ), and reconnects words split across line breaks. "
        "What about scanned PDFs? If a document yields fewer than 50 characters, we flag it immediately so the student knows "
        "it requires an OCR pass."
    )'''

assert old_p140 in text, "old_p140 not found"
text = text.replace(old_p140, new_p140)

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated p140 successfully!")

