import re

with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Optimize Table 1 (Chapter 2) so it fits on Page 10 cleanly
old_t1_padding = '''    for idx, text in enumerate(comp_headers):
        cell = hdr_comp.cells[idx]
        cell.width = comp_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)'''

new_t1_padding = '''    for idx, text_h in enumerate(comp_headers):
        cell = hdr_comp.cells[idx]
        cell.width = comp_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)'''

assert old_t1_padding in text, "old_t1_padding not found"
text = text.replace(old_t1_padding, new_t1_padding)

old_t1_row_pad = '''            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)'''
new_t1_row_pad = '''            set_cell_margins(cell, top=30, bottom=30, left=70, right=70)'''
text = text.replace(old_t1_row_pad, new_t1_row_pad)

# 2. Optimize Table 2 (Chapter 3) padding so it fits completely on its page
old_t2_pad = '''        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)'''
new_t2_pad = '''        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)'''
text = text.replace(old_t2_pad, new_t2_pad)

old_t2_row_pad = '''            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)'''
new_t2_row_pad = '''            set_cell_margins(cell, top=28, bottom=28, left=70, right=70)'''
text = text.replace(old_t2_row_pad, new_t2_row_pad)

# 3. Optimize Table 3 (Database Schema) padding
old_t3_pad = '''    for idx, text in enumerate(db_headers):
        cell = hdr_db.cells[idx]
        cell.width = db_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)'''

new_t3_pad = '''    for idx, text_h in enumerate(db_headers):
        cell = hdr_db.cells[idx]
        cell.width = db_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)'''

if old_t3_pad in text:
    text = text.replace(old_t3_pad, new_t3_pad)

# 4. Optimize Table 4 (Automated Tests) padding in Chapter 5
old_t4_pad = '''    for idx, text in enumerate(test_headers):
        cell = hdr_test.cells[idx]
        cell.width = test_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)'''

new_t4_pad = '''    for idx, text_h in enumerate(test_headers):
        cell = hdr_test.cells[idx]
        cell.width = test_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)'''

if old_t4_pad in text:
    text = text.replace(old_t4_pad, new_t4_pad)

# 5. Optimize Table 5 (Latency Benchmarks) padding in Chapter 5
old_t5_pad = '''    for idx, text in enumerate(perf_headers):
        cell = hdr_perf.cells[idx]
        cell.width = perf_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)'''

new_t5_pad = '''    for idx, text_h in enumerate(perf_headers):
        cell = hdr_perf.cells[idx]
        cell.width = perf_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)'''

if old_t5_pad in text:
    text = text.replace(old_t5_pad, new_t5_pad)

# 6. Ensure Chapter 5 and Chapter 6 bullets have compact spacing so they don't orphan 8 lines and 5 lines
with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Applied layout optimizations to build_100_percent_human_report.py!")

