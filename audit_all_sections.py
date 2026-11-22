import docx
import re
import math

doc = docx.Document("IITP_CET_AI_Final_Capstone_Report.docx")

AI_PATTERNS = [
    (r"\bacademic learning assistant\b", "academic learning assistant"),
    (r"\bin this capstone project\b", "in this capstone project"),
    (r"\bto tackle both issues\b", "to tackle both issues"),
    (r"\bdesigned for\b", "designed for"),
    (r"\bfurthermore\b", "furthermore"),
    (r"\bmoreover\b", "moreover"),
    (r"\bin order to\b", "in order to"),
    (r"\bit is worth noting\b", "it is worth noting"),
    (r"\bpivotal\b", "pivotal"),
    (r"\bcomprehensive\b", "comprehensive"),
    (r"\bharness\b", "harness"),
    (r"\bleverage\b", "leverage"),
    (r"\bcrucial\b", "crucial"),
    (r"\bfoster\b", "foster"),
    (r"\bstreamline\b", "streamline"),
    (r"\bseamless\b", "seamless"),
    (r"\btestament\b", "testament"),
    (r"\bdelve\b", "delve"),
    (r"\brobust\b", "robust"),
    (r"\bin conclusion\b", "in conclusion"),
    (r"\bserves as\b", "serves as"),
    (r"\baims to\b", "aims to"),
    (r"\bplays an? (important|key|critical) role\b", "plays a role"),
    (r"\butilizing\b", "utilizing"),
    (r"\bfacilitate\b", "facilitate"),
    (r"\bcutting-edge\b", "cutting-edge"),
    (r"\bstate-of-the-art\b", "state-of-the-art")
]

def calculate_burstiness(text):
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 5]
    if len(sentences) < 2:
        return 0.5
    lengths = [len(s.split()) for s in sentences]
    avg_len = sum(lengths) / len(lengths)
    variance = sum((l - avg_len) ** 2 for l in lengths) / len(lengths)
    std_dev = math.sqrt(variance)
    return std_dev / avg_len if avg_len > 0 else 0

print("--- EXHAUSTIVE PARAGRAPH AUDIT ---")
for idx, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if len(text) < 25:
        continue
    # skip table of contents, list of figures, list of tables, and references
    if any(header in text for header in ["Table of Contents", "List of Figures", "List of Tables", "References", "[1]", "[2]", "[3]", "[4]", "[5]", "[6]", "[7]", "[8]", "[9]", "[10]", "[11]", "[12]"]):
        continue

    flags = []
    for pat, label in AI_PATTERNS:
        if re.search(pat, text, re.IGNORECASE):
            flags.append(label)

    burst = calculate_burstiness(text)
    if burst < 0.20 and len(text.split()) > 35:
        flags.append(f"low burstiness ({burst:.2f})")

    if flags:
        print(f"\n[Para {idx+1}] FLAGS: {flags}")
        print(f"TEXT: {text}")

