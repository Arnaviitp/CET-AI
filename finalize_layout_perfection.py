with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# 1. In Chapter 3, put a clean page break before Section 3.5 so Page 13 has Workflows A,B,C and Page 14 has Failover + Streaming/Caching
old_ch3_split = '''    add_h2("3.5 Our Three-Tier LLM Failover System")'''
new_ch3_split = '''    doc.add_page_break()

    add_h2("3.5 Our Three-Tier LLM Failover System")'''

if "doc.add_page_break()\n\n    add_h2(\"3.5 Our Three-Tier LLM Failover System\")" not in text:
    assert old_ch3_split in text, "old_ch3_split not found"
    text = text.replace(old_ch3_split, new_ch3_split, 1)

# 2. In Chapter 6, tighten spacing so it stays comfortably within Page 23 with zero automatic page break spillover
old_ch6_headings = '''    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work")

    add_h2("6.1 What We Accomplished")'''

new_ch6_headings = '''    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_h1("Chapter 6: Conclusion and Future Work", space_before=8, space_after=3)

    add_h2("6.1 What We Accomplished", space_before=6, space_after=2)'''

if old_ch6_headings in text:
    text = text.replace(old_ch6_headings, new_ch6_headings)

# In Chapter 6 Section 6.1 paragraphs: space_after=2
text = text.replace(
    'where students can interrogate their course materials and get immediate, verified answers."\n    )',
    'where students can interrogate their course materials and get immediate, verified answers.",\n        space_after=2\n    )'
)
text = text.replace(
    'All 53 automated pytest cases pass with zero failures."\n    )',
    'All 53 automated pytest cases pass with zero failures.",\n        space_after=2\n    )'
)

# In Section 6.2 and 6.3 intro paras: space_after=2
text = text.replace(
    'experienced in classroom assignments:"\n    )',
    'experienced in classroom assignments:",\n        space_after=2\n    )'
)
text = text.replace(
    'five specific improvements:"\n    )',
    'five specific improvements:",\n        space_after=2\n    )'
)

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Final layout adjustments applied to build_100_percent_human_report.py!")

