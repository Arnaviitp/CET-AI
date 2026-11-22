with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.rfind('add_h2("6.2 What We Learned')
print(text[idx-50:idx+1200])

