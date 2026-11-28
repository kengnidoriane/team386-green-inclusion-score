# Data sources – Team 386 (10Alytics Global Hackathon 2026, Finance track)

## Starting points suggested by the organisers (case study page)
- Global Findex: https://www.worldbank.org/en/publication/globalfindex
- IMF Data: https://data.imf.org/
- Kaggle finance datasets: https://www.kaggle.com/datasets?tags=11108-Finance

Sources 1, 2 and 4 below come from these starting points. Source 3 (Enterprise Surveys) is an additional open dataset (CC BY 4.0) used for the sustainability dimension.

## 1. Financial Inclusion in Africa (individual level) – main modelling dataset
- Link: https://zindi.africa/competitions/financial-inclusion-in-africa/data (free Zindi account needed to download)
- Content: about 33,600 individuals in Kenya, Rwanda, Tanzania and Uganda (FinScope surveys, 2016–2018)
- Files: Train.csv (with target), Test.csv, VariableDefinition.csv
- Target: `bank_account` (Yes / No)
- Use: inclusion model (who is most likely to have or use a bank account)

## 2. Global Findex 2025 (World Bank) – cross-country inclusion, including Liberia
- Country-level data (Excel / CSV): https://www.worldbank.org/en/publication/globalfindex/download-data
- Individual-level data (Microdata Library): https://microdata.worldbank.org/catalog/7860
- Use: compare countries (accounts, mobile money, saving, borrowing), Liberia focus

## 3. World Bank Enterprise Surveys – sustainability and firm finance (country level)
- Firms adopting energy management measures to reduce emissions (% of firms): https://data.worldbank.org/indicator/IC.FRM.ENGM.ZS
- Firms with a bank loan/line of credit (% of firms): https://data.worldbank.org/indicator/IC.FRM.BNKL.ZS
- Firms using banks to finance investment (% of firms): https://data.worldbank.org/indicator/IC.FRM.BNKS.ZS
- Full data portal (more indicators, firm-level microdata on request): https://www.enterprisesurveys.org/en/data
- Use: sustainability potential and access to finance for firms, by country

## 4. IMF Financial Access Survey (FAS) – supply side, country level
- Link: https://data.imf.org/FAS
- Content: bank branches, ATMs, deposit and loan accounts, mobile money accounts and agents, per 1,000 adults
- Use: access to financial services by country (suggested by the organisers: "IMF Data")

## Notes
- Check each dataset's terms of use before publishing raw files in the public repo. If redistribution is not allowed (e.g. competition or microdata files), publish the download link and the cleaning script instead of the raw file.
- Record here every file downloaded, its date and any cleaning step.
- Processed files go in `data/processed/`, raw files in `data/raw/`.
