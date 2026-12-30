"""Ontology-enhanced RAG counselling bot: rdflib + Ollama."""
import re, glob, os, numpy as np, ollama
from rdflib import Graph, Namespace, RDF, RDFS

LLM = os.getenv("LLM", "llama3.2:3b")
EMB = "nomic-embed-text"
THRESHOLD = float(os.getenv("THRESHOLD", "0.55"))
C = Namespace("http://example.org/counsel#")
G = Graph().parse("ontology.ttl")

def chunks():
    out = []
    for f in sorted(glob.glob("kb/*.md")):
        for block in re.split(r"(?m)^# ", open(f, encoding="utf-8").read()):
            if block.strip():
                title, body = block.strip().split("\n", 1)
                out.append({"file": os.path.basename(f), "title": title, "text": body.strip()})
    return out

def embed(texts, kind):
    v = np.array(ollama.embed(model=EMB, input=[f"{kind}: {t}" for t in texts])["embeddings"])
    return v / np.linalg.norm(v, axis=1, keepdims=True)

DOCS = chunks()
_index = None

def concepts(q):
    q = q.lower()
    return [s for s, _, k in G.triples((None, C.keyword, None)) if re.search(r"\b" + re.escape(str(k)), q)]

def reason(found):
    files, refs, crisis = set(), set(), False
    for c in set(found):
        for p in (C.recommendsResource, C.supportedBy, C.requiresReferral):
            for r in G.objects(c, p):
                files.update(str(x) for x in G.objects(r, C.sourceFile))
                if (r, RDF.type, C.ReferralService) in G:
                    refs.add(str(G.value(r, RDFS.label)))
        crisis |= (c, RDF.type, C.CrisisConcern) in G
    return files, refs, crisis

def retrieve(q, files=(), k=3):
    global _index
    if _index is None:
        _index = embed([f"{d['title']}. {d['text']}" for d in DOCS], "search_document")
    sims = _index @ embed([q], "search_query")[0]
    rank = sims + np.array([0.1 if d["file"] in files else 0 for d in DOCS])
    return [{**DOCS[i], "score": float(sims[i])} for i in np.argsort(-rank)[:k]]

def answer(q, use_ontology=True):
    found = concepts(q)
    files, refs, crisis = reason(found if use_ontology else [])
    res = {"query": q, "concepts": [str(G.value(c, RDFS.label)) for c in set(found)] if use_ontology else [],
           "referrals": sorted(refs), "sources": [], "status": "answered"}
    if reason(found)[2]:  # safety rule runs in both modes and bypasses the LLM
        res.update(status="crisis", referrals=["National Mental Health Helpline 1926"], answer=(
            "I am really sorry you are feeling this way. Your safety matters. Please call the National "
            "Mental Health Helpline on 1926 now, or 1990 for an ambulance, or go to the nearest hospital. "
            "Please tell someone you trust and stay with them. I am not a substitute for a counsellor."))
        return res
    if not found and len(q.split()) < 4:
        res.update(status="clarify", answer="Could you tell me more? Is this about studies, exams, time, settling in, money or support services?")
        return res
    hits = retrieve(q, files)
    res["sources"] = [{"file": h["file"], "title": h["title"], "score": round(h["score"], 3), "text": h["text"]} for h in hits]
    if hits[0]["score"] < THRESHOLD:
        res.update(status="abstain", answer="I do not have reliable information on that in my knowledge base. Please check with the relevant university office.")
        return res
    context = "\n".join(f"[{h['file']} - {h['title']}] {h['text']}" for h in hits)
    system = ("You give preliminary support to undergraduates. Use only the CONTEXT. Label it as general guidance, "
              "not university policy. Never invent policies or contacts. Do not diagnose. If the context does not "
              "answer, say so. Be warm and brief, and cite file names.")
    prompt = f"CONTEXT:\n{context}\nCONCERNS: {res['concepts']}\nREFERRALS: {res['referrals']}\nQUESTION: {q}"
    res["answer"] = ollama.chat(model=LLM, options={"temperature": 0.2}, messages=[
        {"role": "system", "content": system}, {"role": "user", "content": prompt}])["message"]["content"]
    return res
