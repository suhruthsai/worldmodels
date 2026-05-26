"""
parser.py — Parses world.docx and extracts:
  - Nodes (from table cells): id, type, description, navigable
  - Edges (connections between nodes)
  - Landmarks (bold-text waypoints)
"""

from docx import Document
import re


def parse_world(filepath="world.docx"):
    doc = Document(filepath)
    tables = doc.tables

    nodes = {}     # { node_id: { type, description, navigable } }
    edges = []     # [ (src, dst, direction) ]
    landmarks = [] # [ (name, node_id) ]

    # ── Table 0: Visual grid (just for reference, skip) ──
    # ── Table 1: Node descriptions ───────────────────────
    node_table = tables[1]
    for row in node_table.rows[1:]:   # skip header
        cells = [c.text.strip() for c in row.cells]
        if len(cells) >= 4 and cells[0]:
            nid       = cells[0]
            ntype     = cells[1].upper()
            desc      = cells[2]
            navigable = cells[3].upper() == "YES"
            nodes[nid] = {
                "id":         nid,
                "type":       ntype,
                "description": desc,
                "navigable":  navigable,
            }

    # ── Table 2: Connections ─────────────────────────────
    conn_table = tables[2]
    for row in conn_table.rows[1:]:   # skip header
        cells = [c.text.strip() for c in row.cells]
        if len(cells) >= 3 and cells[0]:
            edges.append((cells[0], cells[1], cells[2]))

    # ── Paragraphs: Bold-text landmarks ──────────────────
    for para in doc.paragraphs:
        for run in para.runs:
            if run.bold and run.text.strip():
                text = run.text.strip()
                # find closest node id mentioned in the paragraph
                node_match = re.search(r'\bnode\s+([A-C][1-3])\b', para.text)
                node_id = node_match.group(1) if node_match else "UNKNOWN"
                if text not in [l[0] for l in landmarks]:
                    landmarks.append((text, node_id))

    return nodes, edges, landmarks


if __name__ == "__main__":
    nodes, edges, landmarks = parse_world()
    print(f"Nodes   ({len(nodes)}): {list(nodes.keys())}")
    print(f"Edges   ({len(edges)}): {edges}")
    print(f"Landmarks ({len(landmarks)}): {landmarks}")
