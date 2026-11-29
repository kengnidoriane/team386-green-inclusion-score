# Data sources – Team 386 (10Alytics Global Hackathon 2026, Finance track)

Every dataset used in the project, its link, its licence and where it is used.

## Datasets used

### 1. Financial Inclusion in Africa (individual level) – inclusion model
- Link: https://zindi.africa/competitions/financial-inclusion-in-africa/data (free Zindi account needed)
- Origin: FinScope surveys 2016–2018 in Kenya, Rwanda, Tanzania and Uganda (Financial Sector Deepening network)
- Size: 33,610 adults in total; `Train.csv` holds the 23,524 adults with the target `bank_account` (Yes / No), which we use. `Test.csv` has no target and is not used.
- Use: `notebooks/01_eda.ipynb`, `notebooks/02_inclusion_model.ipynb`, `models/inclusion_model.pkl`
- Licence: the data belong to Zindi and the competition host, so the raw file is **not** published here. `data/README.md` explains how to download it.

### 2. Global Findex (World Bank) – inclusion by country
- Indicator: FX.OWN.TOTL.ZS, account ownership at a financial institution or with a mobile-money-service provider (% of population ages 15+)
- Link: https://data.worldbank.org/indicator/FX.OWN.TOTL.ZS (Global Findex: https://www.worldbank.org/en/publication/globalfindex)
- Licence: CC BY 4.0
- Raw file: `data/raw/wb_FX.OWN.TOTL.ZS.csv`

### 3. World Bank Enterprise Surveys – sustainability and firm finance by country
- IC.FRM.ENGM.ZS, firms adopting energy management measures to reduce emissions (% of firms): https://data.worldbank.org/indicator/IC.FRM.ENGM.ZS
- IC.FRM.BNKL.ZS, firms with a bank loan or line of credit (% of firms): https://data.worldbank.org/indicator/IC.FRM.BNKL.ZS
- Portal: https://www.enterprisesurveys.org/en/data
- Licence: CC BY 4.0
- Raw files: `data/raw/wb_IC.FRM.ENGM.ZS.csv`, `data/raw/wb_IC.FRM.BNKL.ZS.csv`

## How the country file is built
`python src/build_country_index.py` downloads the three World Bank indicators through the World Bank API, keeps the latest available year for each country and writes `data/processed/country_index.csv` (158 countries, 136 with both scores). The year of each value is kept in the file.

## Starting points suggested by the organisers
Global Findex (https://www.worldbank.org/en/publication/globalfindex), IMF Data (https://data.imf.org/) and Kaggle finance datasets. We reviewed the IMF Financial Access Survey (https://data.imf.org/FAS) but did not use it: it describes the supply side (branches, ATMs, agents), while our question is about people and firms.
