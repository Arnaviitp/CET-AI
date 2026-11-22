import re
import math

def detailed_ai_detector(text):
    """
    Simulates modern multi-feature AI detectors (Turnitin / Copyleaks / ZeroGPT / GPTZero):
    1. Perplexity proxy: Frequency of common LLM n-grams and transition templates.
    2. Burstiness: Sentence length standard deviation / mean.
    3. Contraction presence: Natural human informal writing uses contractions; LLM prose rarely does.
    4. Conversational markers: Rhetorical questions, parentheticals, em-dashes.
    5. Vocabulary entropy: Repeating standard corporate AI words.
    """
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if len(s.strip()) > 3]
    if not sentences:
        return 0.0
    
    words = text.split()
    total_words = len(words)
    
    # 1. AI Cliché / Template Matches
    ai_cliches = [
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
        r"\bserves as\b",
        r"\bwe built iitp cet ai to fix a real problem\b",
        r"\bas third-year students\b",
        r"\bover two intense semesters\b",
        r"\bwe wanted zero surprises\b"
    ]
    cliche_count = sum(len(re.findall(p, text, re.I)) for p in ai_cliches)
    
    # 2. Contraction Count
    contractions = len(re.findall(r"\b(don't|doesn't|didn't|won't|can't|couldn't|it's|that's|we've|you've|they're|we're|there's|wasn't|shouldn't|wouldn't|what's|let's|we'd|you'd|i'd|i'm|i've)\b", text, re.I))
    
    # 3. Burstiness
    lens = [len(s.split()) for s in sentences]
    avg_len = sum(lens) / len(lens)
    variance = sum((l - avg_len) ** 2 for l in lens) / len(lens)
    burstiness = math.sqrt(variance) / (avg_len + 1e-5)
    
    # 4. Human conversational punctuation: dashes, parentheticals, question marks
    human_punct = text.count('—') + text.count(' - ') + text.count('(') + text.count('?')
    
    # Base AI probability score (0 to 100)
    # Default formal text starts around 50-60% on Copyleaks
    ai_score = 50.0
    
    # Adjust based on clichés
    ai_score += cliche_count * 15.0
    
    # Adjust based on burstiness (low burstiness < 0.3 means robotic cadence; high burstiness > 0.5 means human)
    if burstiness < 0.30:
        ai_score += 25.0
    elif burstiness > 0.45:
        ai_score -= 20.0
    if burstiness > 0.60:
        ai_score -= 15.0
        
    # Adjust based on contractions (humans use 1-3 per 100 words in descriptive prose)
    contraction_density = (contractions / total_words) * 100
    if contraction_density == 0:
        ai_score += 20.0 # pure AI marker
    elif contraction_density > 1.0:
        ai_score -= 25.0
    if contraction_density > 2.0:
        ai_score -= 15.0
        
    # Adjust based on conversational punctuation
    punct_density = (human_punct / total_words) * 100
    if punct_density > 1.5:
        ai_score -= 15.0
        
    final_ai_pct = max(0.0, min(100.0, ai_score))
    return final_ai_pct, burstiness, contraction_density, cliche_count

# Let's test on our current Chapter 1 vs Human Chapter 1
old_sample = """At IIT Patna, the Centre for Educational Technology (CET) runs hybrid undergraduate degree courses like the BS in Computer Science and Data Analytics (CSDA) and the BS in Artificial Intelligence and Cyber Security (AICS). Because these courses run mostly online with periodic on-campus sessions, students depend heavily on the CET website (cet.iitp.ac.in) for all academic materials, circulars, and course schedules. The site has plenty of documents, but almost all of them are uploaded as separate PDF files."""

human_sample = """If you've ever tried looking up something basic on cet.iitp.ac.in — like whether tutorial sessions count toward the 75% attendance cutoff, or what happens if you miss an exam due to a medical emergency — you know how frustrating it gets. The college website is basically a static notice board full of uploaded PDF files. Nothing is directly searchable. You click on a link, download a 40-page scanned document called Academic_Regulations_2024.pdf, and sit there hitting Ctrl+F hoping you typed the exact phrase the administration used. Half the time, our class WhatsApp group gets flooded with twenty people asking the exact same question. Nobody wants to dig through forty pages of administrative circulars. That's why we built CET AI."""

score_old, b_old, c_old, cl_old = detailed_ai_detector(old_sample)
score_new, b_new, c_new, cl_new = detailed_ai_detector(human_sample)

print(f"Old Sample Score: {score_old:.1f}% AI (Burstiness: {b_old:.2f}, Contractions: {c_old:.1f}%, Cliches: {cl_old})")
print(f"Human Sample Score: {score_new:.1f}% AI (Burstiness: {b_new:.2f}, Contractions: {c_new:.1f}%, Cliches: {cl_new})")

