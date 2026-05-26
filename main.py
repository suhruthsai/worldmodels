"""
main.py — Smart Robot Navigation Using a Document World Model
=============================================================
Full pipeline:
  1. Parse world.docx  →  extract nodes, edges, landmarks
  2. Build world model →  semantic graph (RSSM-inspired latent state space)
  3. Plan path         →  BFS and A* on the document graph
  4. Predict states    →  classify next node before moving (Dreamer-inspired)
  5. Simulate movement →  step-by-step robot traversal with state prediction
  6. Visualise         →  Matplotlib graph with path highlighted

Run:  python main.py
"""

from colorama import Fore, Style, init
init(autoreset=True)

from world_model import DocumentWorldModel
from planner    import bfs, astar
from predictor  import predict_node
from visualizer import draw_world


ALGO = "A*"   # Change to "BFS" to use BFS instead


def simulate_movement(path, world_model, algorithm):
    print(Fore.CYAN + f"\n{'═'*55}")
    print(Fore.CYAN + f"  🤖  Robot Navigation Simulation  [{algorithm}]")
    print(Fore.CYAN + f"{'═'*55}\n")

    for step, node in enumerate(path):
        info = world_model.node_info(node)
        ntype = info.get("type", "?")
        desc  = info.get("description", "")
        lm    = world_model.landmark_at(node)

        # ── Current position ─────────────────────────────
        if ntype == "START":
            color = Fore.BLUE
        elif ntype == "GOAL":
            color = Fore.GREEN
        else:
            color = Fore.WHITE

        print(color + f"  Step {step:02d} │ Node: {node}  [{ntype}]")
        print(Fore.YELLOW + f"         │ {desc}")

        if lm:
            print(Fore.MAGENTA + f"         │ ★ Landmark reached: {lm}")

        # ── State prediction for next step ───────────────
        if step < len(path) - 1:
            next_node = path[step + 1]
            predicted, confidence = predict_node(next_node, world_model)
            match = world_model.node_info(next_node).get("type", "?")
            ok = "✅" if predicted == match else "⚠️ "
            print(Fore.CYAN +
                  f"         │ 🔮 Predicting next [{next_node}]: "
                  f"{predicted} (conf={confidence}) {ok}")
        else:
            print(Fore.GREEN + f"         │ 🎯 GOAL REACHED!")

        print()


def run(algorithm=ALGO):
    # ── Step 1 & 2: Parse + Build World Model ────────────
    wm = DocumentWorldModel("world.docx")

    # ── Step 3: Path Planning ─────────────────────────────
    print(Fore.CYAN + f"{'─'*55}")
    if algorithm == "BFS":
        print(Fore.WHITE + "  Running BFS...")
        path, visited = bfs(wm)
    else:
        print(Fore.WHITE + "  Running A*...")
        path, visited = astar(wm)

    if not path:
        print(Fore.RED + "  ❌  No path found! Check world.docx connections.")
        return

    print(Fore.GREEN + f"  ✅  Path found: {' → '.join(path)}")
    print(Fore.WHITE  + f"  📍  Nodes explored: {visited}")
    print(Fore.WHITE  + f"  📏  Path length: {len(path)} steps\n")

    # ── Step 4 & 5: Predict + Simulate ───────────────────
    simulate_movement(path, wm, algorithm)

    # ── Step 6: Visualise ────────────────────────────────
    print(Fore.CYAN + "  📊  Generating visualization...")
    draw_world(wm, path=path, visited=visited,
               algorithm=algorithm,
               save_path="navigation_result.png")

    print(Fore.GREEN + "\n  🏁  Done! See navigation_result.png\n")


if __name__ == "__main__":
    run(algorithm=ALGO)
