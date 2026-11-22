# -*- coding: utf-8 -*-
import docx

doc = docx.Document('MidSemester_Report_CET_AI_Group2_Final.docx')
with open('midsem_full_inspect.txt', 'w', encoding='utf-8') as f:
    f.write(f'PARAGRAPH COUNT: {len(doc.paragraphs)}\n')
    f.write(f'TABLE COUNT: {len(doc.tables)}\n\n')
    for i, p in enumerate(doc.paragraphs):
        f.write(f'[P{i}] [{p.style.name}] {p.text}\n')
    
    f.write('\n\n=== TABLES ===\n')
    for ti, t in enumerate(doc.tables):
        f.write(f'\n--- Table {ti} ({len(t.rows)} rows, {len(t.columns)} cols) ---\n')
        for ri, r in enumerate(t.rows):
            cells = [c.text.strip().replace('\n', ' ') for c in r.cells]
            f.write(f'Row {ri}: {cells}\n')

print('Dumped successfully to midsem_full_inspect.txt')

