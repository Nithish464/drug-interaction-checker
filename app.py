"""
app.py
Flask backend for the Drug Interaction Checker.

Endpoints:
  GET  /                          -> main UI
  GET  /api/search?q=...          -> autocomplete suggestions (NLP fuzzy match)
  GET  /api/check?a=...&b=...     -> interaction severity + explanation for a pair
  GET  /api/graph                 -> full knowledge graph (nodes + edges)
  GET  /api/graph/<drug_id>       -> ego graph centered on one drug
  GET  /api/classes               -> list of drug classes (for filter UI)
  GET  /api/graph/class/<name>    -> subgraph for one drug class
  GET  /api/stats                 -> dataset summary stats
"""
from flask import Flask, jsonify, render_template, request

from graph_engine import InteractionGraph
from nlp_match import DrugMatcher

app = Flask(__name__)

graph = InteractionGraph()
matcher = DrugMatcher()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "")
    if len(q.strip()) < 2:
        return jsonify([])
    results = matcher.autocomplete(q, limit=8)
    return jsonify(results)


@app.route("/api/check")
def api_check():
    raw_a = request.args.get("a", "")
    raw_b = request.args.get("b", "")

    if not raw_a or not raw_b:
        return jsonify({"status": "error", "message": "Both drug_a and drug_b are required."}), 400

    drug_a_id, score_a = matcher.resolve(raw_a)
    drug_b_id, score_b = matcher.resolve(raw_b)

    if not drug_a_id:
        return jsonify({"status": "error", "message": f'Could not match "{raw_a}" to a known drug.'}), 404
    if not drug_b_id:
        return jsonify({"status": "error", "message": f'Could not match "{raw_b}" to a known drug.'}), 404

    result = graph.check_pair(drug_a_id, drug_b_id)
    result["match_confidence"] = {"drug_a": score_a, "drug_b": score_b}

    if result["status"] in ("direct", "indirect", "none_known"):
        result["visualization"] = graph.pair_graph_json(drug_a_id, drug_b_id)

    return jsonify(result)


@app.route("/api/graph")
def api_graph():
    return jsonify(graph.full_graph_json())


@app.route("/api/graph/<drug_id>")
def api_graph_for_drug(drug_id):
    drug_id = drug_id.lower()
    if drug_id not in graph.by_id:
        return jsonify({"status": "error", "message": "Unknown drug id."}), 404
    return jsonify(graph.ego_graph_json(drug_id, radius=1, highlight=[drug_id]))


@app.route("/api/classes")
def api_classes():
    return jsonify(graph.stats()["drug_classes"])


@app.route("/api/graph/class/<path:drug_class>")
def api_graph_for_class(drug_class):
    return jsonify(graph.class_graph_json(drug_class))


@app.route("/api/stats")
def api_stats():
    return jsonify(graph.stats())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
