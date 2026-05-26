"""
planner.py — BFS and A* path planning on the document world model graph.

BFS  : Shortest path by hops (level-by-level graph traversal).
A*   : Optimal path using semantic heuristic (keyword similarity to goal).
"""

from collections import deque
import heapq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ── Heuristic for A* ─────────────────────────────────────────────────────────
def semantic_heuristic(current_node, goal_node, world_model):
    """
    A* heuristic h(n): semantic similarity between current node's
    description and the goal node's description using TF-IDF.
    Lower similarity → higher cost (farther from goal).
    Returns a value in [0, 1] where 0 = identical, 1 = unrelated.
    """
    curr_desc = world_model.node_info(current_node).get("description", "")
    goal_desc = world_model.node_info(goal_node).get("description", "")

    if not curr_desc or not goal_desc:
        return 1.0

    try:
        vec = TfidfVectorizer()
        tfidf = vec.fit_transform([curr_desc, goal_desc])
        sim = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        return round(1.0 - sim, 4)   # invert: higher sim = lower cost
    except Exception:
        return 1.0


# ── BFS ──────────────────────────────────────────────────────────────────────
def bfs(world_model):
    """
    Breadth-First Search from start to goal.
    Returns: (path as list of node IDs, visited order)
    """
    start = world_model.start
    goal  = world_model.goal

    queue   = deque([[start]])
    visited = set([start])
    visit_order = [start]

    while queue:
        path = queue.popleft()
        current = path[-1]

        if current == goal:
            return path, visit_order

        for neighbour in world_model.get_neighbours(current):
            if neighbour not in visited and not world_model.is_obstacle(neighbour):
                visited.add(neighbour)
                visit_order.append(neighbour)
                queue.append(path + [neighbour])

    return None, visit_order   # No path found


# ── A* ───────────────────────────────────────────────────────────────────────
def astar(world_model):
    """
    A* Search from start to goal using semantic TF-IDF heuristic.
    Returns: (path as list of node IDs, visited order)
    """
    start = world_model.start
    goal  = world_model.goal

    # Priority queue: (f_cost, g_cost, node, path)
    h0 = semantic_heuristic(start, goal, world_model)
    heap = [(h0, 0, start, [start])]

    visited      = {}       # node → best g_cost seen
    visit_order  = []

    while heap:
        f, g, current, path = heapq.heappop(heap)

        if current in visited and visited[current] <= g:
            continue
        visited[current] = g
        visit_order.append(current)

        if current == goal:
            return path, visit_order

        for neighbour in world_model.get_neighbours(current):
            if world_model.is_obstacle(neighbour):
                continue
            edge_data = world_model.graph.edges[current, neighbour]
            step_cost = edge_data.get("weight", 1)
            g_new = g + step_cost
            h_new = semantic_heuristic(neighbour, goal, world_model)
            f_new = g_new + h_new
            heapq.heappush(heap, (f_new, g_new, neighbour, path + [neighbour]))

    return None, visit_order


if __name__ == "__main__":
    from world_model import DocumentWorldModel
    wm = DocumentWorldModel()

    print("── BFS ──────────────────────────")
    path, visited = bfs(wm)
    print(f"Path    : {' → '.join(path)}")
    print(f"Visited : {visited}")

    print("\n── A* ───────────────────────────")
    path, visited = astar(wm)
    print(f"Path    : {' → '.join(path)}")
    print(f"Visited : {visited}")
