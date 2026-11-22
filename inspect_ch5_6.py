import fitz

doc = fitz.open("IITP_CET_AI_Final_Capstone_Report.pdf")

for p_num in range(23, len(doc)): # pages 24 to 29
    print(f"\n================ PAGE {p_num+1} ================")
    print(doc[p_num].get_text())

