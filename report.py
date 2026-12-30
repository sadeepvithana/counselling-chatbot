import json, os, glob
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from xml.sax.saxutils import escape
NAME, INDEX, REPO = "SADEEP WITHANA", "D/BCE/24/0013", "https://github.com/sadeepvithana/counselling-chatbot"
assert "YOUR" not in NAME and REPO.startswith("http"), "Set NAME and REPO in report.py"
R = json.load(open("results.json"))
S = getSampleStyleSheet(); story = []
def H(t): story.append(Paragraph(t, S["Heading2"]))
def P(t): story.append(Paragraph(t, S["BodyText"]))
def table(rows):
    t = Table([[Paragraph(escape(str(c)), S["BodyText"]) for c in r] for r in rows], repeatRows=1)
    t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.5,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP")])); story.append(t)
FIG = {"E1":"Working chatbot interface with a query and response","E2":"Ollama model running locally (ollama list, ollama ps)",
"E3":"Knowledge base documents and chunks","E4":"Retrieved passages with similarity scores","E5":"Ontology classes and relationships",
"E6":"Ontology effect on resource selection","E7":"End-to-end flow from query to generation","E8":"Evaluation, abstention and crisis referral"}
n = [0]
WHY = {"E1":"A study planning question gets an answer with file names, the matched concern and the referral.",
"E2":"Both the language model and the embedding model are installed and running locally on the CPU.",
"E3":"The eight chunks are listed with their file and title metadata.",
"E4":"The ontology boost ranks the failed module passage (0.647) above the time management passage (0.689), a first ontology test case.",
"E5":"The Turtle file defines the classes, properties and instances that bot.py loads.",
"E6":"Second ontology test case: with it on, the concern and counsellor referral appear; with it off, both are empty.",
"E7":"The query, generated answer, concern, referral and retrieved passages appear in one view.",
"E8":"All 24 test runs, a correct abstention and the fixed crisis referral."}
def fig(e):
    f = glob.glob(f"evidence/{e}.*"); assert f, f"Missing screenshot evidence/{e}.png"
    im = Image(f[0]); k = min(470/im.imageWidth, 520/im.imageHeight); im.drawWidth, im.drawHeight = im.imageWidth*k, im.imageHeight*k
    n[0] += 1; story.append(KeepTogether([im, Paragraph(f"<i>Figure {n[0]}: {FIG[e]} ({e}). {WHY[e]}</i>", S["BodyText"])]))
story += [Spacer(1,200), Paragraph("Design and Development of an Ontology-Enhanced RAG-Based Counselling Chatbot for Undergraduate Students", S["Title"])]
for t in [NAME, INDEX, "Computer Engineering, KDU", "Natural Language Processing", "January 2027"]: P(t)
story.append(PageBreak())
H("1. Abstract and objectives")
P("Undergraduates need timely, reliable preliminary guidance. This project implements a local chatbot combining retrieval-augmented generation, an Ollama-hosted model and an RDF/OWL ontology. Objectives: answer student questions from a defined knowledge base, show sources, abstain when evidence is weak, refer high-risk cases, and measure the ontology's effect. Outcomes: 11 of 12 queries had the correct status in both modes, and Precision@3 rose from 0.46 without the ontology to 0.62 with it.")
H("2. Requirements and architecture")
P("Requirements: natural-language interface, local inference, grounded answers, source display, clarification, abstention and crisis referral.")
table([["Stage","Component"],["1 Query","Streamlit chat input"],["2 Ontology","rdflib keyword linking, relationship traversal, crisis check"],["3 Retrieval","Cosine similarity over embeddings, ontology boost"],["4 Context","Top 3 chunks, concerns, referrals"],["5 Generation","Ollama chat with safety instructions"],["6 Response","Answer, sources, status, referrals"]])
H("3. Knowledge base and RAG")
P("Four Markdown documents hold general guidance written for this project. They are not official university policy. Each heading forms one chunk, which keeps one topic together; file name and title are kept as metadata. Chunks and queries are embedded with nomic-embed-text using document and query prefixes, normalised, and held in an in-memory NumPy index, which is adequate for a corpus this small. The top three chunks are used. If the best raw similarity is below the threshold (0.55 by default) the system abstains.")
table([["File","Chunk"]]+[[os.path.basename(f), l[2:].strip()] for f in sorted(glob.glob("kb/*.md")) for l in open(f) if l.startswith("# ")])
fig("E3"); fig("E4")
H("4. Ollama integration")
P(f"The generator is {os.getenv('LLM','llama3.2:3b')}, chosen as a small model that suits a laptop. The Python ollama client calls the local server for embeddings and chat at temperature 0.2 to reduce variation. No query is sent to a cloud service.")
fig("E2")
H("5. Agent ontology")
P("StudentConcern has AcademicConcern and WellbeingConcern subclasses; CrisisConcern specialises WellbeingConcern. GuidanceDocument and ReferralService specialise SupportResource. hasConcern links a Student to a concern; supportedBy, recommendsResource and requiresReferral link concerns to resources. Properties are label (title), comment (description), sourceFile (source), keyword and eligibility. hasConcern is modelled but no student instances are stored, for privacy.")
table([["Concern","Recommends","Referral or support"],["Study difficulty","Academic guide","Academic advisor"],["Exam stress","Exam and time guide","Counsellor"],["Time management","Exam and time guide","-"],["Adjustment","Wellbeing guide","Counsellor"],["Financial","Wellbeing guide","-"],["Service query","Support services","-"],["Self-harm risk","Support services","Helpline 1926 (required)"]])
story.append(Image("diagram.png", 470, 250)); P("<i>Ontology class diagram. recommendsResource is a sub-property of supportedBy.</i>")
fig("E5")
H("6. Implementation and integration")
P("bot.py holds the pipeline, app.py the interface. Concepts matched by keyword are traversed in the graph to find recommended source files, which receive a 0.1 ranking boost, and referral services, which are added to the prompt. The abstention test uses the unboosted score so the ontology cannot force an answer. Crisis cases bypass the model and return a fixed message.")
for e in ("E1","E6","E7"): fig(e)
H("7. Testing and evaluation")
P("Twelve fictional queries were run with and without the ontology. Metrics: status accuracy (answered, abstain, clarify, crisis), hit rate and Precision@3 against one expected file per query. The safety rule stays on in both modes. Each file has two chunks, so Precision@3 cannot exceed 0.67.")
rows = [["Mode","Status accuracy","Hit@3","Precision@3"]]
for o,name in ((False,"Plain RAG"),(True,"Ontology RAG")):
    x=[r for r in R if r["ontology"]==o]; y=[r for r in x if r["p3"] is not None and r["sources"]]
    rows.append([name, f"{sum(r['passed'] for r in x)}/{len(x)}", f"{sum(r['hit'] for r in y)}/{len(y)}", f"{sum(r['p3'] for r in y)/max(len(y),1):.2f}"])
table(rows); story.append(Spacer(1,8))
table([["Query (ontology on)","Expected","Actual","Top source"]]+[[r["query"],r["expected_status"],r["status"],r["sources"][0]["file"] if r["sources"] else "-"] for r in R if r["ontology"]])
P("Precision@3 rose from 0.46 to 0.62 with the ontology. This is partly expected, because the boost favours the files the ontology maps to each concern.")
H("Failure analysis and limitations")
assert os.path.exists("analysis.txt"), "Write analysis.txt after reading results.json"
for t in open("analysis.txt", encoding="utf-8").read().split("\n\n"): P(escape(t))
P("Limitations: small self-written corpus; keyword matching misses paraphrases and negation, including in crisis detection; answer faithfulness is not automatically measured; small test set.")
fig("E8")
H("8. Privacy, ethics and safety")
P("The app does not save chats and uses a local model. Test cases are fictional. The bot states it is not a diagnosis or therapy, abstains on weak evidence and refers crisis messages to human help. It is a prototype and should not be deployed without review by qualified counsellors.")
H("9. Conclusion and future work")
P("The system integrates ontology reasoning, retrieval and local generation. Future work: verified university documents, embedding-based concept and crisis detection, Sinhala and Tamil support, and a larger human-rated evaluation.")
H("10. References and evidence links")
for t in ["Lewis, P. et al. (2020) Retrieval-augmented generation for knowledge-intensive NLP tasks. NeurIPS.","Ollama documentation: https://github.com/ollama/ollama","RDFLib documentation: https://rdflib.readthedocs.io","W3C (2012) OWL 2 Web Ontology Language overview."]: P(t)
for label,path in [("Source code",""),("Ontology file","/blob/main/ontology.ttl"),("Knowledge base","/tree/main/kb"),("Test results","/blob/main/results.json"),("README","/blob/main/README.md")]:
    P(f'<a href="{REPO}{path}" color="blue">{label}</a>')
P("AI assistance: a generative AI tool (Claude) was used to draft code, knowledge-base text and report text; the author ran, checked and tested the system.")
SimpleDocTemplate("CW01_Report.pdf").build(story, onFirstPage=lambda c,d:None, onLaterPages=lambda c,d:c.drawRightString(540,30,str(d.page)))
