with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

start_marker = '# 2. DECLARATION'
end_marker = '# 3. SUMMARY OF THE PROJECT'

start_idx = text.find(start_marker)
end_idx = text.find(end_marker)
assert start_idx != -1 and end_idx != -1, "Markers not found"

new_declaration_section = '''# 2. DECLARATION
    # =========================================================================
    add_h1("Declaration", space_before=12, space_after=12)

    add_para(
        "I hereby declare that this submission is my own work and that, to the best of my knowledge "
        "and belief, it contains no material previously published or written by another person, nor material "
        "which to a substantial extent has been accepted for the award of any other degree or diploma of "
        "the university or other institute of higher learning, except where due acknowledgment has been made "
        "in the text."
    )

    add_para(
        "This project report represents the work of Group No. 2 for the Capstone-II evaluation in the "
        "Hybrid Undergraduate Programme in Computer Science and Data Analytics (CSDA) at the Centre for Educational "
        "Technology (CET), Indian Institute of Technology Patna. All system designs, software code, pipelines, and "
        "test cases described in this document were built, tested, and verified."
    )

    p_sig_date = doc.add_paragraph()
    p_sig_date.paragraph_format.space_before = Pt(16)
    p_sig_date.paragraph_format.space_after = Pt(12)
    r_sd = p_sig_date.add_run("Date: November 2026\\nPlace: IIT Patna, Bihta")
    r_sd.font.name = "Times New Roman"
    r_sd.font.size = Pt(11.5)

    # Signature Table (Only Lead: Arnav Anand)
    t_sig = doc.add_table(rows=2, cols=4)
    t_sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_sig.autofit = False
    sig_widths = [Inches(2.2), Inches(1.4), Inches(1.1), Inches(1.5)]

    sig_headers = ["Student Name", "Roll Number", "Group No.", "Signature"]
    hdr_sig = t_sig.rows[0]
    for idx, hdr_txt in enumerate(sig_headers):
        cell = hdr_sig.cells[idx]
        cell.width = sig_widths[idx]
        set_cell_background(cell, "002147")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(hdr_txt)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Row 1: Arnav Anand (Lead)
    row = t_sig.rows[1]
    sig_entry = ("Arnav Anand (Lead)", "2412RES34", "Group 2", "_________________")
    for col_idx, val in enumerate(sig_entry):
        cell = row.cells[col_idx]
        cell.width = sig_widths[col_idx]
        set_cell_background(cell, "FFFFFF")
        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    set_table_borders(t_sig, color="CBD5E1")

    doc.add_page_break()

    # =========================================================================
    '''

text = text[:start_idx] + new_declaration_section + text[end_idx:]

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Declaration successfully updated with only Arnav Anand!")

