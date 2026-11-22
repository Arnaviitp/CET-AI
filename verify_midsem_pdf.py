import fitz

doc = fitz.open("Arnav_2412res34_IITP_CET_AI_MidSemester_Report.pdf")
print("Total pages in PDF:", len(doc))
for i, page in enumerate(doc):
    text = page.get_text()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    first_line = lines[0] if lines else "EMPTY"
    headings = [l for l in lines if any(l.startswith(x) for x in ["Chapter", "1.", "2.", "3.", "4.", "5.", "6.", "Table", "Figure", "Declaration", "Summary", "References"])]
    print(f"Page {i+1}: First line: '{first_line[:35]}' | Headings: {headings[:3]}")

