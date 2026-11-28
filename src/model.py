"""Inclusion model interface used by the Streamlit app.

The trained model is a scikit-learn pipeline (one-hot encoding + scaling +
logistic regression) that takes the RAW answers of one person and returns the
probability of having a formal account. It is trained in
notebooks/02_inclusion_model.ipynb and saved to models/inclusion_model.pkl.
The allowed values of each input field are in models/feature_options.json.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "inclusion_model.pkl"
OPTIONS_PATH = ROOT / "models" / "feature_options.json"

# Plain-words names for the reasons shown to the user
LABELS = {
    "country": "Country",
    "location_type": "Location",
    "cellphone_access": "Mobile phone access",
    "household_size": "Household size",
    "age_of_respondent": "Age",
    "gender_of_respondent": "Gender",
    "relationship_with_head": "Relationship with head of household",
    "marital_status": "Marital status",
    "education_level": "Education level",
    "job_type": "Type of work",
}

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
    Each reason compares the person with the average person in the survey data.
    """
    import pandas as pd

    model = _load()
    prep = model.named_steps["prep"]
    scale = model.named_steps["scale"]
    clf = model.named_steps["clf"]

    fields = list(prep.feature_names_in_)
    X = pd.DataFrame([profile])[fields]
    proba = float(model.predict_proba(X)[0][1])

    # contribution of each encoded column = scaled value x model coefficient
    names = prep.get_feature_names_out()
    scaled = scale.transform(prep.transform(X))[0]
    contrib = pd.Series(scaled * clf.coef_[0], index=names)

    def field_of(encoded_name: str) -> str:
        name = encoded_name.split("__", 1)[1]
        return next(f for f in fields if name == f or name.startswith(f + "_"))

    by_field = contrib.groupby(field_of).sum()
    top = by_field.reindex(by_field.abs().sort_values(ascending=False).index).head(3)

    reasons = [
        f"{LABELS.get(field, field)}: {profile[field]} "
        f"{'raises' if value > 0 else 'lowers'} the chance"
        for field, value in top.items()
    ]
    return proba, reasons