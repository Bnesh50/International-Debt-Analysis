CREATE DATABASE IF NOT EXISTS international_debt_db;
USE international_debt_db;

DROP TABLE IF EXISTS debt_data;
DROP TABLE IF EXISTS indicators;
DROP TABLE IF EXISTS countries;

CREATE TABLE countries (
    country_code VARCHAR(10) PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL,
    long_name VARCHAR(200),
    region VARCHAR(100),
    income_group VARCHAR(100),
    lending_category VARCHAR(50),
    currency_unit VARCHAR(100)
);

CREATE TABLE indicators (
    indicator_code VARCHAR(50) PRIMARY KEY,
    indicator_name VARCHAR(255) NOT NULL,
    topic VARCHAR(150),
    periodicity VARCHAR(50),
    aggregation_method VARCHAR(50)
);

CREATE TABLE debt_data (
    debt_id INT AUTO_INCREMENT PRIMARY KEY,
    country_code VARCHAR(10) NOT NULL,
    indicator_code VARCHAR(50) NOT NULL,
    year INT NOT NULL,
    debt_value DECIMAL(24, 4) NOT NULL,
    CONSTRAINT fk_country FOREIGN KEY (country_code) REFERENCES countries(country_code),
    CONSTRAINT fk_indicator FOREIGN KEY (indicator_code) REFERENCES indicators(indicator_code),
    INDEX idx_country (country_code),
    INDEX idx_indicator (indicator_code),
    INDEX idx_year (year)
);