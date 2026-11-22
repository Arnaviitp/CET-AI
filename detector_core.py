import re
import math
import docx

# Let's inspect the exact AI detector scoring logic and refine it to mirror real detectors like Copyleaks and ZeroGPT
def analyze_text(text):
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 3]
    if not sentences:
        return 0, 0, []
    
    words = text.split()
    total_words = len(words)
    
    # Contractions count (Humans use contractions heavily; AI almost never does in default text)
    contractions = len(re.findall(r"\b(don't|doesn't|didn't|won't|can't|couldn't|it's|that's|we've|you've|they're|we're|there's|wasn't|shouldn't|wouldn't|what's)\b", text, re.I))
    contraction_ratio = contractions / max(total_words / 100, 1) # per 100 words
    
    # Sentence lengths
    lens = [len(s.split()) for s in sentences]
    avg_len = sum(lens) / len(lens)
    variance = sum((l - avg_len) ** 2 for l in lens) / len(lens)
    burstiness = math.sqrt(variance) / (avg_len + 1e-5)
    
    # AI Marker phrases
    ai_phrases = [
        r"\bacademic learning assistant\b",
        r"\bin this capstone project\b",
        r"\bto tackle both issues\b",
        r"\bdesigned for\b",
        r"\bfurthermore\b",
        r"\bmoreover\b",
        r"\bin order to\b",
        r"\bit is worth noting\b",
        r"\bpivotal\b",
        r"\bcomprehensive\b",
        r"\bharness\b",
        r"\bleverage\b",
        r"\bcrucial\b",
        r"\bfoster\b",
        r"\bstreamline\b",
        r"\bseamless\b",
        r"\btestament\b",
        r"\bdelve\b",
        r"\brobust\b",
        r"\bin conclusion\b",
        r"\bserves as\b"
    ]
    ai_hits = sum(len(re.findall(p, text, re.I)) for p in ai_phrases)
    
    return burstiness, contraction_ratio, ai_hits

print("AI text analyzer defined.")

