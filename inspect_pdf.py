import fitz

doc = fitz.open("IITP_CET_AI_Final_Capstone_Report.pdf")
print("Total Pages:", len(doc))

print("\n--- FIRST 20 PAGES PREVIEW ---")
for i in range(min(20, len(doc))):
    text = doc[i].get_text().strip()
    first_line = text.split("\n")[0] if text else "(empty)"
    second_line = text.split("\n")[1] if len(text.split("\n")) > 1 else ""
    print(f"Page {i+1}: {first_line} | {second_line}")

print("\n--- FINDING CHAPTERS, FIGURES, AND TABLES ---")
keywords = [
    "CHAPTER 1", "CHAPTER 2", "CHAPTER 3", "CHAPTER 4", "CHAPTER 5", "CHAPTER 6",
    "REFERENCES", "APPENDIX", "Figure 1", "Figure 2", "Figure 3", "Figure 4",
    "Figure 5", "Figure 6", "Figure 7", "Figure 8", "Table 1", "Table 2", "Table 3", "Table 4", "Table 5"
]

found = {}
for i, page in enumerate(doc):
    text = page.get_text()
    for kw in keywords:
        if kw in text and kw not in found:
            found[kw] = i + 1

for k in sorted(found.keys()):
    print(f"{k}: Page {found[k]}")

