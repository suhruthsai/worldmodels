"""
world.py — Generates the sample navigation world as a .docx document.
Run this ONCE to create world.docx, then run main.py to navigate it.
"""

from docx import Document
from docx.shared import RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def make_world_doc():
    doc = Document()

    # ── Title ──────────────────────────────────────────────
    title = doc.add_heading("ROBOT NAVIGATION WORLD", level=1)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        "This document defines a navigable environment. "
        "The robot starts at the START node and must reach the GOAL node "
        "while avoiding OBSTACLE nodes."
    )

    # ── Section: Rooms ─────────────────────────────────────
    doc.add_heading("Section 1: Room Map", level=2)
    doc.add_paragraph(
        "The world consists of 9 rooms arranged in a 3×3 grid. "
        "Each room is described below with its type and connections."
    )

    #  Grid layout (row, col):
    #  [START]  [FREE ]  [FREE ]
    #  [WALL ]  [FREE ]  [WALL ]
    #  [FREE ]  [FREE ]  [GOAL ]

    table = doc.add_table(rows=3, cols=3)
    table.style = "Table Grid"

    grid = [
        [("START",  "A1", "0099CC"), ("FREE",  "B1", "DDDDDD"), ("FREE",  "C1", "DDDDDD")],
        [("WALL",   "A2", "333333"), ("FREE",  "B2", "DDDDDD"), ("WALL",  "C2", "333333")],
        [("FREE",   "A3", "DDDDDD"), ("FREE",  "B3", "DDDDDD"), ("GOAL",  "C3", "00AA44")],
    ]

    for r, row in enumerate(grid):
        for c, (node_type, node_id, color) in enumerate(row):
            cell = table.cell(r, c)
            cell.text = f"{node_type}\n[{node_id}]"
            set_cell_bg(cell, color)
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in para.runs:
                    run.bold = True
                    run.font.size = Pt(11)
                    if node_type in ("START", "GOAL"):
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    elif node_type == "WALL":
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # ── Section: Node Descriptions ─────────────────────────
    doc.add_heading("Section 2: Node Descriptions", level=2)
    doc.add_paragraph(
        "Each node in the world has a type. "
        "The robot reads these descriptions to build its world model."
    )

    node_table = doc.add_table(rows=10, cols=4)
    node_table.style = "Table Grid"

    headers = ["Node ID", "Type", "Description", "Navigable"]
    for i, h in enumerate(headers):
        cell = node_table.cell(0, i)
        cell.text = h
        set_cell_bg(cell, "1F4E79")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    nodes = [
        ("A1", "START",    "Robot begins here. Entry point to the world.", "YES"),
        ("B1", "FREE",     "Open corridor. No obstacles.", "YES"),
        ("C1", "FREE",     "Open room with a window.", "YES"),
        ("A2", "WALL",     "Blocked by a concrete wall. Impassable.", "NO"),
        ("B2", "FREE",     "Central hub. Connects all directions.", "YES"),
        ("C2", "WALL",     "Blocked by debris. Impassable.", "NO"),
        ("A3", "FREE",     "Storage room. Wide open space.", "YES"),
        ("B3", "FREE",     "Hallway leading to the goal.", "YES"),
        ("C3", "GOAL",     "Destination. Robot must reach this node.", "YES"),
    ]

    for i, (nid, ntype, desc, nav) in enumerate(nodes):
        row = node_table.rows[i + 1]
        row.cells[0].text = nid
        row.cells[1].text = ntype
        row.cells[2].text = desc
        row.cells[3].text = nav
        fill = "EBF5FB" if i % 2 == 0 else "FFFFFF"
        for cell in row.cells:
            set_cell_bg(cell, fill)

    # ── Section: Connections ───────────────────────────────
    doc.add_heading("Section 3: Node Connections", level=2)
    doc.add_paragraph(
        "The following table defines navigable edges between nodes. "
        "WALL nodes are never listed as a connection endpoint."
    )

    conn_table = doc.add_table(rows=13, cols=3)
    conn_table.style = "Table Grid"

    for i, h in enumerate(["From Node", "To Node", "Direction"]):
        cell = conn_table.cell(0, i)
        cell.text = h
        set_cell_bg(cell, "1F4E79")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    connections = [
        ("A1", "B1", "RIGHT"),
        ("B1", "A1", "LEFT"),
        ("B1", "C1", "RIGHT"),
        ("C1", "B1", "LEFT"),
        ("B1", "B2", "DOWN"),
        ("B2", "B1", "UP"),
        ("B2", "A3", "DOWN-LEFT"),
        ("A3", "B2", "UP-RIGHT"),
        ("B2", "B3", "DOWN"),
        ("B3", "B2", "UP"),
        ("B3", "C3", "RIGHT"),
        ("C3", "B3", "LEFT"),
    ]

    for i, (src, dst, direction) in enumerate(connections):
        row = conn_table.rows[i + 1]
        row.cells[0].text = src
        row.cells[1].text = dst
        row.cells[2].text = direction
        fill = "EBF5FB" if i % 2 == 0 else "FFFFFF"
        for cell in row.cells:
            set_cell_bg(cell, fill)

    # ── Section: Landmarks ─────────────────────────────────
    doc.add_heading("Section 4: Landmarks", level=2)
    doc.add_paragraph(
        "Special landmarks are embedded in the world as bold-text signals. "
        "The robot uses these as waypoints during navigation."
    )
    p = doc.add_paragraph()
    p.add_run("CHECKPOINT-1").bold = True
    p.add_run(" is located at node B2 (central hub). ")
    p.add_run("CHECKPOINT-2").bold = True
    p.add_run(" is located at node B3 (final hallway before goal).")

    doc.save("world.docx")
    print("✅  world.docx created successfully.")

if __name__ == "__main__":
    make_world_doc()
