"""Green Inclusion Score – Streamlit app (Team 386, 10Alytics Global Hackathon 2026)."""
import re
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))
from src import model  # noqa: E402

DATA = ROOT / "data" / "processed"
GITHUB = "https://github.com/kengnidoriane/team386-green-inclusion-score"

# Palette shared with the pitch deck
INK, GREEN, AMBER, GREY, BODY, MUTED = "#10302A", "#1A7A50", "#E9A23B", "#9AA8A2", "#3E5550", "#5C716B"

st.set_page_config(page_title="Green Inclusion Score – Team 386", page_icon="🌱", layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap');
html, body, [class*="css"], p, li, label, input, textarea, button { font-family: 'Inter', Arial, sans-serif; }
h1, h2, h3, h4 { font-family: 'Space Grotesk', Arial, sans-serif !important; color: #10302A; letter-spacing: -0.01em; }
.block-container { padding-top: 4rem; max-width: 1250px; }
[data-testid="stSidebar"] { background: #10302A; }
[data-testid="stSidebar"] * { color: #F6F7F2 !important; }
[data-testid="stHeadingWithActionElements"] h3, h3 { margin-top: 1.4rem; }
.eyebrow { font-family: 'Space Grotesk', Arial, sans-serif; font-size: 0.85rem; font-weight: 700; letter-spacing: 0.08em;
           text-transform: uppercase; color: #1A7A50; margin-bottom: 0.2rem; }
.hero { background: #10302A; border-radius: 18px; padding: 2.2rem 2.4rem; margin-bottom: 1.4rem; }
.hero .eyebrow { color: #E9A23B; }
.hero h1 { color: #F6F7F2 !important; font-size: 3rem; margin: 0.2rem 0 0.6rem 0; }
.hero p { color: #BFD8D0; font-size: 1.15rem; margin: 0; max-width: 760px; }
.hero .tag { color: #E9A23B; font-family: 'Space Grotesk', Arial, sans-serif; font-weight: 700; font-size: 1.1rem; margin-top: 1rem; }
.lead { color: #3E5550; font-size: 1.05rem; margin-top: -0.4rem; margin-bottom: 1.2rem; max-width: 820px; }
.card { background: #FDFDFA; border: 1px solid #D9E0DC; border-radius: 14px; padding: 1.1rem 1.3rem; height: 100%; }
.card h4 { color: #10302A; margin: 0.2rem 0 0.4rem 0; font-size: 1.15rem; }
.card p { color: #3E5550; margin: 0; font-size: 0.97rem; }
.card .num { font-family: 'Space Grotesk', Arial, sans-serif; color: #1A7A50; font-weight: 700; font-size: 1.6rem; }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0.9rem; margin: 0.2rem 0 0.6rem 0; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0.9rem; margin-bottom: 0.6rem; }
.stat { background: #FDFDFA; border: 1px solid #D9E0DC; border-radius: 14px; padding: 1rem 1.2rem; }
.stat .num { font-family: 'Space Grotesk', Arial, sans-serif; font-size: 2.1rem; font-weight: 700; color: #1A7A50; margin: 0; line-height: 1.1; }
.stat .label { color: #3E5550; font-size: 0.95rem; margin: 0.4rem 0 0 0; line-height: 1.35; }
.note { background: #E7EEE9; border-left: 4px solid #1A7A50; border-radius: 10px; padding: 0.9rem 1.1rem; color: #10302A; margin: 1rem 0; }
.segment { border-radius: 14px; padding: 1.2rem 1.4rem; border: 2px solid #D9E0DC; background: #FDFDFA; margin-bottom: 1rem; }
.segment.priority { border: 3px solid #E9A23B; background: #FCF3E3; }
.segment .label { font-size: 0.8rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: #5C716B; margin: 0; }
.segment h3 { margin: 0.2rem 0 0.4rem 0 !important; font-size: 1.6rem; }
.segment p { margin: 0; color: #3E5550; }
.score { background: #FDFDFA; border: 1px solid #D9E0DC; border-radius: 14px; padding: 1rem 1.2rem; height: 100%; }
.score .name { color: #5C716B; font-size: 0.85rem; font-weight: 600; margin: 0; }
.score .value { font-family: 'Space Grotesk', Arial, sans-serif; font-size: 2.2rem; font-weight: 700; color: #1A7A50; margin: 0.1rem 0; line-height: 1.1; }
.score .meaning { color: #10302A; font-weight: 600; margin: 0; font-size: 0.95rem; }
.bar { height: 8px; background: #E7EEE9; border-radius: 6px; margin: 0.5rem 0; }
.bar > div { height: 8px; background: #1A7A50; border-radius: 6px; }
.reason { display: flex; gap: 0.6rem; align-items: baseline; padding: 0.45rem 0; border-bottom: 1px solid #E7EEE9; }
.pill { font-size: 0.78rem; font-weight: 700; border-radius: 999px; padding: 0.1rem 0.55rem; white-space: nowrap; }
.pill.up { background: #DCEFE4; color: #135C3C; }
.pill.down { background: #F6E3C6; color: #7A4A0B; }
.placeholder { border: 2px dashed #C9D3CE; border-radius: 14px; padding: 1.3rem; color: #3E5550; }
.mini { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 0.8rem; font-size: 0.85rem; }
.mini div { background: #FDFDFA; border: 1px solid #D9E0DC; border-radius: 8px; padding: 0.5rem; }
.mini .prio { border: 2px solid #E9A23B; background: #FCF3E3; font-weight: 600; }
@media (min-width: 900px) {
  div[data-testid="stColumn"]:has(.sticky-result) { position: sticky; top: 4.5rem; align-self: flex-start; }
}
@media (max-width: 640px) {
  .hero { padding: 1.5rem 1.3rem; }
  .hero h1 { font-size: 2.1rem; }
  .hero p { font-size: 1rem; }
  .stat .num { font-size: 1.8rem; }
  .stats { grid-template-columns: 1fr; }
}
.footer { color: #5C716B; font-size: 0.85rem; margin-top: 2.5rem; border-top: 1px solid #D9E0DC; padding-top: 0.8rem; }
</style>
""",
    unsafe_allow_html=True,
)

PAGES = ["Overview", "Country dashboard", "Score simulator", "Impact", "Data & limits"]
ICONS = {"Overview": "🏠", "Country dashboard": "🌍", "Score simulator": "🧮", "Impact": "📈", "Data & limits": "📄"}

# Sustainability checklist: transparent, self-declared practices (equal weights)
PRACTICES = [
    ("Buys only what it expects to sell", "Avoids overstock and spoilage"),
    ("Uses energy-saving equipment", "Solar, efficient fridge or stove"),
    ("Reuses or recycles materials", "Packaging, containers, offcuts"),
    ("Repairs instead of replacing", "Equipment and tools"),
    ("Keeps records of sales and losses", "Paper, phone or app"),
]

# 2x2 segments: (inclusion high?, sustainability high?) -> (name, action)
SEGMENTS = {
    (True, True): ("Green champions", "Offer green growth loans to scale what already works."),
    (False, True): ("Sustainable but excluded",
                    "Priority: open an account and offer a micro-loan whose terms improve as waste falls."),
    (True, False): ("Included, not yet green", "Offer efficiency incentives and green savings products."),
    (False, False): ("Excluded and vulnerable",
                     "Start with a basic account plus financial and sustainability literacy."),
}

FIELD_LABELS = {
    "country": "Country", "location_type": "Location", "cellphone_access": "Has a mobile phone",
    "household_size": "Household size", "age_of_respondent": "Age", "gender_of_respondent": "Gender",
    "relationship_with_head": "Relationship with head of household", "marital_status": "Marital status",
    "education_level": "Education level", "job_type": "Type of work",
}
FIELD_ORDER = ["country", "location_type", "gender_of_respondent", "age_of_respondent", "household_size",
               "cellphone_access", "education_level", "job_type", "relationship_with_head", "marital_status"]
DEFAULTS = {"cellphone_access": "Yes", "education_level": "Primary education", "job_type": "Self employed",
            "relationship_with_head": "Head of Household", "marital_status": "Married/Living together",
            "gender_of_respondent": "Female", "location_type": "Rural", "age_of_respondent": 30, "household_size": 4}

# Ready-made profiles for a quick demo (values of the survey; the model decides the score)
EXAMPLES = {
    "Rural woman trader": (
        {"country": "Uganda", "location_type": "Rural", "gender_of_respondent": "Female", "age_of_respondent": 34,
         "household_size": 6, "cellphone_access": "Yes", "education_level": "Primary education",
         "job_type": "Self employed", "relationship_with_head": "Spouse", "marital_status": "Married/Living together"},
        [True, True, True, False, True]),
    "Urban salaried man": (
        {"country": "Kenya", "location_type": "Urban", "gender_of_respondent": "Male", "age_of_respondent": 38,
         "household_size": 3, "cellphone_access": "Yes", "education_level": "Tertiary education",
         "job_type": "Formally employed Private", "relationship_with_head": "Head of Household",
         "marital_status": "Married/Living together"},
        [False, True, False, False, False]),
    "Young farmer, no phone": (
        {"country": "Tanzania", "location_type": "Rural", "gender_of_respondent": "Male", "age_of_respondent": 22,
         "household_size": 7, "cellphone_access": "No", "education_level": "No formal education",
         "job_type": "Farming and Fishing", "relationship_with_head": "Child", "marital_status": "Single/Never Married"},
        [False, False, True, True, False]),
}


@st.cache_data
def load_countries():
    path = DATA / "country_index.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df["region"] = df["region"].astype(str).str.strip()  # the World Bank API adds trailing spaces
    return df


def header(eyebrow: str, title: str, lead: str = "") -> None:
    st.markdown(f'<p class="eyebrow">{eyebrow}</p>', unsafe_allow_html=True)
    st.title(title)
    if lead:
        st.markdown(f'<p class="lead">{lead}</p>', unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def stat_cards(items) -> None:
    """Number cards in a grid: equal heights, labels wrap, stack on small screens."""
    cards = "".join(f'<div class="stat"><p class="num">{num}</p><p class="label">{label}</p></div>'
                    for num, label in items)
    st.markdown(f'<div class="stats">{cards}</div>', unsafe_allow_html=True)


def pretty(value) -> str:
    """Display text for survey answers (the value sent to the model is unchanged)."""
    return str(value).replace("Seperated", "Separated").replace("Dont", "Don't")


def pct(value) -> str:
    """Percentage for display, or a dash when the survey has no figure."""
    return "–" if pd.isna(value) else f"{value:.0f}%"


def year(value) -> str:
    return "" if pd.isna(value) else f" ({int(value)})"


def ssa_view(df: pd.DataFrame):
    """Sub-Saharan African countries with both scores, and the regional medians."""
    ssa = df[df["region"] == "Sub-Saharan Africa"]
    both = ssa.dropna(subset=["inclusion_score", "sustainability_score"])
    return ssa, both, both["inclusion_score"].median(), both["sustainability_score"].median()


def segment_card(name: str, action: str, label: str = "Segment") -> str:
    css = "segment priority" if name == "Sustainable but excluded" else "segment"
    return f'<div class="{css}"><p class="label">{label}</p><h3>{name}</h3><p>{action}</p></div>'


def footer() -> None:
    st.markdown(
        f'<div class="footer">Team 386 · Doriane Fosso Kengni · Faith Amanze · 10Alytics Global Hackathon 2026 · '
        f'Finance track · SDG 12 · <a href="{GITHUB}">Code on GitHub</a></div>',
        unsafe_allow_html=True,
    )


def go_to(page: str) -> None:
    st.session_state["page"] = page


def load_example(name: str) -> None:
    profile, practices = EXAMPLES[name]
    for field, value in profile.items():
        st.session_state[f"f_{field}"] = value
    for i, ticked in enumerate(practices):
        st.session_state[f"p_{i}"] = ticked
    st.session_state.pop("result", None)


# Widget values are dropped when their page is not shown; re-assigning keeps the simulator inputs
for _key in list(st.session_state):
    if _key.startswith(("f_", "p_")):
        st.session_state[_key] = st.session_state[_key]

# ---------------- sidebar ----------------
with st.sidebar:
    st.markdown("## 🌱 Green Inclusion Score")
    st.caption("Grow more, waste less.")
    page = st.radio("Navigate", PAGES, key="page", format_func=lambda p: f"{ICONS[p]}  {p}")
    st.divider()
    st.caption("10Alytics Global Hackathon 2026 · Finance track · SDG 12")
    st.caption("Team 386: Doriane Fosso Kengni (lead) · Faith Amanze")
    st.markdown(f"[Code on GitHub]({GITHUB})")

countries = load_countries()

# ---------------- Overview ----------------
if page == "Overview":
    st.markdown(
        """
<div class="hero">
  <p class="eyebrow">10Alytics Global Hackathon 2026 · Finance track · SDG 12</p>
  <h1>Green Inclusion Score</h1>
  <p>An AI tool that helps fintechs, banks and microfinance institutions reach excluded people first,
     and direct credit to people who already save resources.</p>
  <p class="tag">Grow more, waste less.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    if countries is not None:
        ssa, both, _, _ = ssa_view(countries)
        stat_cards([
            ("86%", "of adults in the East African survey have no bank account"),
            (f"{(ssa['inclusion_score'] < 50).sum()} of {len(ssa)}",
             "Sub-Saharan African countries where most adults have no account"),
            (f"{(both['sustainability_score'] > both['firms_bank_loan']).sum()} of {len(both)}",
             "countries where more firms save energy than have a bank loan"),
        ])

    st.subheader("How it works")
    st.markdown(
        '<div class="cards">'
        '<div class="card"><p class="num">1</p><h4>Inclusion score</h4><p>A machine learning model ranks people '
        'from 0 to 100 by how close they are to adults who have a bank account, and explains why.</p></div>'
        '<div class="card"><p class="num">2</p><h4>Sustainable potential</h4><p>A short, transparent checklist '
        'of practices, with country context from World Bank data on firms.</p></div>'
        '<div class="card"><p class="num">3</p><h4>Segment and action</h4><p>Four segments, each with a clear '
        'action for the lender. Priority: people who are sustainable but excluded.</p></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.subheader("Explore")
    b1, b2, b3 = st.columns(3)
    b1.button("🧮  Score a profile", on_click=go_to, args=("Score simulator",), type="primary", width="stretch")
    b2.button("🌍  See the country dashboard", on_click=go_to, args=("Country dashboard",), width="stretch")
    b3.button("📈  Estimate the impact", on_click=go_to, args=("Impact",), width="stretch")
    note("<b>Human in the loop.</b> The AI explains each score and a person makes the final decision. "
         "The score is used to reach excluded people first, never to refuse anyone.")

# ---------------- Country dashboard ----------------
elif page == "Country dashboard":
    header("Country picture", "Inclusion and sustainable potential by country",
           "Each dot is a country: how many adults have an account, and how many firms use energy "
           "management measures. Pick a country to see what a lender should do there.")
    if countries is None:
        st.info("Country data not loaded yet: run `python src/build_country_index.py` (see data/README.md).")
    else:
        regions = ["All regions"] + sorted(countries["region"].dropna().unique().tolist())
        default = regions.index("Sub-Saharan Africa") if "Sub-Saharan Africa" in regions else 0
        c_reg, c_spot = st.columns(2)
        region = c_reg.selectbox("Region", regions, index=default)
        df = countries if region == "All regions" else countries[countries["region"] == region]
        both = df.dropna(subset=["inclusion_score", "sustainability_score"])
        names = sorted(df["country"].tolist())
        spot_name = c_spot.selectbox("Country spotlight", names,
                                     index=names.index("Liberia") if "Liberia" in names else 0)
        spot = df[df["country"] == spot_name].iloc[0]

        if not both.empty:
            x_mid = both["inclusion_score"].median()
            y_mid = both["sustainability_score"].median()
            focus = {"LBR": "Liberia", "NGA": "Nigeria"}
            plot = both.assign(highlight=both["iso3"].map(focus).fillna("Other countries"))
            if spot["iso3"] not in focus:
                plot.loc[plot["iso3"] == spot["iso3"], "highlight"] = "Selected country"
            plot = plot.assign(label=plot["country"].where(plot["highlight"] != "Other countries", ""))
            fig = px.scatter(
                plot, x="inclusion_score", y="sustainability_score", text="label", color="highlight",
                hover_name="country",
                hover_data={"label": False, "highlight": False, "inclusion_score": ":.1f",
                            "sustainability_score": ":.1f", "firms_bank_loan": ":.1f"},
                color_discrete_map={"Other countries": GREY, "Liberia": AMBER, "Nigeria": GREEN,
                                    "Selected country": INK},
                category_orders={"highlight": ["Liberia", "Nigeria", "Selected country", "Other countries"]},
                labels={"inclusion_score": "Adults with an account (%)",
                        "sustainability_score": "Firms with energy management measures (%)",
                        "firms_bank_loan": "Firms with a bank loan (%)"},
            )
            y_top = max(60, plot["sustainability_score"].max() + 5)
            fig.add_shape(type="rect", x0=0, x1=x_mid, y0=y_mid, y1=y_top,
                          fillcolor=AMBER, opacity=0.10, line_width=0, layer="below")
            quadrant = [  # (x, y, x anchor, y anchor, text, colour)
                (1.5, y_top - 1.5, "left", "top", "<b>Sustainable but excluded · priority</b>", "#7A4A0B"),
                (98.5, y_top - 1.5, "right", "top", "Green champions", MUTED),
                (1.5, 1.5, "left", "bottom", "Excluded and vulnerable", MUTED),
                (98.5, 1.5, "right", "bottom", "Included, not yet green", MUTED),
            ]
            for x, y, xa, ya, text, colour in quadrant:
                fig.add_annotation(x=x, y=y, xanchor=xa, yanchor=ya, showarrow=False, text=text,
                                   font={"color": colour, "size": 13})
            fig.add_hline(y=y_mid, line_dash="dash", line_color=MUTED)
            fig.add_vline(x=x_mid, line_dash="dash", line_color=MUTED)
            fig.update_traces(marker={"size": 13, "line": {"width": 1, "color": "white"}},
                              textposition="top center", textfont={"size": 14, "color": INK})
            fig.update_layout(template="plotly_white", height=560, legend_title_text="",
                              legend={"orientation": "h", "y": 1.08, "x": 0},
                              margin={"l": 10, "r": 10, "t": 40, "b": 10},
                              xaxis={"range": [0, 100]}, yaxis={"range": [0, y_top]},
                              paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FDFDFA")
            st.plotly_chart(fig, width="stretch")
            st.caption("Dashed lines: medians of the countries shown. Hover a dot to see the country.")

        st.subheader(f"Spotlight: {spot_name}")
        if pd.isna(spot["sustainability_score"]) or pd.isna(spot["inclusion_score"]) or both.empty:
            stat_cards([
                (pct(spot["inclusion_score"]), f"adults with an account{year(spot['account_ownership_year'])}"),
                ("–", "no firm survey on energy measures yet for this country"),
            ])
        else:
            high_inc = spot["inclusion_score"] >= both["inclusion_score"].median()
            high_sus = spot["sustainability_score"] >= both["sustainability_score"].median()
            seg_name, seg_action = SEGMENTS[(high_inc, high_sus)]
            left, right = st.columns([3, 2], gap="large")
            with left:
                stat_cards([
                    (pct(spot["inclusion_score"]), f"adults with an account{year(spot['account_ownership_year'])}"),
                    (pct(spot["sustainability_score"]),
                     f"firms with energy management measures{year(spot['firms_energy_management_year'])}"),
                    (pct(spot["firms_bank_loan"]), "firms with a bank loan"),
                ])
            with right:
                st.markdown(segment_card(seg_name, seg_action, "Country segment · action for lenders"),
                            unsafe_allow_html=True)

        def segment(row):
            if pd.isna(row["sustainability_score"]) or pd.isna(row["inclusion_score"]) or both.empty:
                return "No firm survey yet"
            high_inc = row["inclusion_score"] >= both["inclusion_score"].median()
            high_sus = row["sustainability_score"] >= both["sustainability_score"].median()
            return SEGMENTS[(high_inc, high_sus)][0]

        table = df.assign(segment=df.apply(segment, axis=1))[
            ["country", "inclusion_score", "account_ownership_year", "sustainability_score",
             "firms_bank_loan", "segment"]
        ].sort_values("inclusion_score")
        st.subheader("All countries")
        st.dataframe(
            table, hide_index=True, width="stretch", placeholder="–",
            column_config={
                "country": st.column_config.TextColumn("Country", width="medium"),
                "inclusion_score": st.column_config.ProgressColumn(
                    "Adults with an account", format="%.0f%%", min_value=0, max_value=100),
                "account_ownership_year": st.column_config.NumberColumn("Year", format="%d"),
                "sustainability_score": st.column_config.NumberColumn("Firms with energy measures", format="%.0f%%"),
                "firms_bank_loan": st.column_config.NumberColumn("Firms with a bank loan", format="%.0f%%"),
                "segment": st.column_config.TextColumn(
                    "Segment", help="Compared with the medians of the countries shown"),
            },
        )
        st.download_button("Download the data (CSV)", table.to_csv(index=False).encode("utf-8"),
                           "green_inclusion_countries.csv", "text/csv")

# ---------------- Score simulator ----------------
elif page == "Score simulator":
    header("Score simulator", "Score a profile",
           "Describe a person and their practices, or start from an example. "
           "The AI explains its result; a person makes the final decision.")
    if not model.is_ready():
        st.warning("Inclusion model not connected yet (models/inclusion_model.pkl and feature_options.json).")
    else:
        options = model.feature_options()
        fields = [f for f in FIELD_ORDER if f in options] + [f for f in options if f not in FIELD_ORDER]
        for field in fields:  # initial values, once per session
            if f"f_{field}" not in st.session_state:
                default = DEFAULTS.get(field)
                if options[field] == "number":
                    st.session_state[f"f_{field}"] = default if isinstance(default, int) else 30
                else:
                    st.session_state[f"f_{field}"] = default if default in options[field] else options[field][0]

        ex_cols = st.columns([1.1, 1, 1, 1], vertical_alignment="center")
        ex_cols[0].markdown("**Try an example:**")
        for col, name in zip(ex_cols[1:], EXAMPLES):
            col.button(name, on_click=load_example, args=(name,), width="stretch")

        form_col, result_col = st.columns([1.25, 1], gap="large")
        with form_col:
            with st.form("profile_form", border=True):
                st.markdown("#### 1. Profile")
                pairs = st.columns(2)
                profile = {}
                for i, field in enumerate(fields):
                    label = FIELD_LABELS.get(field, field.replace("_", " ").capitalize())
                    with pairs[i % 2]:
                        if options[field] == "number":
                            profile[field] = st.number_input(label, min_value=0, max_value=100, key=f"f_{field}")
                        else:
                            profile[field] = st.selectbox(label, options[field], key=f"f_{field}",
                                                          format_func=pretty)
                st.markdown("#### 2. Practices")
                answers = [st.checkbox(label, help=detail, key=f"p_{i}")
                           for i, (label, detail) in enumerate(PRACTICES)]
                submitted = st.form_submit_button("Compute the score", type="primary", width="stretch")

        if submitted:
            proba, reasons = model.predict(profile)
            st.session_state["result"] = {
                "inclusion": round(100 * proba),
                "sustainability": round(100 * sum(answers) / len(PRACTICES)),
                "practices": sum(answers),
                "reasons": reasons,
            }

        with result_col:
            st.markdown('<div class="sticky-result"></div>', unsafe_allow_html=True)
            result = st.session_state.get("result")
            if result is None:
                st.markdown(
                    '<div class="placeholder"><b>Your result will appear here.</b><br>'
                    'Fill the profile, tick the practices and click <i>Compute the score</i>. '
                    'The person lands in one of four segments:'
                    '<div class="mini"><div class="prio">Sustainable but excluded · priority</div>'
                    '<div>Green champions</div><div>Excluded and vulnerable</div>'
                    '<div>Included, not yet green</div></div></div>',
                    unsafe_allow_html=True,
                )
            else:
                inc, sus = result["inclusion"], result["sustainability"]
                name, action = SEGMENTS[(inc >= 50, sus >= 50)]
                st.markdown(segment_card(name, action, "Segment · recommended action"), unsafe_allow_html=True)
                inc_meaning = ("Profile close to account holders" if inc >= 50
                               else "Profile close to excluded adults: reach out first")
                sus_meaning = "High potential" if sus >= 50 else "Low potential"
                a, b = st.columns(2)
                a.markdown(f'<div class="score"><p class="name">Inclusion ranking score</p><p class="value">{inc}/100</p>'
                           f'<div class="bar"><div style="width:{inc}%"></div></div>'
                           f'<p class="meaning">{inc_meaning}</p></div>', unsafe_allow_html=True)
                b.markdown(f'<div class="score"><p class="name">Sustainable potential</p><p class="value">{sus}/100</p>'
                           f'<div class="bar"><div style="width:{sus}%"></div></div>'
                           f'<p class="meaning">{sus_meaning} · {result["practices"]} of {len(PRACTICES)} practices'
                           f'</p></div>', unsafe_allow_html=True)
                if result["reasons"]:
                    st.markdown("#### Why this inclusion score")
                    rows = []
                    for reason in result["reasons"]:
                        m = re.match(r"^(.*?): (.*) (raises|lowers) the chance$", reason)
                        if m:
                            factor, value, direction = m.groups()
                            pill = ('<span class="pill up">▲ raises</span>' if direction == "raises"
                                    else '<span class="pill down">▼ lowers</span>')
                            rows.append(f'<div class="reason">{pill}<span><b>{factor}</b>: {pretty(value)}</span></div>')
                        else:
                            rows.append(f'<div class="reason"><span>{pretty(reason)}</span></div>')
                    st.markdown("".join(rows), unsafe_allow_html=True)
                st.caption("The inclusion score is a ranking from 0 to 100, not a probability: a higher score means "
                           "the profile is more similar to people who have an account. Model trained on survey data "
                           "from Kenya, Rwanda, Tanzania and Uganda; it is not valid for other countries. "
                           "The score is used to reach excluded people first, never to refuse anyone.")

# ---------------- Impact ----------------
elif page == "Impact":
    header("Expected impact", "What a lender could achieve",
           "Figures from open data; every scenario assumption is visible and can be changed.")
    if countries is None:
        st.info("Country data not loaded yet: run `python src/build_country_index.py`.")
        st.stop()
    ssa, both, x_mid, y_mid = ssa_view(countries)
    priority = both[(both["sustainability_score"] >= y_mid) & (both["inclusion_score"] < x_mid)]
    unfunded = (both["sustainability_score"] > both["firms_bank_loan"]).sum()

    st.subheader("1. The size of the problem in Sub-Saharan Africa")
    stat_cards([
        (f"{ssa['inclusion_score'].median():.0f}%", "median share of adults with an account"),
        (f"{(ssa['inclusion_score'] < 50).sum()} of {len(ssa)}", "countries where most adults have no account"),
        (f"{len(priority)}", "priority countries: sustainable potential above the median, inclusion below it"),
        (f"{unfunded} of {len(both)}", "countries where more firms save energy than have a bank loan"),
    ])
    st.caption("Source: Global Findex and World Bank Enterprise Surveys, latest year available per country.")

    st.subheader("2. Who is left out")
    st.caption("FinScope survey of 23,524 adults in Kenya, Rwanda, Tanzania and Uganda.")
    stat_cards([
        ("86%", "of adults have no bank account"),
        ("8.5%", "of rural women have a bank account, versus 23.0% of urban men"),
        ("1.7%", "of adults without a phone have a bank account, versus 18.4% with a phone"),
    ])

    st.subheader("3. Priority countries for green inclusive finance")
    st.dataframe(
        priority.sort_values("sustainability_score", ascending=False)[
            ["country", "inclusion_score", "sustainability_score", "firms_bank_loan"]],
        hide_index=True, width="stretch",
        column_config={
            "country": "Country",
            "inclusion_score": st.column_config.NumberColumn("Adults with an account", format="%.0f%%"),
            "sustainability_score": st.column_config.NumberColumn("Firms with energy measures", format="%.0f%%"),
            "firms_bank_loan": st.column_config.NumberColumn("Firms with a bank loan", format="%.0f%%"),
        },
    )

    st.subheader("4. Scenario: a fintech uses the score in one country")
    names = sorted(both["country"].tolist())
    a1, a2 = st.columns(2, gap="large")
    with a1:
        country = st.selectbox("Country", names, index=names.index("Liberia") if "Liberia" in names else 0)
        row = both[both["country"] == country].iloc[0]
        scored = st.number_input("Adults scored by the fintech", min_value=1000, value=100000, step=10000)
        green_share = st.slider("Share of excluded adults with sustainable practices (%)", 0, 100,
                                int(round(row["sustainability_score"])),
                                help="Default: share of firms using energy management measures in this country")
    with a2:
        uptake = st.slider("Share who accept the offer (%), assumption", 0, 100, 30)
        loan = st.number_input("Average micro-loan (USD), set by the lender", min_value=10, value=150, step=10)

    excluded = scored * (100 - row["inclusion_score"]) / 100
    green_excluded = excluded * green_share / 100
    new_clients = green_excluded * uptake / 100
    stat_cards([
        (f"{excluded:,.0f}", "excluded adults found"),
        (f"{green_excluded:,.0f}", "sustainable but excluded: the priority"),
        (f"{new_clients:,.0f}", "new clients with a green micro-loan"),
        (f"${new_clients * loan:,.0f}", "of credit directed to sustainable practices"),
    ])

    funnel = go.Figure(go.Funnel(
        y=["Adults scored", "Excluded", "Sustainable but excluded", "New clients"],
        x=[scored, excluded, green_excluded, new_clients],
        texttemplate="%{value:,.0f}", textfont={"size": 15}, marker={"color": [GREY, MUTED, AMBER, GREEN]},
        connector={"fillcolor": "#E7EEE9"},
    ))
    funnel.update_layout(template="plotly_white", height=340, margin={"l": 10, "r": 10, "t": 20, "b": 10},
                         yaxis={"tickfont": {"size": 14, "color": INK}},
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(funnel, width="stretch")
    st.caption(f"{country}: {row['inclusion_score']:.0f}% of adults have an account; "
               f"{row['sustainability_score']:.0f}% of firms use energy management measures. "
               "Estimates, not forecasts.")

    st.subheader("5. How a pilot measures the environmental impact")
    st.markdown(
        "| Indicator | Source | How often |\n| --- | --- | --- |\n"
        "| Practices adopted per client (out of 5) | Checklist repeated at each loan renewal | Every 6 months |\n"
        "| Share of new credit going to green segments | Lender's loan records | Monthly |\n"
        "| Clients whose practices improve and who get better loan terms | Lender's loan records | Every 6 months |\n"
        "| Stock losses and spoilage reported by traders | Short question at each renewal | Every 6 months |\n"
        "| Repayment rate by segment | Lender's loan records | Monthly |"
    )
    st.caption("Baseline: the checklist answers at onboarding. A pilot would also verify practices with transaction data.")

# ---------------- Data & limits ----------------
else:
    header("Transparency", "Data, method and limits")
    st.subheader("Data")
    st.markdown(
        "| Dataset | Level | Use |\n| --- | --- | --- |\n"
        "| [Financial Inclusion in Africa](https://zindi.africa/competitions/financial-inclusion-in-africa/data) "
        "(FinScope surveys, 23,524 adults) | Individual | Inclusion model (target: has a bank account) |\n"
        "| [Global Findex](https://www.worldbank.org/en/publication/globalfindex) | Country | "
        "Adults with an account, including mobile money |\n"
        "| [World Bank Enterprise Surveys](https://www.enterprisesurveys.org/en/data) | Country | "
        "Firms with energy management measures; firms with a bank loan |"
    )
    st.subheader("The inclusion model")
    stat_cards([
        ("0.865", "ROC-AUC, logistic regression (kept: explainable)"),
        ("0.872", "ROC-AUC, random forest"),
        ("0.50", "ROC-AUC, baseline"),
    ])
    card = ROOT / "docs" / "model_card.md"
    if card.exists():
        st.markdown(card.read_text(encoding="utf-8"))
    st.subheader("Segments")
    st.markdown(
        "- A person's inclusion score counts as high from 50/100; sustainable potential counts as high from "
        "3 of the 5 practices.\n"
        "- A country is compared with the medians of the countries shown on the dashboard."
    )
    st.subheader("Limits")
    st.markdown(
        "- **Survey data, not real customers**: the model shows patterns; it does not decide who gets a loan.\n"
        "- **Weaker where the need is greatest**: it finds 67% of account holders in rural areas versus 84% "
        "in towns, so a person validates every case and outreach is stronger there.\n"
        "- **Four countries only**: the model covers Kenya, Rwanda, Tanzania and Uganda (surveys from 2016 to 2018).\n"
        "- **Self-declared practices**: the checklist is simple and visible; a pilot would verify it with "
        "transaction data.\n"
        "- **Definitions differ**: the survey counts bank accounts only; Global Findex also counts mobile money.\n"
        "- **Privacy**: the app stores no personal data."
    )

footer()
