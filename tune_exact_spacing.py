with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# 1. In Table 1 (Chapter 2), make cells compact and font 9.5pt so Chapter 2 fits on Page 10
old_t1_setup = '''    for idx, text_h in enumerate(comp_headers):
        cell = hdr_comp.cells[idx]
        cell.width = comp_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=35, bottom=35, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)'''

new_t1_setup = '''    for idx, text_h in enumerate(comp_headers):
        cell = hdr_comp.cells[idx]
        cell.width = comp_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=24, bottom=24, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(text_h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)'''

assert old_t1_setup in text, "old_t1_setup not found"
text = text.replace(old_t1_setup, new_t1_setup)

old_t1_row = '''            set_cell_margins(cell, top=30, bottom=30, left=70, right=70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)'''

new_t1_row = '''            set_cell_margins(cell, top=20, bottom=20, left=60, right=60)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9)'''

assert old_t1_row in text, "old_t1_row not found"
text = text.replace(old_t1_row, new_t1_row)

# Also tighten Table 1 caption space
text = text.replace('add_para("Table 1: Comparison between Existing Joomla CET Website and IITP CET AI Platform", italic=True, space_after=12)',
                    'add_para("Table 1: Comparison between Existing Joomla CET Website and IITP CET AI Platform", italic=True, space_after=4)')

# 2. In Chapter 3, put a clean page break before Section 3.4 so Workflows A, B, C start at top of page, and balance with 3.5 & 3.6
old_ch3_flow = '''    set_table_borders(t_db, color="CBD5E1")
    add_para("Table 3: SQLite Relational Database Schema Design and Key Constraints", italic=True, space_after=12)

    add_h2("3.4 What Happens Behind the Scenes (Workflows A, B, C)")'''

new_ch3_flow = '''    set_table_borders(t_db, color="CBD5E1")
    add_para("Table 3: SQLite Relational Database Schema Design and Key Constraints", italic=True, space_after=6)

    doc.add_page_break()

    add_h2("3.4 What Happens Behind the Scenes (Workflows A, B, C)")'''

assert old_ch3_flow in text, "old_ch3_flow not found"
text = text.replace(old_ch3_flow, new_ch3_flow)

# Also in Table 2 (Chapter 3), compact rows
old_t2_row = '''            set_cell_margins(cell, top=28, bottom=28, left=70, right=70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)'''

new_t2_row = '''            set_cell_margins(cell, top=20, bottom=20, left=60, right=60)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9)'''

if old_t2_row in text:
    text = text.replace(old_t2_row, new_t2_row)

# Also in Table 3 (Database Schema), compact rows
old_t3_row = '''            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)'''

new_t3_row = '''            set_cell_margins(cell, top=24, bottom=24, left=60, right=60)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)'''

if old_t3_row in text:
    text = text.replace(old_t3_row, new_t3_row)

# 3. In Chapter 5, compact Table 4 and Table 5
old_t4_row = '''            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)'''

# Table 4 and Table 5 have similar loop
text = text.replace('add_para("Table 4: Automated Regression Test Suite Summary (53 Tests across 6 Modules)", italic=True, space_after=12)',
                    'add_para("Table 4: Automated Regression Test Suite Summary (53 Tests across 6 Modules)", italic=True, space_after=4)')
text = text.replace('add_para("Table 5: Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", italic=True, space_after=12)',
                    'add_para("Table 5: Comparative Response Latency Benchmarks (Streaming vs. Non-Streaming vs. Cache)", italic=True, space_after=4)')

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Applied exact spacing tuning to build_100_percent_human_report.py!")

