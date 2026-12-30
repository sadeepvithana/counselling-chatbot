# Counselling Support Chatbot (CW-01)
Ontology-enhanced RAG chatbot for undergraduate support, running locally with Ollama.
It gives preliminary information only, not diagnosis or therapy.

## Setup
Requires Python 3.10+ and [Ollama](https://ollama.com).

    ollama pull llama3.2:3b
    ollama pull nomic-embed-text
    pip install -r requirements.txt

## Run
    python -m streamlit run app.py

## Test
    python evaluate.py

This runs 12 queries with and without the ontology and writes `results.json`.

## Files
- `bot.py`: retrieval, ontology reasoning and generation
- `app.py`: chat interface
- `ontology.ttl`: classes, relationships and instances
- `kb/`: general guidance documents (not official university policy)
- `evaluate.py`: test queries
- `report.py`: builds the PDF report
- `evidence/`: screenshots

## Settings
The environment variable `THRESHOLD` (default 0.55) sets when the bot says it has no reliable information.
