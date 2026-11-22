import docx

doc = docx.Document("MidSemester_Report_CET_AI_Group2_Final.docx")
print("Total paragraphs in MidSemester_Report_CET_AI_Group2_Final.docx:", len(doc.paragraphs))

with open("midsem_dump.txt", "w", encoding="utf-8") as f:
    for idx, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            f.write(f"[{idx+1}] {t}\n\n")

print("Saved midsem_dump.txt successfully.")

