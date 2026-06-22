"""
graph_engine.py
Builds a NetworkX knowledge graph from the drug + interaction dataset and
exposes query functions used by the Flask API:

  - direct interaction lookup between two drugs
  - "indirect risk" inference: when two drugs have no direct entry but both
    interact with a shared third drug at major/moderate severity, surface
    that as a softer caution (a genuine use of graph structure, not just a
    lookup table)
  - JSON-serializable subgraphs for the frontend's vis-network visualization
"""
import json
import os
import networkx as nx

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

SEVERITY_RANK = {"major": 3, "moderate": 2, "minor": 1}
SEVERITY_COLOR = {"major": "#FF4757", "moderate": "#F5A623", "minor": "#34D399"}


class InteractionGraph:
    def __init__(self, drugs_path=None, interactions_path=None):
        drugs_path = drugs_path or os.path.join(DATA_DIR, "drugs.json")
        interactions_path = interactions_path or os.path.join(DATA_DIR, "interactions.json")

        with open(drugs_path) as f:
            self.drugs = json.load(f)
        with open(interactions_path) as f:
            self.interactions = json.load(f)

        self.by_id = {d["id"]: d for d in self.drugs}
        self.graph = nx.Graph()
        self._build()

    def _build(self):
        for d in self.drugs:
            self.graph.add_node(
                d["id"],
                name=d["name"],
                drug_class=d["drug_class"],
                brand_names=d.get("brand_names", []),
                description=d.get("description", ""),
            )
        for edge in self.interactions:
            self.graph.add_edge(
                edge["drug_a"],
                edge["drug_b"],
                severity=edge["severity"],
                mechanism=edge["mechanism"],
                explanation=edge["explanation"],
                recommendation=edge["recommendation"],
            )

    # ---------- lookups ----------

    def drug(self, drug_id):
        return self.by_id.get(drug_id)

    def stats(self):
        sev_counts = {"major": 0, "moderate": 0, "minor": 0}
        for _, _, data in self.graph.edges(data=True):
            sev_counts[data["severity"]] = sev_counts.get(data["severity"], 0) + 1
        return {
            "drug_count": self.graph.number_of_nodes(),
            "interaction_count": self.graph.number_of_edges(),
            "by_severity": sev_counts,
            "drug_classes": sorted({d["drug_class"] for d in self.drugs}),
        }

    def check_pair(self, drug_a_id, drug_b_id):
        """Returns a result dict describing the relationship between two drugs:
        direct interaction, inferred indirect caution, or no known interaction.
        """
        if drug_a_id not in self.graph or drug_b_id not in self.graph:
            return {"status": "unknown_drug"}

        if drug_a_id == drug_b_id:
            return {"status": "same_drug", "drug": self.by_id[drug_a_id]}

        if self.graph.has_edge(drug_a_id, drug_b_id):
            data = self.graph.edges[drug_a_id, drug_b_id]
            return {
                "status": "direct",
                "drug_a": self.by_id[drug_a_id],
                "drug_b": self.by_id[drug_b_id],
                "severity": data["severity"],
                "mechanism": data["mechanism"],
                "explanation": data["explanation"],
                "recommendation": data["recommendation"],
            }

        # No direct record: look for shared neighbors that BOTH drugs interact
        # with at moderate/major severity — a knowledge-graph-driven caution,
        # not a real documented interaction between A and B themselves.
        neighbors_a = set(self.graph.neighbors(drug_a_id))
        neighbors_b = set(self.graph.neighbors(drug_b_id))
        shared = neighbors_a & neighbors_b
        bridges = []
        for mid in shared:
            edge_a = self.graph.edges[drug_a_id, mid]
            edge_b = self.graph.edges[mid, drug_b_id]
            worst = max(SEVERITY_RANK[edge_a["severity"]], SEVERITY_RANK[edge_b["severity"]])
            if worst >= SEVERITY_RANK["moderate"]:
                bridges.append({
                    "via_drug": self.by_id[mid],
                    "edge_a_severity": edge_a["severity"],
                    "edge_b_severity": edge_b["severity"],
                })
        bridges.sort(key=lambda b: max(
            SEVERITY_RANK[b["edge_a_severity"]], SEVERITY_RANK[b["edge_b_severity"]]
        ), reverse=True)

        if bridges:
            return {
                "status": "indirect",
                "drug_a": self.by_id[drug_a_id],
                "drug_b": self.by_id[drug_b_id],
                "bridges": bridges[:3],
            }

        return {
            "status": "none_known",
            "drug_a": self.by_id[drug_a_id],
            "drug_b": self.by_id[drug_b_id],
        }

    # ---------- visualization payloads ----------

    def _node_payload(self, node_id, highlight=None):
        d = self.by_id[node_id]
        return {
            "id": node_id,
            "label": d["name"],
            "drug_class": d["drug_class"],
            "highlight": node_id in (highlight or []),
        }

    def _edge_payload(self, u, v, data):
        return {
            "from": u,
            "to": v,
            "severity": data["severity"],
            "color": SEVERITY_COLOR[data["severity"]],
            "mechanism": data["mechanism"],
        }

    def full_graph_json(self):
        nodes = [self._node_payload(n) for n in self.graph.nodes()]
        edges = [self._edge_payload(u, v, d) for u, v, d in self.graph.edges(data=True)]
        return {"nodes": nodes, "edges": edges}

    def ego_graph_json(self, drug_id, radius=1, highlight=None):
        """Subgraph centered on a single drug (its direct interactions),
        used to keep the visualization readable instead of showing all 80 nodes.
        """
        if drug_id not in self.graph:
            return {"nodes": [], "edges": []}
        sub = nx.ego_graph(self.graph, drug_id, radius=radius)
        nodes = [self._node_payload(n, highlight) for n in sub.nodes()]
        edges = [self._edge_payload(u, v, d) for u, v, d in sub.edges(data=True)]
        return {"nodes": nodes, "edges": edges}

    def pair_graph_json(self, drug_a_id, drug_b_id):
        """Combined ego graph of both drugs (radius 1 each), so a checked
        pair shows their full local interaction neighborhood, not just A<->B.
        """
        nodes_seen = {}
        edges_seen = {}

        for center in (drug_a_id, drug_b_id):
            if center not in self.graph:
                continue
            sub = nx.ego_graph(self.graph, center, radius=1)
            for n in sub.nodes():
                nodes_seen[n] = self._node_payload(n, highlight=[drug_a_id, drug_b_id])
            for u, v, d in sub.edges(data=True):
                key = tuple(sorted([u, v]))
                edges_seen[key] = self._edge_payload(u, v, d)

        return {"nodes": list(nodes_seen.values()), "edges": list(edges_seen.values())}

    def class_graph_json(self, drug_class):
        ids = [d["id"] for d in self.drugs if d["drug_class"] == drug_class]
        sub = self.graph.subgraph(ids)
        nodes = [self._node_payload(n) for n in sub.nodes()]
        edges = [self._edge_payload(u, v, d) for u, v, d in sub.edges(data=True)]
        return {"nodes": nodes, "edges": edges}


if __name__ == "__main__":
    g = InteractionGraph()
    print(g.stats())
    print(g.check_pair("warfarin", "aspirin"))
    print(g.check_pair("warfarin", "metformin"))  # likely none_known or indirect
    print(g.check_pair("tramadol", "phenelzine"))
