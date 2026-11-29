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
               "Rwanda, Tanzania and Uganda.")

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
            st.metric("Likelihood of using formal financial services", f"{inclusion} / 100")
            if reasons:
                st.write("**Main reasons:** " + "; ".join(reasons))
            name, action = SEGMENTS[(inclusion >= 50, sustainability >= 50)]
            st.success(f"**Segment: {name}**\n\nRecommended action: {action}")
        else:
            st.info("Connect the model to get the inclusion score and the segment.")

elif page == "Impact":
    st.title("Expected impact")
    df = load_csv("country_index.csv")
    if df is None:
        st.info("Country data not loaded yet: run `python src/build_country_index.py`.")
        st.stop()
    df["region"] = df["region"].astype(str).str.strip()
    ssa = df[df["region"] == "Sub-Saharan Africa"]
    both = ssa.dropna(subset=["inclusion_score", "sustainability_score"])
    x_mid, y_mid = both["inclusion_score"].median(), both["sustainability_score"].median()
    priority = both[(both["sustainability_score"] >= y_mid) & (both["inclusion_score"] < x_mid)]
    unfunded = (both["sustainability_score"] > both["firms_bank_loan"]).sum()

    st.subheader("1. The size of the problem in Sub-Saharan Africa")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Median share of adults with an account", f"{ssa['inclusion_score'].median():.0f}%")
    c2.metric("Countries where most adults have no account",
              f"{(ssa['inclusion_score'] < 50).sum()} of {len(ssa)}")
    c3.metric("Priority countries", f"{len(priority)}",
              help="Sustainable potential above the regional median, inclusion below it")
    c4.metric("Countries where green effort outpaces bank credit", f"{unfunded} of {len(both)}",
              help="More firms use energy management measures than have a bank loan")
    st.caption("Source: Global Findex and World Bank Enterprise Surveys, latest year available per country.")

    st.subheader("2. Who is left out (survey of 23,524 adults in Kenya, Rwanda, Tanzania and Uganda)")
    s1, s2, s3 = st.columns(3)
    s1.metric("Adults without a bank account", "86%")
    s2.metric("Rural women with a bank account", "8.5%", "vs 23.0% for urban men", delta_color="off")
    s3.metric("Adults without a phone who have a bank account", "1.7%", "vs 18.4% with a phone",
              delta_color="off")

    st.subheader("3. Priority countries for green inclusive finance")
    st.dataframe(
        priority.sort_values("sustainability_score", ascending=False)[
            ["country", "inclusion_score", "sustainability_score", "firms_bank_loan"]
        ].rename(columns={"country": "Country", "inclusion_score": "Adults with an account (%)",
                          "sustainability_score": "Firms with energy measures (%)",
                          "firms_bank_loan": "Firms with a bank loan (%)"}).round(1),
        hide_index=True, width="stretch")

    st.subheader("4. Scenario: a fintech uses the score in one country")
    st.caption("Every assumption is visible and can be changed. Results are estimates, not forecasts.")
    names = sorted(both["country"].tolist())
    country = st.selectbox("Country", names, index=names.index("Liberia") if "Liberia" in names else 0)
    row = both[both["country"] == country].iloc[0]
    a1, a2 = st.columns(2)
    with a1:
        scored = st.number_input("Adults scored by the fintech", min_value=1000, value=100000, step=10000)
        green_share = st.slider("Share of excluded adults with sustainable practices (%)", 0, 100,
                                int(round(row["sustainability_score"])),
                                help="Default: share of firms using energy management measures in this country")
    with a2:
        uptake = st.slider("Share who accept the offer (%) – assumption", 0, 100, 30)
        loan = st.number_input("Average micro-loan (USD) – set by the lender", min_value=10, value=150, step=10)

    excluded = scored * (100 - row["inclusion_score"]) / 100
    green_excluded = excluded * green_share / 100
    new_clients = green_excluded * uptake / 100
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Excluded adults found", f"{excluded:,.0f}")
    r2.metric("Priority: sustainable but excluded", f"{green_excluded:,.0f}")
    r3.metric("New clients with a green micro-loan", f"{new_clients:,.0f}")
    r4.metric("Credit directed to sustainable practices", f"${new_clients * loan:,.0f}")
    st.caption(f"{country}: {row['inclusion_score']:.0f}% of adults have an account; "
               f"{row['sustainability_score']:.0f}% of firms use energy management measures.")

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
