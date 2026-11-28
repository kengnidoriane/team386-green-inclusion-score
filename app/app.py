"""Green Inclusion Score – Streamlit app (Team 386, 10Alytics Global Hackathon 2026)."""
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
from src import model  # noqa: E402

DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="Green Inclusion Score – Team 386", page_icon="🌱", layout="wide")

st.sidebar.title("🌱 Green Inclusion Score")
page = st.sidebar.radio("Navigation", ["Dashboard", "Score simulator", "Impact", "Data & limits"])
st.sidebar.caption("10Alytics Global Hackathon 2026 · Finance track · SDG 12 · Team 386")

# Sustainability checklist: transparent, self-declared practices (equal weights)
PRACTICES = [
    "Buys only the stock it expects to sell (avoids overstock and spoilage)",
    "Uses energy-saving equipment (solar, efficient fridge or stove)",
    "Reuses or recycles packaging and materials",
    "Repairs equipment instead of replacing it",
    "Keeps simple records of purchases, sales and losses",
]

# 2x2 segments: inclusion (high/low) x sustainability (high/low)
SEGMENTS = {
    (True, True): ("Green champions", "Offer green growth loans to scale sustainable activity."),
    (False, True): ("Sustainable but excluded (priority)",
                    "Open an account and offer an impact-linked micro-loan with better terms as waste falls."),
    (True, False): ("Included, not yet green", "Offer efficiency incentives and green savings products."),
    (False, False): ("Excluded and vulnerable",
                     "Start with a basic account plus financial and sustainability literacy."),
}


@st.cache_data
def load_csv(name: str):
    path = DATA / name
    return pd.read_csv(path) if path.exists() else None


if page == "Dashboard":
    st.title("Financial inclusion and sustainable potential by country")
    df = load_csv("country_index.csv")
    if df is None:
        st.info("Country data not loaded yet: add data/processed/country_index.csv (see data/README.md).")
    else:
        if {"inclusion_score", "sustainability_score", "country"}.issubset(df.columns):
            fig = px.scatter(df, x="inclusion_score", y="sustainability_score", text="country",
                             labels={"inclusion_score": "Financial inclusion (0–100)",
                                     "sustainability_score": "Sustainable potential (0–100)"})
            fig.add_hline(y=50, line_dash="dash")
            fig.add_vline(x=50, line_dash="dash")
            fig.update_traces(textposition="top center")
            st.plotly_chart(fig, width="stretch")
        st.dataframe(df, width="stretch")

elif page == "Score simulator":
    st.title("Score a profile")
    st.caption("The AI explains its result. A human makes the final decision.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("1. Profile")
        if model.is_ready():
            profile = {}
            for field, options in model.feature_options().items():
                label = field.replace("_", " ").capitalize()
                if options == "number":
                    profile[field] = st.number_input(label, min_value=0, value=30)
                else:
                    profile[field] = st.selectbox(label, options)
        else:
            profile = None
            st.warning("Inclusion model not connected yet (models/inclusion_model.pkl and feature_options.json).")

    with col2:
        st.subheader("2. Practices")
        answers = [st.checkbox(p) for p in PRACTICES]
        sustainability = round(100 * sum(answers) / len(PRACTICES))

    if st.button("Compute score", type="primary"):
        st.divider()
        st.metric("Sustainable potential", f"{sustainability} / 100")
        if profile is not None:
            proba, reasons = model.predict(profile)
            inclusion = round(100 * proba)
            st.metric("Likelihood of using formal financial services", f"{inclusion} / 100")
            if reasons:
                st.write("**Main reasons:** " + "; ".join(reasons))
            name, action = SEGMENTS[(inclusion >= 50, sustainability >= 50)]
            st.success(f"**Segment: {name}**\n\nRecommended action: {action}")
        else:
            st.info("Connect the model to get the inclusion score and the segment.")

elif page == "Impact":
    st.title("Expected impact")
    st.write("Impact metrics and assumptions: see docs/impact_assessment.md. To complete with our results.")

else:
    st.title("Data, method and limits")
    st.markdown(
        "- **Data:** Financial Inclusion in Africa, Global Findex 2025, World Bank Enterprise Surveys "
        "(details in data/SOURCES.md).\n"
        "- **Model:** to complete (algorithm, metrics, fairness check).\n"
        "- **Limits:** survey data, not real customers; self-declared sustainability score; "
        "the tool supports decisions, it does not make them.\n"
        "- **Privacy:** the app stores no personal data."
    )
