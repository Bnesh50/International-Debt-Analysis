USE international_debt_db;

-- ==========================================
-- BASIC QUERIES (1 - 10)
-- ==========================================

-- 1. Retrieve all distinct country names from the dataset.
SELECT DISTINCT country_name
FROM countries
ORDER BY country_name;

-- 2. Count the total number of countries available.
SELECT COUNT(DISTINCT country_code) AS total_countries
FROM countries;

-- 3. Find the total number of indicators present.
SELECT COUNT(DISTINCT indicator_code) AS total_indicators
FROM indicators;

-- 4. Display the first 10 records of the dataset.
SELECT d.debt_id, c.country_name, i.indicator_name, d.year, d.debt_value
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
JOIN indicators i ON d.indicator_code = i.indicator_code
LIMIT 10;

-- 5. Calculate the total global debt.
SELECT SUM(debt_value) AS total_global_debt_usd
FROM debt_data;

-- 6. List all unique indicator names.
SELECT DISTINCT indicator_name
FROM indicators
ORDER BY indicator_name;

-- 7. Find the number of records for each country.
SELECT c.country_name, COUNT(d.debt_id) AS record_count
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY record_count DESC;

-- 8. Display all records where debt is greater than 1 billion USD.
SELECT c.country_name, i.indicator_name, d.year, d.debt_value
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
JOIN indicators i ON d.indicator_code = i.indicator_code
WHERE d.debt_value > 1000000000
ORDER BY d.debt_value DESC
LIMIT 100;

-- 9. Find the minimum, maximum, and average debt values.
SELECT 
    MIN(debt_value) AS min_debt_usd,
    MAX(debt_value) AS max_debt_usd,
    AVG(debt_value) AS avg_debt_usd
FROM debt_data;

-- 10. Count total number of records in the dataset.
SELECT COUNT(*) AS total_records
FROM debt_data;


-- ==========================================
-- INTERMEDIATE LEVEL QUERIES (11 - 20)
-- ==========================================

-- 11. Find the total debt for each country.
SELECT c.country_name, SUM(d.debt_value) AS total_debt
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY total_debt DESC;

-- 12. Display the top 10 countries with the highest total debt.
SELECT c.country_name, SUM(d.debt_value) AS total_debt
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY total_debt DESC
LIMIT 10;

-- 13. Find the average debt per country.
SELECT c.country_name, AVG(d.debt_value) AS average_debt
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY average_debt DESC;

-- 14. Calculate total debt for each indicator.
SELECT i.indicator_code, i.indicator_name, SUM(d.debt_value) AS total_debt
FROM indicators i
JOIN debt_data d ON i.indicator_code = d.indicator_code
GROUP BY i.indicator_code, i.indicator_name
ORDER BY total_debt DESC;

-- 15. Identify the indicator contributing the highest total debt.
SELECT i.indicator_code, i.indicator_name, SUM(d.debt_value) AS total_debt
FROM indicators i
JOIN debt_data d ON i.indicator_code = d.indicator_code
GROUP BY i.indicator_code, i.indicator_name
ORDER BY total_debt DESC
LIMIT 1;

-- 16. Find the country with the lowest total debt.
SELECT c.country_name, SUM(d.debt_value) AS total_debt
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY total_debt ASC
LIMIT 1;

-- 17. Calculate total debt for each country and indicator combination.
SELECT c.country_name, i.indicator_name, SUM(d.debt_value) AS total_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
JOIN indicators i ON d.indicator_code = i.indicator_code
GROUP BY c.country_name, i.indicator_name
ORDER BY c.country_name, total_debt DESC;

-- 18. Count how many indicators each country has.
SELECT c.country_name, COUNT(DISTINCT d.indicator_code) AS indicator_count
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY indicator_count DESC;

-- 19. Display countries whose total debt is above the global average.
WITH country_totals AS (
    SELECT c.country_name, SUM(d.debt_value) AS total_debt
    FROM countries c
    JOIN debt_data d ON c.country_code = d.country_code
    GROUP BY c.country_name
)
SELECT country_name, total_debt
FROM country_totals
WHERE total_debt > (SELECT AVG(total_debt) FROM country_totals)
ORDER BY total_debt DESC;

-- 20. Rank countries based on total debt (highest to lowest).
SELECT 
    c.country_name,
    SUM(d.debt_value) AS total_debt,
    RANK() OVER (ORDER BY SUM(d.debt_value) DESC) AS debt_rank
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name;


-- ==========================================
-- ADVANCED LEVEL QUERIES (21 - 30)
-- ==========================================

-- 21. Find the top 5 indicators contributing most to global debt.
SELECT i.indicator_code, i.indicator_name, SUM(d.debt_value) AS total_debt
FROM indicators i
JOIN debt_data d ON i.indicator_code = d.indicator_code
GROUP BY i.indicator_code, i.indicator_name
ORDER BY total_debt DESC
LIMIT 5;

-- 22. Calculate percentage contribution of each country to total global debt.
SELECT 
    c.country_name,
    SUM(d.debt_value) AS total_debt,
    ROUND((SUM(d.debt_value) / (SELECT SUM(debt_value) FROM debt_data)) * 100, 2) AS pct_contribution
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY pct_contribution DESC;

-- 23. Identify the top 3 countries for each indicator based on debt.
WITH ranked_indicator_countries AS (
    SELECT 
        i.indicator_name,
        c.country_name,
        SUM(d.debt_value) AS total_debt,
        DENSE_RANK() OVER (PARTITION BY i.indicator_code ORDER BY SUM(d.debt_value) DESC) AS rnk
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    JOIN indicators i ON d.indicator_code = i.indicator_code
    GROUP BY i.indicator_code, i.indicator_name, c.country_name
)
SELECT indicator_name, country_name, total_debt, rnk
FROM ranked_indicator_countries
WHERE rnk <= 3
ORDER BY indicator_name, rnk;

-- 24. Find the difference between maximum and minimum debt for each country.
SELECT 
    c.country_name,
    MAX(d.debt_value) AS max_debt,
    MIN(d.debt_value) AS min_debt,
    (MAX(d.debt_value) - MIN(d.debt_value)) AS debt_range
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY debt_range DESC;

-- 25. Create a view for the top 10 countries with highest debt.
CREATE OR REPLACE VIEW top_10_debt_countries AS
SELECT c.country_code, c.country_name, c.region, SUM(d.debt_value) AS total_debt
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_code, c.country_name, c.region
ORDER BY total_debt DESC
LIMIT 10;

SELECT * FROM top_10_debt_countries;

-- 26. Categorize countries into High Debt, Medium Debt, Low Debt (based on thresholds).
SELECT 
    c.country_name,
    SUM(d.debt_value) AS total_debt,
    CASE 
        WHEN SUM(d.debt_value) >= 10000000000000 THEN 'High Debt (>= $10T)'
        WHEN SUM(d.debt_value) >= 1000000000000 THEN 'Medium Debt ($1T - $10T)'
        ELSE 'Low Debt (< $1T)'
    END AS debt_category
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
ORDER BY total_debt DESC;

-- 27. Use window functions to calculate cumulative debt per country.
SELECT 
    c.country_name,
    d.year,
    SUM(d.debt_value) AS yearly_debt,
    SUM(SUM(d.debt_value)) OVER (PARTITION BY c.country_name ORDER BY d.year) AS cumulative_debt
FROM debt_data d
JOIN countries c ON d.country_code = c.country_code
GROUP BY c.country_name, d.year
ORDER BY c.country_name, d.year;

-- 28. Find indicators where average debt is higher than overall average debt.
SELECT i.indicator_code, i.indicator_name, AVG(d.debt_value) AS indicator_avg_debt
FROM indicators i
JOIN debt_data d ON i.indicator_code = d.indicator_code
GROUP BY i.indicator_code, i.indicator_name
HAVING AVG(d.debt_value) > (SELECT AVG(debt_value) FROM debt_data)
ORDER BY indicator_avg_debt DESC;

-- 29. Identify countries contributing more than 5% of global debt.
SELECT 
    c.country_name,
    SUM(d.debt_value) AS total_debt,
    ROUND((SUM(d.debt_value) / (SELECT SUM(debt_value) FROM debt_data)) * 100, 2) AS pct_contribution
FROM countries c
JOIN debt_data d ON c.country_code = d.country_code
GROUP BY c.country_name
HAVING (SUM(d.debt_value) / (SELECT SUM(debt_value) FROM debt_data)) * 100 > 5
ORDER BY pct_contribution DESC;

-- 30. Find the most dominant indicator (highest contribution) for each country.
WITH country_indicator_totals AS (
    SELECT 
        c.country_name,
        i.indicator_name,
        SUM(d.debt_value) AS total_debt,
        ROW_NUMBER() OVER (PARTITION BY c.country_code ORDER BY SUM(d.debt_value) DESC) AS rn
    FROM debt_data d
    JOIN countries c ON d.country_code = c.country_code
    JOIN indicators i ON d.indicator_code = i.indicator_code
    GROUP BY c.country_code, c.country_name, i.indicator_code, i.indicator_name
)
SELECT country_name, indicator_name AS dominant_indicator, total_debt
FROM country_indicator_totals
WHERE rn = 1
ORDER BY total_debt DESC;