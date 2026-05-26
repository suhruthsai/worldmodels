"""
world_model.py — Builds a semantic graph from parsed document data.
This is the robot's internal world model: nodes = rooms, edges = connections.
Inspired by RSSM (Dreamer) — the graph is the robot's latent state space.
"""

import networkx as nx
from parser import parse_world


class DocumentWorldModel:
    def __init__(self, filepath="world.docx"):
        print(f"🧠  Building world model from: {filepath}")
        self.nodes, self.edges, self.landmarks = parse_world(filepath)
        self.graph = nx.DiGraph()
        self._build_graph()
        self.start = self._find_node_by_type("START")
        self.goal  = self._find_node_by_type("GOAL")
        print(f"   ✅  Nodes: {len(self.graph.nodes)}  |  Edges: {len(self.graph.edges)}")
        print(f"   🚀  Start: {self.start}  |  🎯  Goal: {self.goal}")
        print(f"   📌  Landmarks: {self.landmarks}\n")

    def _build_graph(self):
        # Add all navigable nodes
        for nid, data in self.nodes.items():
            self.graph.add_node(nid, **data)

        # Add all edges (only between navigable nodes)
        for src, dst, direction in self.edges:
            if (src in self.nodes and dst in self.nodes
                    and self.nodes[src]["navigable"]
                    and self.nodes[dst]["navigable"]):
                self.graph.add_edge(src, dst, direction=direction, weight=1)

    def _find_node_by_type(self, node_type):
        for nid, data in self.nodes.items():
            if data["type"] == node_type:
                return nid
        return None

    def get_neighbours(self, node_id):
        return list(self.graph.successors(node_id))

    def is_obstacle(self, node_id):
        return not self.nodes.get(node_id, {}).get("navigable", False)

    def node_info(self, node_id):
        return self.nodes.get(node_id, {})

    def landmark_at(self, node_id):
        """Return landmark name if this node has one, else None."""
        for name, nid in self.landmarks:
            if nid == node_id:
                return name
        return None


if __name__ == "__main__":
    wm = DocumentWorldModel()
    print("Neighbours of B2:", wm.get_neighbours("B2"))
    print("Is A2 obstacle?  ", wm.is_obstacle("A2"))
    print("Node B3 info:    ", wm.node_info("B3"))
