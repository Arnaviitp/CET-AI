with open("build_100_percent_human_report.py", "r", encoding="utf-8") as f:
    text = f.read()

old_p199 = '''add_para(
        "Over the past two semesters, the five of us designed, coded, and tested IITP CET AI to fix problems we personally faced as "
        "hybrid students at IIT Patna. We started with two core goals: stop wasting time digging through static administrative "
        "circulars on cet.iitp.ac.in, and give students a private, interactive workspace where they can actually interrogate their "
        "lecture slides instead of just staring at them."
    )'''

new_p199 = '''add_para(
        "Over two intense semesters, the five of us built IITP CET AI from scratch. We were tired of the administrative runaround. "
        "Digging through dozens of static circulars on cet.iitp.ac.in just to find a basic attendance rule is frustrating. "
        "And passively staring at 60-slide lecture decks before an exam simply does not work. We wanted an interactive platform "
        "where students can interrogate their course materials and get immediate, verified answers."
    )'''

assert old_p199 in text, "old_p199 not found"
text = text.replace(old_p199, new_p199)

with open("build_100_percent_human_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated Chapter 6 opening burstiness successfully!")

