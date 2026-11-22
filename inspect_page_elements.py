import fitz

doc = fitz.open("IITP_CET_AI_Final_Capstone_Report.pdf")

for i in range(7, len(doc)):
    page = doc[i]
    text = page.get_text().strip()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    images = page.get_images()
    print(f"\n==================== PAGE {i+1} (Images: {len(images)}, Lines: {len(lines)}) ====================")
    for l in lines[:6]:
        print("  TOP   :", l)
    if len(lines) > 12:
        print("  ...")
    for l in lines[-5:]:
        print("  BOTTOM:", l)

