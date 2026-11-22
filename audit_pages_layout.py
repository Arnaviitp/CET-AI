import fitz

doc = fitz.open("IITP_CET_AI_Final_Capstone_Report.pdf")
print("Total Pages:", len(doc))

for i, page in enumerate(doc):
    text = page.get_text()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    first_few = " | ".join(lines[:3]) if lines else "(EMPTY)"
    last_few = " | ".join(lines[-3:]) if lines else "(EMPTY)"
    print(f"\n=== PAGE {i+1} ({len(lines)} lines, {len(text)} chars) ===")
    print(f"  Top   : {first_few[:100]}")
    print(f"  Bottom: {last_few[:100]}")

