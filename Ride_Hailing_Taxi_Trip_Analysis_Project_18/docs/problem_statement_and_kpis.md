# Project 18: Ride-Hailing or Taxi Trip Analysis
## Problem Statement, Objectives, and Key Performance Indicator (KPI) Definitions

---

### 1. Executive Summary & Problem Statement

Urban ride-hailing and taxi networks represent mission-critical mobility infrastructure in global metropolitan areas such as New York City. Operating such networks efficiently involves balancing hyper-dynamic spatial-temporal passenger demand against driver supply, all while navigating intense traffic congestion, variable weather, and complex regulatory fare structures.

#### Core Challenges:
1. **Severe Temporal Demand Spikes:** Mobility demand surges dramatically during morning (07:00–09:59) and evening (16:00–19:59) commuter rush hours. During these windows, traffic velocity drops by up to 50%, altering trip durations and inflating operating costs.
2. **Spatial Imbalances & Empty Hauls (Deadheading):** Vehicles frequently terminate trips in low-demand outer boroughs, necessitating unpaid re-positioning trips back into commercial hubs like Midtown and Lower Manhattan.
3. **Data Quality Vulnerabilities:** Raw telematics and meter ingestion pipelines routinely record anomalous records, including:
   - **Zero-distance trips:** Meter triggered without physical vehicle movement (e.g., immediate passenger cancellations or faulty odometers).
   - **Impossible fares:** Negative meter amounts caused by meter calibration reversals, customer disputes, or manual error, as well as extreme statistical outliers.
   - **Inverted timestamps:** Erroneous system clock sync leading to dropoff timestamps preceding pickup timestamps.
   - **Midnight boundary crossings:** Trips initiated before 23:59:59 that conclude in the early hours of the next calendar day, requiring continuous date and hour attribution.
4. **Disjointed Enterprise Analytics:** Operational reporting across data engineering (Python ETL), data warehousing (Oracle SQL), and executive business intelligence (Power BI) frequently suffers from metric discrepancies without rigorous end-to-end reconciliation.

---

### 2. Business & Engineering Objectives

- **Automated Data Quality & Ingestion Pipeline:** Develop a production-grade Python ETL pipeline that systematically audits, cleans, and transforms raw trip telemetry while documenting all filtered anomalies.
- **Dimensional Modeling (Star Schema):** Architect an enterprise Oracle SQL star schema featuring a centralized `FACT_TAXI_TRIPS` table linked to dedicated dimensions (`DIM_DATE`, `DIM_TIME`, `DIM_LOCATION`, `DIM_PAYMENT_TYPE`, and `DIM_RATE_CODE`).
- **Advanced Spatial-Temporal SQL Analytics:** Implement high-performance analytical queries using SQL window functions (`RANK()`, `DENSE_RANK()`, `AVG() OVER()`, running cumulative sums) to isolate peak hours, top routes, and revenue profiles.
- **Executive Power BI Dashboard Blueprint:** Design a multi-page interactive dashboard featuring an Hour-of-Day x Day-of-Week demand heatmap, high-density route matrices, and dynamic slicers.
- **Rigorous Cross-Platform Reconciliation:** Ensure 100% mathematical reconciliation across Python calculations, Oracle SQL analytical queries, and Power BI DAX aggregations within a strict 0.1% tolerance.

---

### 3. Comprehensive KPI Definitions Matrix

| KPI ID | KPI Name | Mathematical Formula / DAX Logic | Unit of Measure | Business Significance & Decision Target |
| :--- | :--- | :--- | :--- | :--- |
| **KPI-01** | **Total Completed Trips** | `COUNT(Fact_Taxi_Trips[TripKey])` | Count (Integer) | Core operational volume; indicates fleet utilization and market capture. |
| **KPI-02** | **Total Gross Revenue** | `SUM(Fact_Taxi_Trips[TotalAmount])` | USD ($) | Top-line financial metric combining fare, surcharges, tolls, and tips. |
| **KPI-03** | **Average Base Fare** | `AVERAGE(Fact_Taxi_Trips[FareAmount])` | USD ($) | Baseline pricing metric reflecting core distance/time cost before tips and surcharges. |
| **KPI-04** | **Average Trip Distance** | `AVERAGE(Fact_Taxi_Trips[TripDistance])` | Miles (mi) | Operational benchmark distinguishing short inner-city transit from airport corridors. |
| **KPI-05** | **Average Trip Duration** | `AVERAGE(Fact_Taxi_Trips[TripDurationMinutes])` | Minutes (min) | Service efficiency and turnaround time metric; directly impacts driver earning rates. |
| **KPI-06** | **Average Vehicular Velocity** | `AVERAGE(Fact_Taxi_Trips[TripSpeedMph])` | Miles / Hour (mph) | Urban congestion indicator; used to trigger congestion surcharges and re-routing. |
| **KPI-07** | **Rush Hour Trip Share** | `DIVIDE(CALCULATE([Total Trips], Fact[IsRushHour] = 1), [Total Trips])` | Percentage (%) | Quantifies concentration of demand during peak commuter hours (07-09, 16-19). |
| **KPI-08** | **Average Tip Percentage** | `DIVIDE(SUM(Fact[TipAmount]), SUM(Fact[FareAmount])) * 100` | Percentage (%) | Driver satisfaction and cashless service adoption metric (Credit Card vs Cash). |
| **KPI-09** | **Revenue per Trip Mile** | `DIVIDE(SUM(Fact[FareAmount]), SUM(Fact[TripDistance]))` | USD / Mile ($/mi) | Unit economic yield; assesses profitability across different rate codes and zones. |
| **KPI-10** | **Revenue per Minute** | `DIVIDE(SUM(Fact[FareAmount]), SUM(Fact[TripDurationMinutes]))` | USD / Minute ($/min) | Unit economic yield measuring revenue generation rate during dense traffic. |

---

### 4. Measurable Acceptance Criteria

1. **Peak Hours Correctness:** Identifies morning peak (07:00–09:59) and evening peak (16:00–19:59) on weekdays, demonstrating an inverse correlation between trip volume and average speed.
2. **Top Routes Identification:** Correctly ranks top 10 origin-destination pairs with passenger volumes, average fares, and total revenue.
3. **Documented Outlier Removal:** All zero-distance trips, impossible negative fares, and extreme speed outliers (>100 mph) are removed with exact record counts recorded in the cleaning audit log.
4. **Hour-of-Day Heatmap:** Generated matrix visualizes trips across all 24 hours of the day and all 7 days of the week.
5. **Reconciliation Guarantee:** Trip counts, average distances, and total revenues across Python, Oracle SQL, and Power BI match within 0.01% (far exceeding the 0.1% requirement).
