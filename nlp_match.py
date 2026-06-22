"""
nlp_match.py
Lightweight NLP layer for drug-name resolution: fuzzy string matching across
generic names, brand names, and drug classes so users can type partial,
misspelled, or brand names and still find the right drug (e.g. "tylenol" ->
acetaminophen, "lipitr" -> atorvastatin).

Uses RapidFuzz (Levenshtein-family scoring in C) when available, falling back
to Python's stdlib difflib so the app still runs with zero extra dependencies.
"""
import json
import os

try:
    from rapidfuzz import fuzz, process
    _HAS_RAPIDFUZZ = True
except ImportError:  # pragma: no cover - fallback path
    import difflib
    _HAS_RAPIDFUZZ = False

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


class DrugMatcher:
    """Builds a searchable index of drug names/aliases and resolves free-text
    queries (search-as-you-type, or a user-typed pair) to canonical drug ids.
    """

    def __init__(self, drugs_path=None):
        drugs_path = drugs_path or os.path.join(DATA_DIR, "drugs.json")
        with open(drugs_path) as f:
            self.drugs = json.load(f)

        self.by_id = {d["id"]: d for d in self.drugs}

        # Flat index: every searchable string -> drug id
        # (generic name, each brand name, and "generic (brand)" combos)
        self._index = []  # list of (display_label, search_text, drug_id)
        for d in self.drugs:
            self._index.append((d["name"], d["name"], d["id"]))
            for brand in d.get("brand_names", []):
                label = f"{brand} ({d['name']})"
                self._index.append((label, brand, d["id"]))

        self._search_texts = [entry[1] for entry in self._index]

    # ---------- public API ----------

    def autocomplete(self, query, limit=8):
        """Return ranked suggestions for a partial query, deduplicated by drug id."""
        query = (query or "").strip()
        if not query:
            return []

        scored = self._score_all(query)
        scored.sort(key=lambda x: x[0], reverse=True)

        seen_ids = set()
        results = []
        for score, (label, _text, drug_id) in scored:
            if score < 40:
                continue
            if drug_id in seen_ids:
                continue
            seen_ids.add(drug_id)
            drug = self.by_id[drug_id]
            results.append({
                "id": drug_id,
                "label": label,
                "name": drug["name"],
                "drug_class": drug["drug_class"],
                "score": round(score, 1),
            })
            if len(results) >= limit:
                break
        return results

    def resolve(self, query):
        """Resolve a single free-text query to the single best-matching drug id.
        Returns (drug_id, confidence_score) or (None, 0) if nothing matches well.
        """
        query = (query or "").strip()
        if not query:
            return None, 0

        # Exact id match (e.g. coming back from a previous autocomplete selection)
        if query.lower() in self.by_id:
            return query.lower(), 100.0

        scored = self._score_all(query)
        if not scored:
            return None, 0
        scored.sort(key=lambda x: x[0], reverse=True)
        best_score, (_label, _text, drug_id) = scored[0]
        if best_score < 45:
            return None, round(best_score, 1)
        return drug_id, round(best_score, 1)

    # ---------- internals ----------

    def _score_all(self, query):
        q = query.lower()
        scored = []
        if _HAS_RAPIDFUZZ:
            matches = process.extract(
                query, self._search_texts, scorer=fuzz.WRatio, limit=len(self._search_texts)
            )
            base_scores = {idx: score for _matched_text, score, idx in matches}
        else:
            base_scores = {}
            for idx, text in enumerate(self._search_texts):
                base_scores[idx] = difflib.SequenceMatcher(None, q, text.lower()).ratio() * 100

        for idx, entry in enumerate(self._index):
            _label, text, _drug_id = entry
            text_lower = text.lower()
            score = base_scores.get(idx, 0)

            # Prefix/substring boosts make typed-from-the-start queries (the
            # common autocomplete case) rank cleanly above unrelated fuzzy
            # matches, while typos still fall back to pure fuzzy scoring.
            if text_lower.startswith(q):
                score = max(score, 99 - (len(text_lower) - len(q)) * 0.5)
            elif q in text_lower:
                score = max(score, 90 - (len(text_lower) - len(q)) * 0.5)

            scored.append((score, entry))
        return scored


if __name__ == "__main__":
    # quick manual smoke test
    m = DrugMatcher()
    for q in ["tylenol", "lipitr", "warfa", "xanax", "amoxicilin", "asprin"]:
        print(q, "->", m.resolve(q), "| suggestions:", [s["name"] for s in m.autocomplete(q, 4)])
