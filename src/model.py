"""Inclusion model interface used by the Streamlit app.

Faith: once the model is trained, save it to models/inclusion_model.pkl
and the input fields to models/feature_options.json, e.g.
{"country": ["Kenya", "Rwanda"], "location_type": ["Rural", "Urban"], "age_of_respondent": "number"}
Then complete `predict` so it returns the probability and the top reasons.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "inclusion_model.pkl"
OPTIONS_PATH = ROOT / "models" / "feature_options.json"

_model = None


def is_ready() -> bool:
    """True when the trained model and its feature options are available."""
    return MODEL_PATH.exists() and OPTIONS_PATH.exists()


def feature_options() -> dict:
    """Input fields of the model and their allowed values ("number" for numeric fields)."""
    with open(OPTIONS_PATH, encoding="utf-8") as f:
        return json.load(f)


def _load():
    global _model
    if _model is None:
        import joblib
        _model = joblib.load(MODEL_PATH)
    return _model


def predict(profile: dict) -> tuple[float, list[str]]:
    """Return (probability of having/using a formal account, top 3 reasons in plain words).

    `profile` maps each field of feature_options() to the value chosen in the app.
    """
    import pandas as pd

    model = _load()
    X = pd.DataFrame([profile])
    proba = float(model.predict_proba(X)[0][1])
    reasons = []  # TODO (Faith): fill with the 3 factors that weigh most for this profile
    return proba, reasons
