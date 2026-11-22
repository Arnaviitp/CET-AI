# -*- coding: utf-8 -*-
import re
import math

def audit_py_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract all add_para and add_bullet strings
    paras = re.findall(r'add_para\s*\(\s*(?:doc\s*,\s*)?["\'](.*?)["\']', content, re.DOTALL)
    bullets = re.findall(r'add_bullet\s*\(\s*(?:doc\s*,\s*)?["\'](.*?)["\']', content, re.DOTALL)
    all_texts = paras + bullets
    
    cliches = ['comprehensive', 'robust', 'seamlessly', 'testament', 'furthermore', 
               'moreover', 'pivotal', 'underscores', 'delve', 'tailored', 'fosters',
               'in summary', 'plays a crucial role', 'serves as a', 'in order to ensure',
               'it is important to note', 'stands as', 'cornerstone', 'holistic', 'synergy',
               'under one roof', 'deliberately', 'firsthand', 'tedious', 'serves its purpose',
               'falls short', 'vital role', 'delve into', 'in today\'s fast-paced']

    print(f"Total extracted text blocks: {len(all_texts)}")
    risk_count = 0
    clean_blocks = []
    
    for idx, raw_t in enumerate(all_texts):
        # clean whitespace
        t = re.sub(r'\s+', ' ', raw_t).strip()
        if len(t) < 30: continue
        
        sentences = [s.strip() for s in re.split(r'[.!?]+', t) if len(s.strip()) > 3]
        if not sentences: continue
        lens = [len(s.split()) for s in sentences]
        avg_l = sum(lens) / len(lens)
        var = sum((l - avg_l)**2 for l in lens) / len(lens)
        burstiness = math.sqrt(var) / (avg_l + 1e-5)
        
        c_count = sum(t.lower().count(c) for c in cliches)
        contractions = sum(1 for w in t.split() if "'" in w or "’" in w)
        
        is_risk = (burstiness < 0.30) or (c_count > 0) or (contractions == 0 and len(t.split()) > 30)
        if is_risk:
            risk_count += 1
            if risk_count <= 8:
                print(f"[Block {idx}] RISK (burst={burstiness:.2f}, cliches={c_count}, cont={contractions})")
                print(f"   {t[:100]}...\n")

    print(f"Risk blocks: {risk_count} / {len(all_texts)} ({risk_count/max(1,len(all_texts))*100:.1f}%)")

if __name__ == '__main__':
    audit_py_file('build_authentic_human_report.py')

