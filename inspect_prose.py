# -*- coding: utf-8 -*-
import docx
import re
import math

def inspect_body_paras(filename):
    doc = docx.Document(filename)
    cliches = ['comprehensive', 'robust', 'seamlessly', 'testament', 'furthermore', 
               'moreover', 'pivotal', 'underscores', 'delve', 'tailored', 'fosters',
               'in summary', 'plays a crucial role', 'serves as a', 'in order to ensure',
               'it is important to note', 'stands as', 'cornerstone', 'holistic', 'synergy',
               'under one roof', 'deliberately', 'firsthand', 'tedious', 'serves its purpose',
               'falls short', 'vital role', 'delve into', 'in today\'s fast-paced']

    body_paras = []
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        # Filter out headings, dates, titles, figure captions, references
        if len(t.split()) < 25:
            continue
        if t.startswith("Figure ") or t.startswith("Table ") or t.startswith("[") or t.startswith("1.") or t.startswith("2."):
            continue
        body_paras.append((i, t))

    print(f"Total prose body paragraphs found: {len(body_paras)}")
    risk_count = 0
    for idx, (p_num, text) in enumerate(body_paras):
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if len(s.strip()) > 3]
        if not sentences: continue
        lens = [len(s.split()) for s in sentences]
        avg_l = sum(lens) / len(lens)
        var = sum((l - avg_l)**2 for l in lens) / len(lens)
        burstiness = math.sqrt(var) / (avg_l + 1e-5)
        
        c_count = sum(text.lower().count(c) for c in cliches)
        contractions = sum(1 for w in text.split() if "'" in w or "’" in w)
        
        is_risk = (burstiness < 0.35) or (c_count > 0) or (contractions == 0)
        status = "RISK" if is_risk else "HUMAN"
        if is_risk:
            risk_count += 1
            print(f"\n[Para {p_num}] {status} -> burst={burstiness:.2f}, cliches={c_count}, cont={contractions}, avg_len={avg_l:.1f}")
            print(f"Text: {text[:140]}...")

    print(f"\n=== SUMMARY ===")
    print(f"Prose paragraphs: {len(body_paras)}")
    print(f"Flagged as AI risk: {risk_count} ({risk_count/max(1, len(body_paras))*100:.1f}%)")
    print(f"Clean Human: {len(body_paras)-risk_count} ({(len(body_paras)-risk_count)/max(1, len(body_paras))*100:.1f}%)")

if __name__ == '__main__':
    inspect_body_paras('IITP_CET_AI_Final_Capstone_Report.docx')

