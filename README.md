# Green Inclusion Score

**An AI tool that helps fintechs, banks and microfinance institutions decide who to include first in formal finance, and how to encourage sustainable practices.**

10Alytics Global Hackathon 2026 · Finance track · SDG 12 (Responsible Consumption and Production)
Theme: *Expanding Production in the Face of Environmental Responsibility*

**Live demo:** _link to add after deployment_
**Team 386:** Doriane Fosso Kengni (team lead) · Faith Amanze

---

## 1. The problem

Millions of people and small businesses in Africa still have no access to formal financial services. When lenders do lend, they rarely look at whether a business uses resources efficiently, so money does not flow to the most sustainable practices.

Track question: *How can financial technology providers expand access to financial services and support business growth while encouraging responsible consumption, resource-efficient production, and environmentally sustainable investment?*

## 2. Our solution

1. **Inclusion model** – a machine learning model that predicts the probability that a person has or uses a formal account, and explains the main reasons.
2. **Sustainability potential** – a transparent score from the person's practices (short checklist), with country context from World Bank data on firms' green practices and access to bank loans.
3. **2x2 segmentation** – inclusion x sustainability gives 4 segments, each with a recommended action for the fintech. Priority segment: *sustainable but excluded*.
4. **Web app** – dashboard by country, score simulator, impact page, data and limits page.

Principle: the AI explains its result and a human makes the final decision.

## 3. Repository structure

```
├── app/app.py               Streamlit app (dashboard, simulator, impact, data & limits)
├── src/model.py             predict function used by the app
├── data/
│   ├── SOURCES.md           every dataset, its link and licence
│   ├── README.md            how to download the raw data
│   ├── raw/                 raw files (not all are published, see data/README.md)
│   └── processed/           cleaned files used by the app
├── notebooks/               01_eda, 02_inclusion_model, 03_country_index
├── models/                  trained model (inclusion_model.pkl) and feature options
├── docs/                    project proposal, impact assessment, pitch deck (PDF)
└── requirements.txt
```

## 4. Data

See [data/SOURCES.md](data/SOURCES.md). Main sources: Financial Inclusion in Africa (individual level), Global Findex 2025 (country level), World Bank Enterprise Surveys (firms' green practices and bank loans).

## 5. Method

- Data cleaning and exploratory analysis: _to complete_
- Inclusion model: baseline, then stronger model; metrics (accuracy, F1, ROC-AUC): _to complete_
- Explainability (most important factors) and fairness check by gender and rural/urban: _to complete_
- Country index (inclusion x sustainability): _to complete_

## 6. Key results

_To complete: 3 key insights with numbers._

## 7. Impact

See [docs/impact_assessment.md](docs/impact_assessment.md).

## 8. Run locally

```bash
git clone https://github.com/<your-account>/team386-green-inclusion-score.git
cd team386-green-inclusion-score
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/app.py
```

## 9. Deployment (Streamlit Community Cloud)

1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **New app**, choose this repository, branch `main`, main file path `app/app.py`.
3. Click **Deploy**. The public link is added at the top of this README.

## 10. Limitations and ethics

- Survey data, not real customer data: the model shows patterns, it does not decide who gets a loan.
- The sustainability score is self-declared and simple by design: it is explained, not hidden.
- Fairness is checked by gender and rural/urban; a human validates every decision.
- No personal data is stored by the app.

## 11. Team

| Member | Role |
| --- | --- |
| Doriane Fosso Kengni | Team lead: problem framing, country data, app, deployment, pitch |
| Faith Amanze | Data exploration, inclusion model, evaluation and explainability |

## License

MIT, see [LICENSE](LICENSE).
