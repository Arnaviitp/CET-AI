# -*- coding: utf-8 -*-
import docx
import re
import math

def analyze_doc(filename):
    print(f"=== ANALYZING: {filename} ===")
    doc = docx.Document(filename)
    paras = [p.text.strip() for p in doc.paragraphs if len(p.text.strip()) > 40]
    
    cliches = ['comprehensive', 'robust', 'seamlessly', 'testament', 'furthermore', 
               'moreover', 'pivotal', 'underscores', 'delve', 'tailored', 'fosters',
               'in summary', 'plays a crucial role', 'serves as a', 'in order to ensure',
               'it is important to note', 'stands as', 'cornerstone', 'holistic', 'synergy',
               'under one roof', 'deliberately', 'firsthand', 'tedious', 'serves its purpose',
               'falls short', 'vital role', 'delve into', 'in today\'s fast-paced']

    high_risk_count = 0
    total_paras = len(paras)
    
    for idx, p in enumerate(paras):
        sentences = [s.strip() for s in re.split(r'[.!?]+', p) if len(s.strip()) > 3]
        if not sentences:
            continue
        lens = [len(s.split()) for s in sentences]
        avg_l = sum(lens) / len(lens)
        var = sum((l - avg_l)**2 for l in lens) / len(lens)
        burstiness = math.sqrt(var) / (avg_l + 1e-5)
        
        c_count = sum(p.lower().count(c) for c in cliches)
        contractions = sum(1 for w in p.split() if "'" in w or "’" in w)
        
        # Risk criteria for modern detectors (RoBERTa / QuillBot):
        # 1. Burstiness < 0.35 (too uniform)
        # 2. Clichés present
        # 3. Contraction count == 0 on long paras
        # 4. Starting with typical AI transitions ("In this chapter", "Furthermore", "Additionally")
        has_ai_starter = any(p.lower().startswith(s) for s in ["furthermore", "moreover", "in addition", "additionally", "in order to", "as mentioned earlier", "to ensure that", "this chapter presents", "this section details"])
        
        is_risk = (burstiness < 0.35) or (c_count > 0) or (contractions == 0 and len(p.split()) > 35) or has_ai_starter
        
        if is_risk:
            high_risk_count += 1
            if high_risk_count <= 10:
                print(f"[P{idx}] RISK (burst={burstiness:.2f}, cliches={c_count}, cont={contractions}, starter={has_ai_starter})")
                print(f"   Excerpt: {p[:110]}...")

    print(f"\nTotal paragraphs: {total_paras}")
    print(f"High risk paragraphs: {high_risk_count} ({high_risk_count/max(1,total_paras)*100:.1f}%)")
    est_human = max(0, 100 - (high_risk_count / max(1, total_paras) * 100))
    print(f"Estimated Human Score: {est_human:.1f}%\n")

if __name__ == '__main__':
    analyze_doc('IITP_CET_AI_Final_Capstone_Report.docx')

