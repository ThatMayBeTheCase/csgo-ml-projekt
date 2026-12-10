from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request

# Ladda modellen EN gång vid start
MODEL_PATH = Path(__file__).parent.parent / "models" / "modell.joblib"
model = joblib.load(MODEL_PATH)

# Samma 16 kolumner, i samma ordning som vid träning
FEATURES = list(model.feature_names_in_)

app = Flask(__name__)


def verify(data):
    """Returns an error message, or None if the data is fine."""
    if not isinstance(data, dict):
        return "Send a JSON-object"

    missing = [f for f in FEATURES if f not in data]
    if missing:
        return f"missing fields: {missing}"

    for f in FEATURES:
        value = data[f]
        if f == "map":
            if not isinstance(value, str):
                return "map must contain text .ex \"de_dust2\""
        elif f == "bomb_planted":
            if not isinstance(value, bool):
                return "bomb_planted must be true/false"
        elif isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"{f} has to be a number"
    return None


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)

    error = verify(data)
    if error:
        return jsonify({"error": error}), 400

    row = pd.DataFrame([data])[FEATURES]
    winner = model.predict(row)[0]
    return jsonify({"winner": winner})


if __name__ == "__main__":
    app.run(debug=True)