import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Create output folders automatically
os.makedirs("cleaned_data", exist_ok=True)
os.makedirs("eda_charts", exist_ok=True)

print("1. Loading raw datasets...")
df_data = pd.read_csv("raw_data/IDS_ALLCountries_Data.csv", encoding="latin1", low_memory=False)
df_country = pd.read_csv("raw_data/IDS_CountryMetaData.csv", encoding="latin1", low_memory=False)
df_series = pd.read_csv("raw_data/IDS_SeriesMetaData.csv", encoding="latin1", low_memory=False)

# 2. Clean Countries Table (Keep only 120 actual countries, remove regional aggregates)
countries_clean = df_country[df_country["Region"].notna()][[
    "Code", "Short Name", "Long Name", "Region", "Income Group", "Lending category", "Currency Unit"
]].copy()

countries_clean.columns = [
    "country_code", "country_name", "long_name", "region",
    "income_group", "lending_category", "currency_unit"
]
countries_clean["country_code"] = countries_clean["country_code"].str.strip()
countries_clean["lending_category"] = countries_clean["lending_category"].fillna("Not Classified")
countries_clean["currency_unit"] = countries_clean["currency_unit"].fillna("Unknown")
countries_clean = countries_clean.drop_duplicates(subset=["country_code"])

# 3. Clean Indicators Table (Keep monetary indicators in US$)
indicators_clean = df_series[[
    "Code", "Indicator Name", "Topic", "Periodicity", "Aggregation method"
]].copy()

indicators_clean.columns = [
    "indicator_code", "indicator_name", "topic", "periodicity", "aggregation_method"
]
indicators_clean["indicator_code"] = indicators_clean["indicator_code"].str.strip()
indicators_clean = indicators_clean[
    indicators_clean["indicator_name"].str.contains("current US\\$", na=False)
].drop_duplicates(subset=["indicator_code"])

# 4. Clean & Unpivot Debt Data (Years 2000 to 2024)
df_data = df_data.dropna(subset=["Country Code", "Series Code"]).copy()
df_data["Country Code"] = df_data["Country Code"].astype(str).str.strip()
df_data["Series Code"] = df_data["Series Code"].astype(str).str.strip()

valid_countries = set(countries_clean["country_code"])
valid_indicators = set(indicators_clean["indicator_code"])

df_filtered = df_data[
    df_data["Country Code"].isin(valid_countries) &
    df_data["Series Code"].isin(valid_indicators)
].copy()

indicators_clean = indicators_clean[
    indicators_clean["indicator_code"].isin(df_filtered["Series Code"].unique())
].copy()

year_cols = [str(year) for year in range(2000, 2033)]
debt_clean = df_filtered.melt(
    id_vars=["Country Code", "Series Code"],
    value_vars=year_cols,
    var_name="year",
    value_name="debt_value"
)

debt_clean.columns = ["country_code", "indicator_code", "year", "debt_value"]
debt_clean["year"] = debt_clean["year"].astype(int)
debt_clean["debt_value"] = pd.to_numeric(debt_clean["debt_value"], errors="coerce")
debt_clean = debt_clean.dropna(subset=["debt_value"]).drop_duplicates()

print(f"Countries cleaned: {len(countries_clean)} rows")
print(f"Indicators cleaned: {len(indicators_clean)} rows")
print(f"Debt records cleaned: {len(debt_clean)} rows")

# Save cleaned CSV files
countries_clean.to_csv("cleaned_data/cleaned_countries.csv", index=False)
indicators_clean.to_csv("cleaned_data/cleaned_indicators.csv", index=False)
debt_clean.to_csv("cleaned_data/cleaned_debt_data.csv", index=False)
print("Saved cleaned CSVs to 'cleaned_data/' folder.")

# 5. Generate EDA Charts
merged = debt_clean.merge(countries_clean, on="country_code").merge(indicators_clean, on="indicator_code")

# Chart 1: Top 10 Countries
top_10 = merged.groupby("country_name")["debt_value"].sum().sort_values(ascending=False).head(10) / 1e12
plt.figure(figsize=(10, 6))
sns.barplot(x=top_10.values, y=top_10.index, hue=top_10.index, palette="Blues_r", legend=False)
plt.title("Top 10 Countries by Cumulative Debt Volume (2000–2024)")
plt.xlabel("Total Debt (Trillion US$)")
plt.ylabel("Country")
plt.tight_layout()
plt.savefig("eda_charts/1_top_10_countries.png")
plt.close()

# Chart 2: Debt by Region
region_debt = merged.groupby("region")["debt_value"].sum().sort_values(ascending=False) / 1e12
plt.figure(figsize=(10, 5))
sns.barplot(x=region_debt.values, y=region_debt.index, hue=region_debt.index, palette="viridis", legend=False)
plt.title("Total Debt Volume by Geographic Region (Trillion US$)")
plt.xlabel("Total Debt (Trillion US$)")
plt.ylabel("Region")
plt.tight_layout()
plt.savefig("eda_charts/2_debt_by_region.png")
plt.close()

# Chart 3: Yearly Global Trend
yearly_trend = merged.groupby("year")["debt_value"].sum() / 1e12
plt.figure(figsize=(10, 5))
plt.plot(yearly_trend.index, yearly_trend.values, marker="o", color="#1f77b4", linewidth=2)
plt.title("Global Debt Trend Over Time (2000–2024)")
plt.xlabel("Year")
plt.ylabel("Total Debt (Trillion US$)")
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("eda_charts/3_yearly_trend.png")
plt.close()

print("Saved EDA charts to 'eda_charts/' folder. Step 1 complete!")