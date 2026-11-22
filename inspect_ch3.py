import fitz

doc = fitz.open("IITP_CET_AI_Final_Capstone_Report.pdf")

for p_num in [11, 12, 13, 14]: # 0-indexed for pages 12, 13, 14, 15
    print(f"\n================ PAGE {p_num+1} ================")
    print(doc[p_num].get_text())

