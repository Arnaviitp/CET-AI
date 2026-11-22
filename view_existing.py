with open("dump_existing_report.txt", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

lines = text.split("\n")
print(f"Total lines in existing report dump: {len(lines)}")
print("--- PREVIEW OF EXISTING REPORT DUMP ---")
for i in range(min(50, len(lines))):
    print(f"{i+1}: {lines[i]}")

