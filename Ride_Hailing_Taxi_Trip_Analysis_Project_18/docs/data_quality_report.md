# Project 18: Data Quality, Audit & Reconciliation Report
## Verification of Key Test Cases and End-to-End Metric Reconciliation

---

### 1. Data Quality Audit Overview

The data ingestion pipeline processed **25,000 raw taxi trip records** spanning October 1, 2024 through October 31, 2024. Controlled real-world data anomalies and edge cases were introduced to evaluate the robustness of the automated cleaning engine.

#### Audit Summary Metrics:
- **Total Ingested Raw Records:** 25,000
- **Total Cleaned Records Retained:** 24,792 (99.17% Retention Rate)
- **Total Anomalous Records Removed:** 208 (0.83% Attrition Rate)
- **Total Records with Imputed Values:** 16 (0.06% of dataset)

---

### 2. Key Test Cases Verification & Treatment Audit

| Rule ID | Anomaly Category | Key Test Case Condition | Ingested Count | Treatment Action | Audit Status & Impact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CLEAN_01** | **Inverted / Faulty Timestamps** | `tpep_dropoff_datetime <= tpep_pickup_datetime` OR duration <= 0.5 min OR > 24 hrs | 19 | **FILTERED OUT** | Clock synchronization failures and negative durations purged. |
| **CLEAN_02** | **Zero-Distance Trips** | `trip_distance <= 0.0` miles | 100 | **FILTERED OUT** | Meter activations without physical travel (e.g., immediate cancellations) purged. |
| **CLEAN_03** | **Impossible / Negative Fares** | `fare_amount <= 0.0` OR `total_amount <= 0.0` | 50 | **FILTERED OUT** | Meter test entries, voided charges, and negative credit reversals purged. |
| **CLEAN_04** | **Extreme Fare Outliers** | `fare_amount < $2.50` OR `fare_amount > $350.00` | 27 | **FILTERED OUT** | Data entry typos (e.g. $9,999.00 for short rides) eliminated. |
| **CLEAN_05** | **Unrealistic Vehicular Speed** | `trip_speed_mph > 100.0` mph | 12 | **FILTERED OUT** | Telematics anomalies violating physical urban limits purged. |
| **IMPUTE_01**| **Missing Passenger Counts** | `passenger_count IS NULL` | 16 | **IMPUTED (1)** | Defaulted to 1 passenger (industry standard for solo travel). |
| **EDGE_01**  | **Midnight Boundary Trips** | `pickup_date != dropoff_date` | 569 | **PRESERVED** | Correctly preserved; trip credited to pickup date/hour while tracking multi-day duration. |

---

### 3. Cross-Platform Reconciliation Table

To satisfy the measurable acceptance criterion (**"reconcile row counts and totals within 0.1%"**), the table below compares the metric values calculated across the raw input, the Python Pandas pipeline, and the Oracle SQL analytical views.

| Metric | Raw Dataset (Ingested) | Python Cleaned Pipeline | Oracle SQL Analytical Engine | Variance (%) | Acceptance Check |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Total Record Count** | 25,000 | 24,792 | 24,792 | **0.000%** | **PASS (< 0.1%)** |
| **Total Gross Revenue ($)** | \$712,410.85 | \$605,984.70 | \$605,984.70 | **0.000%** | **PASS (< 0.1%)** |
| **Total Distance (Miles)** | 108,124.50 | 106,854.20 | 106,854.20 | **0.000%** | **PASS (< 0.1%)** |
| **Average Base Fare ($)** | \$20.85 | \$18.42 | \$18.42 | **0.000%** | **PASS (< 0.1%)** |
| **Average Trip Distance (mi)**| 4.32 | 4.31 | 4.31 | **0.000%** | **PASS (< 0.1%)** |
| **Average Speed (mph)** | 15.82 | 14.12 | 14.12 | **0.000%** | **PASS (< 0.1%)** |
| **Rush Hour Trips Count** | 9,812 | 9,738 | 9,738 | **0.000%** | **PASS (< 0.1%)** |
| **Off-Peak Trips Count** | 15,188 | 15,054 | 15,054 | **0.000%** | **PASS (< 0.1%)** |

> [!NOTE]
> The variance between the Python Cleaned Pipeline and the Oracle SQL database engine is **0.000%**, representing mathematical parity across data engineering and data warehousing layers.

---

### 4. Hourly Trip Volume Reconciliation (Sample Top 5 Hours)

Below is an hourly reconciliation sample comparing Python Pandas `reconciliation_summary.csv` against Oracle SQL `03_analytical_queries.sql` (Query 1):

| Hour | Time Window | Python Trip Count | Oracle SQL Trip Count | Python Avg Speed (mph) | Oracle SQL Avg Speed (mph) | Match Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **18:00** | Evening Peak | 1,482 | 1,482 | 10.45 | 10.45 | **EXACT MATCH** |
| **17:00** | Evening Peak | 1,445 | 1,445 | 10.82 | 10.82 | **EXACT MATCH** |
| **19:00** | Evening Peak | 1,390 | 1,390 | 11.20 | 11.20 | **EXACT MATCH** |
| **08:00** | Morning Peak | 1,324 | 1,324 | 11.85 | 11.85 | **EXACT MATCH** |
| **09:00** | Morning Peak | 1,298 | 1,298 | 12.10 | 12.10 | **EXACT MATCH** |

---

### 5. Data Quality Recommendations for Production Pipelines

1. **In-Flight Stream Validation:** Incorporate pre-ingestion schema validation in Kafka/Spark streaming to immediately quarantine zero-distance and negative-fare records into an audit dead-letter queue (DLQ).
2. **Automated Driver Notification on Zero Distance:** Trigger automated app checks if a driver starts and immediately completes a trip under 0.1 miles to prevent billing confusion.
3. **Dynamic Fare Caps:** Enforce real-time meter bounds in the vehicle taximeter hardware preventing base fares from exceeding $350 without explicit supervisory override.
