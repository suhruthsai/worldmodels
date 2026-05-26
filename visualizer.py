"""
visualizer.py — Renders the document world model as a graph
and animates the robot's planned path using Matplotlib + NetworkX.
"""

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# Fixed positions matching the 3×3 document grid layout
POSITIONS = {
    "A1": (0, 1), "B1": (1, 3), "C1": (2, 2),
    "A2": (0, 3), "B2": (1, 2), "C2": (2, 1),
    "A3": (0, 0), "B3": (1, 0), "C3": (2, 0),
}

NODE_COLORS = {
    "START":    "#0099CC",
    "GOAL":     "#00AA44",
    "WALL":     "#333333",
    "FREE":     "#BBDEFB",
    "LANDMARK": "#FFF176",
}

NODE_TEXT_COLORS = {
    "START":    "white",
    "GOAL":     "white",
    "WALL":     "white",
    "FREE":     "#1A237E",
    "LANDMARK": "#5D4037",
}


def get_node_color(node_id, world_model, path=None, visited=None):
    ntype = world_model.node_info(node_id).get("type", "FREE")
    if world_model.landmark_at(node_id) and ntype == "FREE":
        return NODE_COLORS["LANDMARK"]
    return NODE_COLORS.get(ntype, "#BBDEFB")


def draw_world(world_model, path=None, visited=None,
               algorithm="BFS", save_path=None):
    G = world_model.graph
    pos = POSITIONS

    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor("#F5F5F5")

    for ax_idx, ax in enumerate(axes):
        ax.set_facecolor("#FAFAFA")
        is_path_view = (ax_idx == 1)

        # ── Node colors ──────────────────────────────────
        node_colors = []
        node_labels = {}
        for n in G.nodes:
            ntype = world_model.node_info(n).get("type", "FREE")
            lm    = world_model.landmark_at(n)

            if is_path_view and path and n in path:
                if n == world_model.start:
                    node_colors.append("#0099CC")
                elif n == world_model.goal:
                    node_colors.append("#00AA44")
                else:
                    node_colors.append("#FFD54F")   # path in yellow
            elif is_path_view and visited and n in visited and n not in (path or []):
                node_colors.append("#EF9A9A")       # explored but not on path
            else:
                node_colors.append(get_node_color(n, world_model))

            label = f"{n}\n{ntype}"
            if lm:
                label += f"\n★{lm}"
            node_labels[n] = label

        # ── Draw graph ───────────────────────────────────
        nx.draw_networkx_nodes(G, pos, ax=ax,
                               node_color=node_colors,
                               node_size=2000,
                               node_shape="s")

        nx.draw_networkx_labels(G, pos, labels=node_labels, ax=ax,
                                font_size=7.5, font_weight="bold")

        # Normal edges
        nx.draw_networkx_edges(G, pos, ax=ax,
                               edge_color="#BDBDBD",
                               arrows=True,
                               arrowsize=15,
                               width=1.5,
                               connectionstyle="arc3,rad=0.1")

        # Highlight path edges
        if is_path_view and path and len(path) > 1:
            path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)
                          if G.has_edge(path[i], path[i+1])]
            nx.draw_networkx_edges(G, pos, edgelist=path_edges, ax=ax,
                                   edge_color="#FF6F00",
                                   arrows=True,
                                   arrowsize=20,
                                   width=3.5,
                                   connectionstyle="arc3,rad=0.1")

        # Edge direction labels
        edge_labels = nx.get_edge_attributes(G, "direction")
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels,
                                     ax=ax, font_size=6,
                                     font_color="#546E7A")

        # ── Titles & Legend ──────────────────────────────
        if is_path_view:
            path_str = " → ".join(path) if path else "No path found"
            ax.set_title(
                f"{algorithm} Navigation Path\n{path_str}",
                fontsize=12, fontweight="bold", color="#1A237E", pad=15
            )
            legend_items = [
                mpatches.Patch(color="#0099CC",  label="START"),
                mpatches.Patch(color="#00AA44",  label="GOAL"),
                mpatches.Patch(color="#FFD54F",  label="Path node"),
                mpatches.Patch(color="#EF9A9A",  label="Explored (not on path)"),
                mpatches.Patch(color="#333333",  label="WALL (obstacle)"),
                mpatches.Patch(color="#FFF176",  label="Landmark"),
            ]
        else:
            ax.set_title("Document World Model\n(Semantic Graph)",
                         fontsize=12, fontweight="bold", color="#1A237E", pad=15)
            legend_items = [
                mpatches.Patch(color="#0099CC",  label="START"),
                mpatches.Patch(color="#00AA44",  label="GOAL"),
                mpatches.Patch(color="#BBDEFB",  label="FREE room"),
                mpatches.Patch(color="#333333",  label="WALL (obstacle)"),
                mpatches.Patch(color="#FFF176",  label="Landmark"),
            ]

        ax.legend(handles=legend_items, loc="upper right",
                  fontsize=8, framealpha=0.8)
        ax.axis("off")

    plt.suptitle("Smart Robot Navigation — Document World Model",
                 fontsize=14, fontweight="bold", color="#0D47A1", y=1.01)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"   📊  Saved visualization → {save_path}")
    plt.show()
