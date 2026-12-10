from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request

# Ladda modellen EN gång vid start
MODEL_PATH = Path(__file__).parent.parent / "models" / "modell.joblib"
model = joblib.load(MODEL_PATH)

# Samma 16 kolumner, i samma ordning som vid träning
FEATURES = list(model.feature_names_in_)

MAPS = list(model.named_steps["förbehandling"].named_transformers_["map"].categories_[0])

LIMITS = {
    "time_left": (0, 175),
    "ct_score": (0, 50), "t_score": (0, 50),
    "ct_health": (0, 500), "t_health": (0, 500),
    "ct_armor": (0, 500), "t_armor": (0, 500),
    "ct_helmets": (0, 5), "t_helmets": (0, 5),
    "ct_money": (0, 80000), "t_money": (0, 80000),
    "ct_defuse_kits": (0, 5),
    "ct_players_alive": (0, 5), "t_players_alive": (0, 5),
}

app = Flask(__name__)


def verify(data):
    """Returns an error message, or None if the data is fine."""
    if not isinstance(data, dict):
        return "Send a JSON object"

    missing = [f for f in FEATURES if f not in data]
    if missing:
        return f"missing fields: {missing}"

    for f in FEATURES:
        value = data[f]
        if f == "map":
            if value not in MAPS:
                return f"unknown map, must be one of: {MAPS}"
        elif f == "bomb_planted":
            if not isinstance(value, bool):
                return "bomb_planted must be true/false"
        else:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return f"{f} has to be a number"
            low, high = LIMITS[f]
            if not low <= value <= high:
                return f"{f} must be between {low} and {high}"
    return None


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/model-info")
def model_info():
    return jsonify({
        "model": "RandomForestClassifier",
        "features": FEATURES,
        "maps": MAPS,
        "classes": list(model.classes_),
    })


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)

    error = verify(data)
    if error:
        return jsonify({"error": error}), 400

    row = pd.DataFrame([data])[FEATURES]
    winner = model.predict(row)[0]
    probabilities = model.predict_proba(row)[0]

    return jsonify({
        "winner": winner,
        "probability": {klass: round(float(p), 3) for klass, p in zip(model.classes_, probabilities)},
    })


if __name__ == "__main__":
    app.run(debug=True)