# How to get the data

Raw files go in `data/raw/`. Cleaned files produced by the notebooks and scripts go in `data/processed/`.

## 1. Financial Inclusion in Africa (individual level) – Faith
- Download: https://zindi.africa/competitions/financial-inclusion-in-africa/data (free Zindi account)
- Save as: `data/raw/zindi/Train.csv`, `data/raw/zindi/Test.csv`, `data/raw/zindi/VariableDefinition.csv`
- This folder is NOT pushed to GitHub (see `.gitignore`): competition data may not be redistributed.

## 2. Country data (World Bank, CC BY 4.0) – Doriane
Run from the repository root:

```bash
python src/build_country_index.py
```

It builds `data/processed/country_index.csv` from three World Bank indicators:

| Code | Indicator | Source |
| --- | --- | --- |
| FX.OWN.TOTL.ZS | Account ownership (% of people aged 15+) | Global Findex |
| IC.FRM.ENGM.ZS | Firms adopting energy management measures to reduce emissions (% of firms) | Enterprise Surveys |
| IC.FRM.BNKL.ZS | Firms with a bank loan/line of credit (% of firms) | Enterprise Surveys |

### Plan B: if the script cannot reach the World Bank API
For each of the 3 indicators:
1. Open `https://data.worldbank.org/indicator/<CODE>` (for example https://data.worldbank.org/indicator/FX.OWN.TOTL.ZS).
2. Click **Download** then **CSV**. You get a zip file.
3. Unzip it into `data/raw/manual/`.

You must end up with, in `data/raw/manual/`:
- `API_FX.OWN.TOTL.ZS_...csv`
- `API_IC.FRM.ENGM.ZS_...csv`
- `API_IC.FRM.BNKL.ZS_...csv`
- at least one `Metadata_Country_...csv` (it comes in each zip)

Then run the script again: it uses these files automatically.

## Files used by the app
- `data/processed/country_index.csv`: one row per country (inclusion and sustainability scores)
- `models/inclusion_model.pkl` and `models/feature_options.json`: the inclusion model
