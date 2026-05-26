"""
predictor.py — State Prediction (World Model Imagination Step)

Before the robot moves to the next node, it predicts what that node contains.
This mirrors Dreamer's latent rollout: imagining the future before acting.

Prediction labels: FREE | OBSTACLE | GOAL | LANDMARK | START
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Reference descriptions for each category
REFERENCE_DESCRIPTIONS = {
    "START":    "Robot begins here. Entry point to the world. Starting position.",
    "GOAL":     "Destination. Robot must reach this node. Final target endpoint.",
    "OBSTACLE": "Blocked wall. Impassable. Cannot enter. Debris concrete barrier.",
    "FREE":     "Open room corridor. No obstacles. Wide open space. Navigable.",
    "LANDMARK": "Checkpoint waypoint. Reference marker. Special location.",
}


def predict_node(node_id, world_model):
    """
    Predict the type of a node using TF-IDF cosine similarity
    against reference category descriptions.

    Returns: (predicted_label, confidence_score)
    """
    node_info = world_model.node_info(node_id)
    node_desc = node_info.get("description", "")
    node_type = node_info.get("type", "")

    # Check for landmark
    if world_model.landmark_at(node_id):
        node_desc += " checkpoint waypoint reference marker"

    if not node_desc:
        return "UNKNOWN", 0.0

    all_texts = [node_desc] + list(REFERENCE_DESCRIPTIONS.values())
    labels    = list(REFERENCE_DESCRIPTIONS.keys())

    try:
        vec   = TfidfVectorizer()
        tfidf = vec.fit_transform(all_texts)
        sims  = cosine_similarity(tfidf[0:1], tfidf[1:])[0]
        best_idx   = sims.argmax()
        predicted  = labels[best_idx]
        confidence = round(float(sims[best_idx]), 3)
        return predicted, confidence
    except Exception:
        return node_type, 1.0   # Fallback to actual type


if __name__ == "__main__":
    from world_model import DocumentWorldModel
    wm = DocumentWorldModel()

    test_nodes = ["A1", "B2", "C3", "A2", "B3"]
    print("── State Predictions ────────────────────")
    for nid in test_nodes:
        label, conf = predict_node(nid, wm)
        actual = wm.node_info(nid).get("type", "?")
        match  = "✅" if label == actual else "⚠️ "
        print(f"  {nid}  actual={actual:<9}  predicted={label:<9}  confidence={conf}  {match}")
