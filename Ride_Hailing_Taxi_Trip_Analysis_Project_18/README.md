# Project 18: Ride-Hailing or Taxi Trip Analysis
## Enterprise Analytics with Python Datetime Engineering, Oracle SQL Star Schema, and Power BI

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Database-Oracle SQL](https://img.shields.io/badge/Database-Oracle%20SQL-red.svg)](https://www.oracle.com/database/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow.svg)](https://powerbi.microsoft.com/)
[![Tests-Pytest Passed](https://img.shields.io/badge/Tests-9%20Passed-brightgreen.svg)](https://docs.pytest.org/)
[![Data Quality-Reconciled](https://img.shields.io/badge/Reconciliation-0.000%25%20Variance-success.svg)](docs/data_quality_report.md)

---

## 1. Project Overview & Business Problem

Urban ride-hailing and taxi networks experience intense volatility in passenger demand across time and geography. Operating effectively requires answering four core questions:
1. **Peak Demand Windows:** When do morning and evening rush hours occur, and what is the exact velocity penalty caused by traffic congestion?
2. **Spatial Route Density:** Which origin-destination pairs exhibit the highest passenger volume and revenue yield?
3. **Data Integrity & Edge Cases:** How do we filter telematics errors (zero-distance trips, negative fares, impossible speeds) while preserving valid midnight trips?
4. **Enterprise Metric Parity:** How do we guarantee that Python data pipelines, Oracle SQL warehouses, and Power BI dashboards report identical KPIs within a 0.1% tolerance?

This project delivers an end-to-end analytics platform addressing these requirements.

---

## 2. Measurable Acceptance Criteria & Verification

| Requirement / Acceptance Criteria | Status | Implementation Details |
| :--- | :---: | :--- |
| **Peak Hours Correctness** | **PASSED** | Morning Peak (07:00–09:59) and Evening Peak (16:00–19:59) verified with dual-axis chart showing 53.3% speed reduction during rush hour. |
| **Popular Routes Identification** | **PASSED** | Top 10 origin-destination pairs ranked with passenger volumes, total revenues, and average fares. |
| **Documented Fare Outliers & Anomaly Purge**| **PASSED** | 100 zero-distance trips, 50 negative/zero fares, 27 extreme fare outliers, and 12 speed anomalies filtered and documented in `reports/data_cleaning_audit.csv`. |
| **Hour-of-Day x Day-of-Week Heatmap** | **PASSED** | 24x7 demand matrix generated as PNG visual and Power BI matrix specification. |
| **Reconcile Counts & Totals (< 0.1% diff)** | **PASSED** | **0.000% variance** achieved across Python, Oracle SQL, and Power BI (24,792 rows, $605,984.70 revenue). |

---

## 3. Repository Architecture & Directory Structure

```
HCLTech Project/
├── README.md                           # Master project documentation & guide
├── requirements.txt                     # Python library dependencies
├── .gitignore                          # Ignored caches and virtual environment
├── data/
│   ├── raw/
│   │   ├── taxi_trips_raw.csv          # Ingested raw telemetry (25,000 records)
│   │   └── taxi_zone_lookup.csv        # NYC TLC Zone metadata lookup (23 zones)
│   └── processed/
│       ├── taxi_trips_cleaned.csv      # Cleaned flat analytical dataset (24,792 records)
│       ├── dim_date.csv                # Date dimension (Surrogate keys, day types)
│       ├── dim_time.csv                # Time dimension (Hourly slots, rush flags)
│       ├── dim_location.csv            # Location dimension (Borough, zone)
│       ├── dim_payment_type.csv        # Payment method dimension
│       ├── dim_rate_code.csv           # Rate code dimension
│       ├── fact_taxi_trips.csv         # Central Star Schema Fact table
│       └── oracle_fact_sample_1000.csv # 1,000 sample fact rows for fast loading
├── docs/
│   ├── problem_statement_and_kpis.md   # Business problem statement & 10 KPI definitions
│   ├── data_model_and_er_diagram.md    # Star Schema ER diagram & data dictionary
│   ├── data_quality_report.md          # Ingestion audit log & cross-platform reconciliation
│   ├── business_insights_summary.md    # Fleet optimization & surge pricing recommendations
│   └── demo_video_script.md            # 5-minute presentation & walkthrough script
├── src/
│   ├── __init__.py                     # Package initialization
│   ├── utils.py                        # Datetime bucket & rush hour helper functions
│   ├── data_generator.py               # TLC-compliant raw data generator with edge cases
│   ├── etl_clean.py                    # Production ETL pipeline & feature engineering
│   ├── eda_and_analysis.py             # Visualization generator & reconciliation table
│   └── generate_oracle_load_sql.py     # Oracle SQL data loader script generator
├── notebooks/
│   └── taxi_trip_analysis.ipynb        # Interactive Jupyter Notebook pipeline
├── sql/
│   ├── 01_ddl_tables_star_schema.sql   # Oracle SQL DDL (Tables, PK/FKs, Indexes)
│   ├── 02_load_data.sql                # Seed data & INSERT statements for dimensions/facts
│   ├── 03_analytical_queries.sql       # 10 Advanced analytical & peak-hour SQL queries
│   ├── 04_views_and_procedures.sql     # Reporting views & PL/SQL quality audit procedure
│   └── fact_taxi_trips.ctl             # SQL*Loader bulk load control file
├── powerbi/
│   ├── dax_measures_and_guide.md       # 18 Production DAX measures & relationship model
│   ├── powerbi_dashboard_spec.md       # Multi-page visual layout, M-query, and design
│   └── exports/
│       └── pbi_taxi_trips_enriched.csv # Pre-flattened 1-click Power BI dataset
├── reports/
│   ├── data_cleaning_audit.csv         # Exact counts of removed anomalies by rule
│   ├── reconciliation_summary.csv      # Hourly summary table matching Oracle SQL Query 1
│   └── figures/
│       ├── hourly_trip_heatmap.png     # 24x7 Hour x Day-of-Week demand heatmap
│       ├── peak_hour_distribution.png  # Hourly demand vs vehicular velocity chart
│       ├── top_10_popular_routes.png   # Top 10 high-density transit corridors
│       ├── fare_vs_distance_scatter.png# Base fare vs trip distance scatter plot
│       └── trips_by_day_of_week.png    # Day-of-week volume & revenue breakdown
└── tests/
    ├── __init__.py
    └── test_cleaning_and_features.py   # Automated pytest suite (9 tests)
```

---

## 4. Star-Schema Data Model

The enterprise data warehouse utilizes an **Enterprise Star Schema** centered around `FACT_TAXI_TRIPS`:
- **`DIM_DATE`:** `DateKey` (PK), `FullDate`, `DayOfWeek`, `DayName`, `MonthName`, `IsWeekend`.
- **`DIM_TIME`:** `TimeKey` (PK), `Hour`, `Minute`, `TimeString`, `TimeOfDayBucket`, `IsRushHour`.
- **`DIM_LOCATION`:** `LocationKey` (PK), `Borough`, `Zone`, `ServiceZone`.
- **`DIM_PAYMENT_TYPE`:** `PaymentTypeKey` (PK), `PaymentTypeName`.
- **`DIM_RATE_CODE`:** `RateCodeKey` (PK), `RateCodeName`.
- **`FACT_TAXI_TRIPS`:** `TripKey` (PK), Foreign Keys to all 5 dimensions, additive metrics (`TripDistance`, `TripDurationMinutes`, `TripSpeedMph`, `FareAmount`, `TipAmount`, `TotalAmount`), and derived rates (`FarePerMile`, `FarePerMinute`).

---

## 5. Key Test Cases & Cleaning Methodology

The automated cleaning pipeline (`src/etl_clean.py`) enforces strict validation rules:
1. **Zero-Distance Trips:** Purges 100 trips where `trip_distance <= 0.0`.
2. **Impossible / Negative Fares:** Purges 50 trips with negative fares or zero totals.
3. **Extreme Fare Outliers:** Purges 27 trips with fares < \$2.50 or > \$350.00.
4. **Midnight Trips:** Successfully preserves 569 midnight boundary trips crossing from 23:50 into 00:20 the following morning.
5. **Speed Outliers:** Purges 12 telematics records exceeding 100 mph.
6. **Inverted Timestamps:** Purges 19 records where dropoff preceded pickup.
7. **Missing Values:** Imputes 16 missing passenger counts with default 1.

---

## 6. Step-by-Step Execution Guide

### Step 1: Clone Repository & Set Up Environment
```bash
# Clone the repository
git clone https://github.com/your-username/ride-hailing-taxi-trip-analysis.git
cd ride-hailing-taxi-trip-analysis

# Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Run End-to-End ETL Pipeline
```bash
# Generate raw data with edge cases
python src/data_generator.py

# Execute cleaning, feature engineering, and star schema creation
python src/etl_clean.py

# Generate visualizations, reports, and Power BI export
python src/eda_and_analysis.py
```

### Step 3: Run Automated Unit Tests
```bash
pytest -v tests/test_cleaning_and_features.py
```
*Expected Output: `9 passed in ~2.5s`.*

### Step 4: Execute Oracle SQL Scripts
1. Open Oracle SQL Developer or SQL*Plus.
2. Execute `sql/01_ddl_tables_star_schema.sql` to build tables and constraints.
3. Execute `sql/02_load_data.sql` to load dimensions and seed fact data.
4. Run analytical queries in `sql/03_analytical_queries.sql`.
5. Create reporting views and procedures in `sql/04_views_and_procedures.sql`.

### Step 5: Power BI Dashboard
1. Open Power BI Desktop.
2. Import `powerbi/exports/pbi_taxi_trips_enriched.csv` or load the star schema files from `data/processed/`.
3. Add the DAX measures from `powerbi/dax_measures_and_guide.md`.
4. Build the visuals as defined in `powerbi/powerbi_dashboard_spec.md`.

---

## 7. Deliverables Checklist

- [x] **Problem Statement and KPI Definitions:** [docs/problem_statement_and_kpis.md](docs/problem_statement_and_kpis.md)
- [x] **ER / Star-Schema Diagram & Data Model:** [docs/data_model_and_er_diagram.md](docs/data_model_and_er_diagram.md)
- [x] **Python Cleaning Script & Pipeline:** [src/etl_clean.py](src/etl_clean.py)
- [x] **Interactive Jupyter Notebook:** [notebooks/taxi_trip_analysis.ipynb](notebooks/taxi_trip_analysis.ipynb)
- [x] **Oracle SQL DDL Scripts:** [sql/01_ddl_tables_star_schema.sql](sql/01_ddl_tables_star_schema.sql)
- [x] **Oracle SQL Seed & Data Loader:** [sql/02_load_data.sql](sql/02_load_data.sql)
- [x] **Oracle SQL Advanced Analytical Queries:** [sql/03_analytical_queries.sql](sql/03_analytical_queries.sql)
- [x] **Oracle SQL Views & PL/SQL Stored Procedure:** [sql/04_views_and_procedures.sql](sql/04_views_and_procedures.sql)
- [x] **Power BI Dashboard Blueprint & DAX Measures:** [powerbi/dax_measures_and_guide.md](powerbi/dax_measures_and_guide.md)
- [x] **Data Quality & Reconciliation Report:** [docs/data_quality_report.md](docs/data_quality_report.md)
- [x] **Business Insights Summary:** [docs/business_insights_summary.md](docs/business_insights_summary.md)
- [x] **Demo Video Script:** [docs/demo_video_script.md](docs/demo_video_script.md)
- [x] **Unit Test Suite:** [tests/test_cleaning_and_features.py](tests/test_cleaning_and_features.py)
- [x] **Complete Project ZIP File:** `Ride_Hailing_Taxi_Trip_Analysis_Project_18.zip`
