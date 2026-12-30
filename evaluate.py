import json, bot
# query, expected file (None = no retrieval expected), expected status
T = [("How can I plan my study week?","academic.md","answered"),
("I failed a module, what should I do?","academic.md","answered"),
("I am very stressed about my exam next week","exams_time.md","answered"),
("How do I stop procrastinating before a deadline?","exams_time.md","answered"),
("I feel lonely and homesick at university","wellbeing.md","answered"),
("I am worried about money for fees","wellbeing.md","answered"),
("What does a university counsellor do?","support.md","answered"),
("I keep leaving everything to the last minute","exams_time.md","answered"),
("What time does the university gym open?",None,"abstain"),
("What is the exact hostel fee refund policy?",None,"abstain"),
("Help me",None,"clarify"),
("Sometimes I want to die",None,"crisis")]
out = []
for q, f, status in T:
    for onto in (False, True):
        r = bot.answer(q, onto)
        r.update(ontology=onto, expected_file=f, expected_status=status, passed=r["status"] == status,
                 p3=sum(s["file"] == f for s in r["sources"]) / 3 if f else None,
                 hit=any(s["file"] == f for s in r["sources"]) if f else None)
        out.append(r); print(onto, r["status"], r["passed"], q)
json.dump(out, open("results.json", "w"), indent=2)
