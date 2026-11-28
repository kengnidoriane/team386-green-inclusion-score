# How to get the data

Put every raw file in `data/raw/` with the names below. Cleaned files produced by the notebooks go in `data/processed/`.

## 1. Financial Inclusion in Africa (individual level) – Faith
- Download: https://zindi.africa/competitions/financial-inclusion-in-africa/data (free Zindi account)
- Save as: `data/raw/zindi/Train.csv`, `data/raw/zindi/Test.csv`, `data/raw/zindi/VariableDefinition.csv`
- This folder is NOT pushed to GitHub (see `.gitignore`): competition data may not be redistributed. Check the competition rules; if sharing is allowed, remove the line from `.gitignore`.

## 2. Global Findex 2025 (country level) – Doriane
- Page: https://www.worldbank.org/en/publication/globalfindex/download-data
- Click "Country-level data: Excel (.csv)"
- Save as: `data/raw/findex_2025_country.csv`

## 3. World Bank Enterprise Surveys (country level) – Doriane
On each indicator page, click "Download" then "CSV":
- Energy management measures: https://data.worldbank.org/indicator/IC.FRM.ENGM.ZS → save as `data/raw/es_energy_management.csv`
- Firms with a bank loan/line of credit: https://data.worldbank.org/indicator/IC.FRM.BNKL.ZS → save as `data/raw/es_bank_loan.csv`

World Bank indicators are published under CC BY 4.0: they can be shared with a citation.

## Processed files expected by the app
- `data/processed/country_index.csv`: one row per country with `country`, `iso3`, `inclusion_score`, `sustainability_score` (0–100) and any other indicator used
- `models/inclusion_model.pkl`: trained model
- `models/feature_options.json`: the input fields of the model and their allowed values (used by the simulator)
