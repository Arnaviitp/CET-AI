with open("FINAL_REPORT_REVIEW.md", "r", encoding="utf-8") as f:
    text = f.read()

replacements = {
    "\xd7": "x",
    "\u2014": " - ",
    "\u2013": "-",
    "\u2194": " <-> ",
    "\u2022": "- ",
    "\xe9": "e",
    "\xfc": "u",
    "\xed": "i",
    "\xe4": "a",
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"'
}

for k, v in replacements.items():
    text = text.replace(k, v)

with open("FINAL_REPORT_REVIEW.md", "w", encoding="utf-8") as f:
    f.write(text)

print("FINAL_REPORT_REVIEW.md cleaned successfully.")
