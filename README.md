# 🌍 International Debt Analysis System

## 1. Project Overview
An end-to-end data analytics pipeline built using **Python, MySQL, Plotly, Seaborn, Matplotlib, and Streamlit** to clean, model, query, and visualize World Bank International Debt Statistics (2000–2024).

## 2. Tech Stack & Architecture
- **Data Cleaning & EDA:** Python (`pandas`, `numpy`, `matplotlib`, `seaborn`)
- **Relational Database:** MySQL (`international_debt_db` normalized to 3NF with Primary & Foreign Keys)
- **SQL Analytics:** 30 analytical queries covering Basic aggregations, Joins, CTEs, Views, `CASE` categorization, and Window Functions (`RANK`, `DENSE_RANK`, `ROW_NUMBER`, cumulative `SUM`)
- **Interactive Dashboard:** Streamlit + Plotly Express

## 3. Data Cleaning & Preprocessing Steps (`1_data_cleaning_eda.py`)
1. **Encoding & Metadata Removal:** Loaded `IDS_ALLCountries_Data.csv` using `latin1` encoding and removed database footer metadata rows.
2. **Whitespace Standardization:** Stripped trailing spaces from `Country Code` and `Series Code` to preserve relational integrity.
3. **Entity Filtering:** Separated 120 actual countries from 14 regional/income aggregate codes (such as `LMY`, `UMC`, `SSA`, `EAP`) where `Region` was null, preventing double-counting in rankings.
4. **Unit Standardization & Normalization:** Filtered to 538 monetary indicators (`current US$`) and unpivoted (`melt`) yearly columns (`2000–2024`) into **961,474 clean, deduplicated rows**.

## 4. Database Schema (`2_schema.sql`)
- **`countries`**: Dimension table storing `country_code` (PK), `country_name`, `long_name`, `region`, `income_group`, `lending_category`, and `currency_unit`.
- **`indicators`**: Dimension table storing `indicator_code` (PK), `indicator_name`, `topic`, `periodicity`, and `aggregation_method`.
- **`debt_data`**: Fact table storing `debt_id` (PK), `country_code` (FK), `indicator_code` (FK), `year`, and `debt_value` (`DECIMAL(24, 4)`), indexed on `country_code`, `indicator_code`, and `year`.

## 5. Key Exploratory Data Analysis (EDA) Insights
- **Top Debtor Nations:** **China**, **India**, **Brazil**, **Mexico**, and **Indonesia** hold the highest cumulative debt volumes across the 120 analyzed nations.
- **Regional Concentration:** **East Asia & Pacific (~39.7%)** and **Latin America & Caribbean (~23.0%)** represent over 62% of total cumulative debt volume between 2010 and 2024.
- **Historical Trajectory:** Global debt volumes rose steadily from 2010, peaked around **2021** during global pandemic borrowing, and stabilized between 2022 and 2024.

## 6. How to Run This Project
1. Install dependencies: `python -m pip install pandas numpy matplotlib seaborn plotly streamlit mysql-connector-python`
2. Run cleaning & EDA: `python 1_data_cleaning_eda.py`
3. Execute `2_schema.sql` in MySQL Workbench to create `international_debt_db`.
4. Load cleaned data into MySQL: `python 3_load_to_mysql.py`
5. Run the 30 analytical queries from `4_30_analytical_queries.sql` in MySQL Workbench.
6. Launch the dashboard: `python -m streamlit run 5_app.py`