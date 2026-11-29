# Green Inclusion Score

**An AI tool that helps fintechs, banks and microfinance institutions decide who to include first in formal finance, and how to encourage sustainable practices.**

10Alytics Global Hackathon 2026 · Finance track · SDG 12 (Responsible Consumption and Production)
Theme: *Expanding Production in the Face of Environmental Responsibility*

**Live demo:** https://team386-green-inclusion-score-hi3tqj6cghyvfs7nyegjmz.streamlit.app/
**Pitch deck:** [docs/Team386_Pitch_Deck.pdf](docs/Team386_Pitch_Deck.pdf)
**Team 386:** Doriane Fosso Kengni (team lead) · Faith Amanze

---

## 1. The problem

Millions of people and small businesses in Africa still have no access to formal financial services. When lenders do lend, they rarely look at whether a business uses resources efficiently, so money does not flow to the most sustainable practices.

Track question: *How can financial technology providers expand access to financial services and support business growth while encouraging responsible consumption, resource-efficient production, and environmentally sustainable investment?*

## 2. Our solution

1. **Inclusion model** – a machine learning model that gives each person an inclusion ranking score from 0 to 100 (a ranking, not a probability: a higher score means the profile is closer to people who have a bank account) and explains the 3 main reasons.
2. **Sustainability potential** – a transparent score from the person's practices (short checklist), with country context from World Bank data on firms' green practices and access to bank loans.
3. **2x2 segmentation** – inclusion x sustainability gives 4 segments, each with a recommended action for the fintech. Priority segment: *sustainable but excluded*.
4. **Web app** – dashboard by country, score simulator, impact page, data and limits page.

Principle: the AI explains its result and a human makes the final decision. The score is used to reach excluded people first, never to refuse anyone.

**What is new.** Credit scores usually ask one question: *can this person repay?* We add a second one: *does this person already save resources?* Crossing the two shows lenders where inclusion and SDG 12 meet, and the score is used to decide who to reach first, not who to refuse.

![Country dashboard](docs/img/dashboard.png)

## 3. Repository structure

```
├── app/app.py                     Streamlit app (dashboard, simulator, impact, data & limits)
├── src/model.py                   predict function used by the app
├── src/build_country_index.py     builds the country index from World Bank data
├── data/
│   ├── SOURCES.md                 every dataset, its link and licence
│   ├── README.md                  how to download the raw data
│   ├── raw/                       raw World Bank pulls (survey data not published, see data/README.md)
│   └── processed/                 country_index.csv used by the app
├── notebooks/                     01_eda, 02_inclusion_model
├── models/                        inclusion_model.pkl and feature_options.json
├── docs/                          model card, project proposal, impact assessment, pitch deck (PDF)
└── requirements.txt
```

## 4. Data

See [data/SOURCES.md](data/SOURCES.md).

| Dataset | Level | Use |
| --- | --- | --- |
| Financial Inclusion in Africa (FinScope surveys, 23,524 adults in Kenya, Rwanda, Tanzania, Uganda) | Individual | Inclusion model (target: has a bank account) |
| Global Findex (account ownership, % of adults) | Country | Inclusion score by country |
| World Bank Enterprise Surveys (firms with energy management measures; firms with a bank loan) | Country | Sustainability score and access to credit by country |

Note: the survey measures bank accounts only, while Global Findex also counts mobile money accounts, so country figures are higher.

## 5. Method

1. **Exploration** (`notebooks/01_eda.ipynb`): 23,524 adults, no missing values; account rates by country, gender, location, education and job type.
2. **Inclusion model** (`notebooks/02_inclusion_model.ipynb`): 80/20 stratified split. Baseline (majority class): ROC-AUC 0.50. Logistic regression: ROC-AUC 0.865, F1 0.507. Random forest: ROC-AUC 0.872, F1 0.527. We kept **logistic regression**: almost as accurate and fully explainable (each factor's direction and weight).
3. **Explainability**: for each person, the app shows the 3 factors that weigh most on the score. Full details in the [model card](docs/model_card.md).
4. **Fairness check**: recall and ROC-AUC by gender and by rural/urban location.
5. **Country index** (`src/build_country_index.py`): latest available year per country for account ownership, firms with energy management measures and firms with a bank loan; 158 countries, 136 with both scores.
6. **Segmentation**: for a country, both scores are compared with the medians of its region; for a person, a score of 50 or more counts as high (for practices: 3 of the 5). This gives the 4 segments.

## 6. Key results

1. **Phone access is the strongest signal.** 18.4% of adults with a mobile phone have a bank account, versus 1.7% without one (about 11x). It is also the model's strongest factor, which supports phone-based financial products.
2. **Education and formal work separate the included from the excluded.** Account rates go from 3.9% (no formal education) to 57.0% (vocational training), and from 2.1% (no income) to 77.5% (formal government job).
3. **Exclusion is concentrated.** Rural women: 8.5% with a bank account, versus 23.0% for urban men. The model finds 67% of account holders in rural areas versus 84% in towns, so it needs the most care where the need is greatest.
4. **Green effort is ahead of finance.** In 21 of 38 Sub-Saharan African countries, more firms use energy management measures than have a bank loan. 9 countries combine above-median sustainable potential with below-median inclusion: Malawi, Zimbabwe, Guinea, DR Congo, South Sudan, Benin, Madagascar, Somalia and Burundi.

*These are associations in survey data, not proof of cause.*

## 7. Impact

See [docs/impact_assessment.md](docs/impact_assessment.md) and the "Impact" page of the app, including the indicators a pilot would track to measure the environmental impact (practices adopted per client, share of credit going to green segments). Example: a fintech scoring 100,000 adults in Liberia would find about 47,800 excluded adults, including 9,560 with sustainable practices; with 30% uptake and a USD 150 micro-loan, that is about USD 430,000 directed to sustainable practices (stated assumptions, editable in the app).

## 8. Run locally

```bash
git clone https://github.com/kengnidoriane/team386-green-inclusion-score.git
cd team386-green-inclusion-score
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/build_country_index.py   # optional: refresh the country data
streamlit run app/app.py
```

Tested with Python 3.13 and Streamlit 1.67. The notebooks need the survey file in `data/raw/zindi/Train.csv` (see [data/README.md](data/README.md)).

## 9. Deployment (Streamlit Community Cloud)

1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **New app**, choose this repository, branch `main`, main file path `app/app.py`.
3. Click **Deploy**. Every push to `main` updates the live app.

## 10. Limitations and ethics

- Survey data, not real customer data: the model shows patterns, it does not decide who gets a loan.
- The model covers Kenya, Rwanda, Tanzania and Uganda only (surveys from 2016 to 2018). Extending it to Liberia or Nigeria means training and testing a new model, for example on Global Findex 2025 individual data.
- The score is used for outreach to excluded people, never to refuse credit. A human validates every decision.
- Gender and family status appear among the model's factors because exclusion is concentrated in these groups; they are used to reach these groups first.
- The sustainability score is self-declared and simple by design: it is explained, not hidden.
- No personal data is stored by the app.

## 11. Team

| Member | Role |
| --- | --- |
| Doriane Fosso Kengni | Team lead: problem framing, country data, app, deployment, pitch |
| Faith Amanze | Data exploration, inclusion model, evaluation and explainability |

## License

MIT, see [LICENSE](LICENSE).
