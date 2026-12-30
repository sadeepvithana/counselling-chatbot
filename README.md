# Counselling chatbot (CW-01)
1. Install Ollama (ollama.com) and Python 3.10+.
2. `ollama pull llama3.2:3b` and `ollama pull nomic-embed-text`
3. `pip install -r requirements.txt`
4. `streamlit run app.py`
5. `python evaluate.py` writes results.json.
6. Save screenshots as evidence/E1.png to E8.png.
7. Write your own analysis.txt: which tests failed or gave weak answers, and why.
8. Set NAME and REPO in report.py, then `python report.py`. Check it is 25 pages or fewer.

If the abstention tests fail, tune THRESHOLD, rerun, and report the change.
