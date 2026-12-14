import pandas as pd
import mysql.connector

# 1. Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="international_debt_db"
)
cursor = conn.cursor()

# Clear tables instantaneously using TRUNCATE
cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
cursor.execute("TRUNCATE TABLE debt_data;")
cursor.execute("TRUNCATE TABLE indicators;")
cursor.execute("TRUNCATE TABLE countries;")
cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
conn.commit()

# 2. Insert Countries (120 rows)
print("Inserting countries...")
countries_df = pd.read_csv("cleaned_data/cleaned_countries.csv")
countries_df = countries_df.astype(object).where(pd.notnull(countries_df), None)

country_sql = """
    INSERT INTO countries (country_code, country_name, long_name, region, income_group, lending_category, currency_unit)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
"""
cursor.executemany(country_sql, countries_df.values.tolist())
conn.commit()
print(f"Inserted {cursor.rowcount} countries.")

# 3. Insert Indicators (538 rows)
print("Inserting indicators...")
indicators_df = pd.read_csv("cleaned_data/cleaned_indicators.csv")
indicators_df = indicators_df.astype(object).where(pd.notnull(indicators_df), None)

indicator_sql = """
    INSERT INTO indicators (indicator_code, indicator_name, topic, periodicity, aggregation_method)
    VALUES (%s, %s, %s, %s, %s)
"""
cursor.executemany(indicator_sql, indicators_df.values.tolist())
conn.commit()
print(f"Inserted {cursor.rowcount} indicators.")

# 4. Insert Debt Data in batches of 10,000 (~1,044,236 rows)
print("Inserting debt_data records in batches...")
debt_df = pd.read_csv("cleaned_data/cleaned_debt_data.csv")
debt_sql = """
    INSERT INTO debt_data (country_code, indicator_code, year, debt_value)
    VALUES (%s, %s, %s, %s)
"""

batch_size = 10000
records = list(zip(
    debt_df["country_code"].tolist(),
    debt_df["indicator_code"].tolist(),
    debt_df["year"].tolist(),
    debt_df["debt_value"].tolist()
))

for i in range(0, len(records), batch_size):
    batch = records[i:i + batch_size]
    cursor.executemany(debt_sql, batch)
    conn.commit()
    print(f"Inserted {min(i + batch_size, len(records))} / {len(records)} rows...")

cursor.close()
conn.close()
print("All data successfully loaded into MySQL! Step 3 complete!")