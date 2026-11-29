"""Build data/processed/country_index.csv from World Bank open data (CC BY 4.0).

Run from the repository root:
    python src/build_country_index.py

1. It first tries the World Bank API (needs internet).
2. If the API cannot be reached, it uses the CSV files downloaded by hand from
   the indicator pages and unzipped into data/raw/manual/ (see data/README.md).

It keeps the latest available year for each country, saves the raw data in
data/raw/ and the merged table in data/processed/country_index.csv.
"""
import json
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANUAL = RAW / "manual"
OUT = ROOT / "data" / "processed" / "country_index.csv"
API = "https://api.worldbank.org/v2"
FIRST_YEAR, LAST_YEAR = 2014, 2025

INDICATORS = {
    # Global Findex: account at a financial institution or mobile money provider (% of people aged 15+)
    "FX.OWN.TOTL.ZS": "account_ownership",
    # Enterprise Surveys: firms adopting energy management measures to reduce emissions (% of firms)
    "IC.FRM.ENGM.ZS": "firms_energy_management",
    # Enterprise Surveys: firms with a bank loan or line of credit (% of firms)
    "IC.FRM.BNKL.ZS": "firms_bank_loan",
}


# ---------- source 1: World Bank API ----------
def get(url: str, tries: int = 3, timeout: int = 120):
    """Download JSON, retrying when the connection is slow or drops."""
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                return json.load(response)
        except (urllib.error.URLError, OSError) as err:
            if attempt == tries:
                raise
            print(f"    slow or interrupted connection ({err}), retrying ({attempt + 1}/{tries})...")


def countries_api() -> pd.DataFrame:
    meta = get(f"{API}/country?format=json&per_page=400")[1]
    return pd.DataFrame([
        {"iso3": c["id"], "country": c["name"], "region": c["region"]["value"].strip(),
         "income_group": c["incomeLevel"]["value"].strip()}
        for c in meta if c["region"]["value"].strip() != "Aggregates"
    ])


def indicator_api(code: str) -> pd.DataFrame:
    data = get(f"{API}/country/all/indicator/{code}?format=json&per_page=20000"
               f"&date={FIRST_YEAR}:{LAST_YEAR}")
    return pd.DataFrame([
        {"iso3": d["countryiso3code"], "year": int(d["date"]), "value": d["value"]}
        for d in (data[1] or [])
        if d["value"] is not None and d["countryiso3code"]
    ])


# ---------- source 2: CSV files downloaded by hand ----------
def countries_csv() -> pd.DataFrame:
    files = sorted(MANUAL.glob("Metadata_Country_*.csv"))
    if not files:
        raise FileNotFoundError("No Metadata_Country_*.csv file in data/raw/manual/")
    meta = pd.read_csv(files[0])
    meta = meta[meta["Region"].notna()]  # aggregates have no region
    return pd.DataFrame({
        "iso3": meta["Country Code"], "country": meta["TableName"],
        "region": meta["Region"].str.strip(), "income_group": meta["IncomeGroup"].str.strip(),
    })


def indicator_csv(code: str) -> pd.DataFrame:
    files = sorted(MANUAL.glob(f"API_{code}_*.csv"))
    if not files:
        raise FileNotFoundError(f"No API_{code}_*.csv file in data/raw/manual/")
    wide = pd.read_csv(files[0], skiprows=4)
    years = [c for c in wide.columns if str(c).isdigit() and FIRST_YEAR <= int(c) <= LAST_YEAR]
    long = wide.melt(id_vars=["Country Code"], value_vars=years, var_name="year", value_name="value")
    long = long.dropna(subset=["value"]).rename(columns={"Country Code": "iso3"})
    long["year"] = long["year"].astype(int)
    return long[["iso3", "year", "value"]]


# ---------- build ----------
def latest(df: pd.DataFrame, name: str) -> pd.DataFrame:
    last = df.sort_values("year").groupby("iso3").tail(1)
    return last.rename(columns={"value": name, "year": f"{name}_year"})


def fetch(label: str, cache: Path, from_api, from_csv) -> pd.DataFrame:
    """API first (saved to cache), then the cached copy, then the manual CSV files."""
    print(f"{label}:")
    try:
        df = from_api()
        df.to_csv(cache, index=False)
        print("  downloaded from the World Bank API")
        return df
    except (urllib.error.URLError, OSError) as err:
        print(f"  API not reachable ({err})")
    if cache.exists():
        print(f"  using the copy already downloaded: {cache.relative_to(ROOT)}")
        return pd.read_csv(cache)
    df = from_csv()
    print("  read from the manual CSV files in data/raw/manual/")
    return df


def load_all():
    table = fetch("Country list", RAW / "wb_countries.csv", countries_api, countries_csv)
    series = {
        code: fetch(f"{code} ({name})", RAW / f"wb_{code}.csv",
                    lambda c=code: indicator_api(c), lambda c=code: indicator_csv(c))
        for code, name in INDICATORS.items()
    }
    return table, series


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    try:
        table, series = load_all()
    except FileNotFoundError as err:
        print(f"\n{err}")
        print("Download the 3 indicators by hand (see data/README.md, section 'Plan B') and run again.")
        return

    for code, name in INDICATORS.items():
        series[code].to_csv(RAW / f"wb_{code}.csv", index=False)  # raw data, for the Dataset deliverable
        table = table.merge(latest(series[code], name), on="iso3", how="left")

    table = table[table["account_ownership"].notna()].copy()
    table["inclusion_score"] = table["account_ownership"].round(1)
    table["sustainability_score"] = table["firms_energy_management"].round(1)
    table = table.sort_values("country")
    table.to_csv(OUT, index=False)

    both = table["sustainability_score"].notna().sum()
    print(f"\nSaved {OUT.relative_to(ROOT)}: {len(table)} countries, {both} with both scores.")
    focus = table[table["iso3"].isin(["LBR", "NGA"])]
    if not focus.empty:
        print("\nLiberia and Nigeria:")
        print(focus[["country", "account_ownership", "account_ownership_year",
                     "firms_energy_management", "firms_bank_loan"]].to_string(index=False))


if __name__ == "__main__":
    main()
