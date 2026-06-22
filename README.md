# RxGraph — Drug Interaction Knowledge Graph

A full-stack portfolio project: NLP-based drug name matching + NetworkX knowledge graph
for visualizing drug interaction networks.

## Features
- **80 drugs** (generic + brand names) across 43 drug classes
- **68 clinically curated interactions** (major / moderate / minor)
- **Fuzzy NLP search** — type brand names or misspellings: Tylenol, Coumadin, Xanax, Asprin
- **Pair check** — severity level, mechanism, explanation, recommendation
- **Knowledge-graph bridge inference** — indirect risk via shared interaction neighbors
- **Interactive vis-network graph** — ego subgraphs + class filter
- Dark clinical-monitor UI with animated ECG strip and glowing grid background

## Stack
- **Backend**: Python 3 / Flask / NetworkX / RapidFuzz
- **Frontend**: Vanilla JS + vis-network 9 (CDN)
- **Dataset**: DrugBank/FDA-style, hand-curated for demo/portfolio use

> ⚠️ NOT a clinical decision-support tool. For educational/portfolio purposes only.
> Always consult a pharmacist or physician for real drug interaction guidance.

## Setup ;;

```bash
# 1. Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate dataset (only needed once; files are already included)
python3 gen_data.py

# 4. Run the app
python3 app.py
# Open http://localhost:5050 in your browser
```

## Project structure

```
drug-interaction-checker/
├── app.py              Flask backend + API routes
├── graph_engine.py     NetworkX knowledge graph (build + query + visualization payload)
├── nlp_match.py        RapidFuzz NLP drug-name resolver + autocomplete
├── gen_data.py         One-shot dataset generator (writes data/*.json)
├── requirements.txt
├── data/
│   ├── drugs.json      80 drugs (id, name, brands, class, description)
│   └── interactions.json  68 interactions (pair, severity, mechanism, explanation, recommendation)
├── templates/
│   └── index.html      Jinja2 template
└── static/
    ├── css/style.css   Dark clinical-monitor theme
    └── js/main.js      Autocomplete + checker + vis-network graph
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Main UI |
| GET | `/api/search?q=...` | Fuzzy drug name autocomplete |
| GET | `/api/check?a=...&b=...` | Interaction check for a pair |
| GET | `/api/graph` | Full knowledge graph (nodes + edges) |
| GET | `/api/graph/<drug_id>` | Ego graph for one drug |
| GET | `/api/graph/class/<name>` | Subgraph for a drug class |
| GET | `/api/classes` | List of all drug classes |
| GET | `/api/stats` | Dataset summary stats |
