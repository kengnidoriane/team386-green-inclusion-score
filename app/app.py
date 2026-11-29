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
    st.caption("Inclusion: adults with an account (Global Findex). Sustainable potential: firms adopting "
               "energy management measures (World Bank Enterprise Surveys). Latest year available per country.")
    df = load_csv("country_index.csv")
    if df is None:
        st.info("Country data not loaded yet: run `python src/build_country_index.py` (see data/README.md).")
    else:
        if "region" in df.columns:
            df["region"] = df["region"].astype(str).str.strip()  # the API adds trailing spaces
            regions = ["All regions"] + sorted(df["region"].dropna().unique().tolist())
            default = regions.index("Sub-Saharan Africa") if "Sub-Saharan Africa" in regions else 0
            region = st.selectbox("Region", regions, index=default)
            if region != "All regions":
                df = df[df["region"] == region]

        both = df.dropna(subset=["inclusion_score", "sustainability_score"])
        if not both.empty:
            x_mid = both["inclusion_score"].median()
            y_mid = both["sustainability_score"].median()
            focus = {"LBR": "Liberia", "NGA": "Nigeria"}
            both = both.assign(highlight=both["iso3"].map(focus).fillna("Other countries"))
            # names written only for the focus countries; the others appear on hover
            both = both.assign(label=both["country"].where(both["highlight"] != "Other countries", ""))
            fig = px.scatter(both, x="inclusion_score", y="sustainability_score", text="label",
                             color="highlight", hover_name="country",
                             hover_data={"label": False, "highlight": False,
                                         "account_ownership_year": True, "firms_bank_loan": True},
                             color_discrete_map={"Other countries": "#9aa5b1", "Liberia": "#1f77b4",
                                                 "Nigeria": "#2ca02c"},
                             labels={"inclusion_score": "Adults with an account (%)",
                                     "sustainability_score": "Firms with energy management measures (%)"})
            fig.add_hline(y=y_mid, line_dash="dash")
            fig.add_vline(x=x_mid, line_dash="dash")
            fig.update_traces(textposition="top center", marker={"size": 11})
            fig.update_layout(legend_title_text="")
            st.plotly_chart(fig, width="stretch")
            st.caption("Hover a point to see the country. Dashed lines = medians of the countries shown. Top-left: sustainable potential "
                       "but low inclusion, the priority for green inclusive finance.")

        missing = df[df["sustainability_score"].isna()]
        if not missing.empty:
            n = len(missing)
            st.write(f"{n} {'country has' if n == 1 else 'countries have'} inclusion data but no firm "
                     "sustainability survey yet (shown in the table only).")
        st.dataframe(df, width="stretch")

elif page == "Score simulator":
    st.title("Score a profile")
    st.caption("The AI explains its result. A human makes the final decision. The score is used to reach "
               "excluded people first, never to refuse anyone. Model trained on survey data from Kenya, "
               "Rwanda, Tanzania and Uganda; it is not valid for other countries.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("1. Profile")
        if model.is_ready():
            profile = {}
            for field, options in model.feature_options().items():
                label = field.replace("_", " ").capitalize()
                if options == "number":
                    default = 4 if field == "household_size" else 30
                    profile[field] = st.number_input(label, min_value=0, max_value=100, value=default)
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
            st.metric("Inclusion ranking score", f"{inclusion} / 100")
            st.caption("A ranking from 0 to 100, not a probability: a higher score means the profile is more "
                       "similar to people who have an account. Use it to decide who to reach first.")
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
        "- **Limits:** survey data, not real customers; self-declared sustainability score; "
        "the tool supports decisions, it does not make them.\n"
        "- **Privacy:** the app stores no personal data."
    )
    st.subheader("The inclusion model")
    st.markdown((ROOT / "docs" / "model_card.md").read_text(encoding="utf-8"))