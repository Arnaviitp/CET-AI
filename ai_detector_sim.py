import re
import math
from collections import Counter

# Load the current report text from the docx file directly to analyze the exact document
import docx

doc = docx.Document("IITP_CET_AI_Final_Capstone_Report.docx")

paragraphs = [p.text.strip() for p in doc.paragraphs if len(p.text.strip()) > 30]

print(f"Total substantial paragraphs in DOCX: {len(paragraphs)}")

# AI Detection Markers (Predictability, Clichés, Academic Buzzwords, Formulaic Transitions)
AI_PATTERNS = [
    (r"\bacademic learning assistant\b", "academic learning assistant (flagged in screenshot)"),
    (r"\bin this capstone project\b", "in this capstone project (formulaic opening)"),
    (r"\bto tackle both issues\b", "to tackle both issues (predictable transition)"),
    (r"\bdesigned for\b", "designed for (predictable purpose clause)"),
    (r"\bfurthermore\b", "furthermore (AI transition)"),
    (r"\bmoreover\b", "moreover (AI transition)"),
    (r"\bin order to\b", "in order to (wordy filler)"),
    (r"\bit is worth noting\b", "it is worth noting (AI hedge)"),
    (r"\bpivotal\b", "pivotal (AI buzzword)"),
    (r"\bcomprehensive\b", "comprehensive (AI buzzword)"),
    (r"\bharness\b", "harness (AI buzzword)"),
    (r"\bleverage\b", "leverage (AI buzzword)"),
    (r"\bcrucial\b", "crucial (AI buzzword)"),
    (r"\bfoster\b", "foster (AI buzzword)"),
    (r"\bstreamline\b", "streamline (AI buzzword)"),
    (r"\bseamless\b", "seamless (AI buzzword)"),
    (r"\btestament\b", "testament (AI buzzword)"),
    (r"\bdelve\b", "delve (AI buzzword)"),
    (r"\brobust\b", "robust (AI buzzword)"),
    (r"\bin conclusion\b", "in conclusion (formulaic ending)"),
    (r"\bserves as\b", "serves as (AI copula)"),
    (r"\bnot only\b.*?\bbut also\b", "not only ... but also (correlative AI balance)"),
    (r"\baims to\b", "aims to (predictable intent marker)"),
    (r"\bplays an? (important|key|critical) role\b", "plays a role (filler cliché)"),
    (r"\bin the realm of\b", "in the realm of (AI fluff)"),
    (r"\baligns with\b", "aligns with (corporate AI tone)"),
    (r"\butilizing\b", "utilizing (use 'using')"),
    (r"\bfacilitate\b", "facilitate (corporate buzzword)"),
    (r"\bcutting-edge\b", "cutting-edge (marketing buzzword)"),
    (r"\bstate-of-the-art\b", "state-of-the-art (marketing buzzword)")
]

def calculate_burstiness(text):
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 5]
    if len(sentences) < 2:
        return 1.0  # low burstiness
    lengths = [len(s.split()) for s in sentences]
    avg_len = sum(lengths) / len(lengths)
    variance = sum((l - avg_len) ** 2 for l in lengths) / len(lengths)
    std_dev = math.sqrt(variance)
    # Burstiness metric: std_dev / (avg_len + 1e-5)
    # Human text usually has burstiness > 0.45; AI text is often < 0.35
    return std_dev / avg_len if avg_len > 0 else 0

def score_paragraph(para):
    score = 0 # 0 = 100% human, 100 = 100% AI
    reasons = []

    # Check pattern matches
    for pattern, name in AI_PATTERNS:
        matches = re.findall(pattern, para, re.IGNORECASE)
        if matches:
            score += len(matches) * 15
            reasons.append(name)

    # Check burstiness
    burst = calculate_burstiness(para)
    if burst < 0.25 and len(para.split()) > 40:
        score += 25
        reasons.append(f"flat sentence cadence (burstiness={burst:.2f})")

    # Check passive / academic predictability
    words = para.lower().split()
    total_words = len(words)
    first_person_count = sum(1 for w in words if w in ['we', 'our', 'us', 'i', 'my'])
    first_person_ratio = first_person_count / max(total_words, 1)

    if first_person_ratio == 0 and total_words > 35:
        score += 15
        reasons.append("zero first-person perspective (detached passive tone)")

    # Cap score at 100
    ai_pct = min(100, score)
    human_pct = 100 - ai_pct
    return ai_pct, human_pct, reasons, burst

print("\n================ AI DETECTOR AUDIT REPORT ================\n")
flagged_paras = []
total_ai_score = 0

for i, p in enumerate(paragraphs):
    ai_pct, human_pct, reasons, burst = score_paragraph(p)
    total_ai_score += ai_pct
    if ai_pct > 20:
        flagged_paras.append((i+1, ai_pct, human_pct, reasons, p))

overall_ai_pct = total_ai_score / len(paragraphs) if paragraphs else 0
overall_human_pct = 100 - overall_ai_pct

print(f"Overall AI Detection Estimate: {overall_ai_pct:.1f}% AI Content | {overall_human_pct:.1f}% Human Written")
print(f"Flagged Paragraphs (>20% AI probability): {len(flagged_paras)} / {len(paragraphs)}\n")

for idx, ai_pct, human_pct, reasons, p in flagged_paras:
    print(f"--- Paragraph {idx} [Score: {ai_pct}% AI / {human_pct}% Human] ---")
    print(f"Flags: {', '.join(reasons)}")
    print(f"Snippet: {p[:140]}...\n")

