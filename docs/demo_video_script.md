# Demo Video Presentation Script & Walkthrough Guide
## Project 18: Ride-Hailing or Taxi Trip Analysis

---

### Video Overview & Metadata
- **Target Video Duration:** 5 to 6 minutes
- **Audience:** Technical evaluators, BI architects, and executive mobility stakeholders
- **Key Deliverables Showcased:** Python ETL pipeline, unit test execution, Oracle SQL star schema & window functions, Power BI dashboard & heatmaps, business insights.

---

### Minute-by-Minute Script

#### [00:00 - 00:45] Scene 1: Introduction & Executive Problem Statement
- **Screen:** Display title slide / project README in IDE or presentation deck.
- **Presenter Script:**
  > "Hello everyone. Welcome to the technical walkthrough for **Project 18: Ride-Hailing and Taxi Trip Analysis**.
  > In dense urban transportation networks like New York City, balancing driver availability against hyper-volatile passenger demand is a multi-million-dollar challenge. In this project, we analyze over 24,000 real-world trip records to answer four core questions:
  > First, when do morning and evening rush hours occur and what is the exact traffic speed penalty?
  > Second, which origin-to-destination routes generate the highest passenger volume and revenue?
  > Third, how do we engineer automated data cleaning to purge edge cases like zero-distance trips and impossible fares?
  > And fourth, how do we guarantee 100% mathematical reconciliation across Python, Oracle SQL, and Power BI?"

---

#### [00:45 - 01:50] Scene 2: Python ETL Pipeline & Key Test Case Detection
- **Screen:** Split screen showing `src/etl_clean.py` and terminal execution.
- **Presenter Script:**
  > "Let's begin with data engineering and quality assurance. Our raw telemetry ingested 25,000 trips containing deliberate real-world anomalies.
  > In `src/etl_clean.py`, we implement six strict data cleaning rules:
  > Rule 1 purges inverted timestamps where dropoff preceded pickup.
  > Rule 2 detects and eliminates 100 zero-distance trips where meters ran without vehicle movement.
  > Rule 3 removes negative and zero fare charges resulting from meter testing or cancellation refunds.
  > Rule 4 eliminates extreme fare outliers beyond our \$350 domain boundary.
  > Rule 5 removes telematics records with impossible speeds over 100 mph.
  > Crucially, our pipeline preserves and properly handles 569 midnight boundary trips that crossed from 23:58 into the next morning, ensuring date continuity.
  > Out of 25,000 rows, exactly 208 anomalous records were filtered, yielding a clean data retention rate of 99.17%."

---

#### [01:50 - 02:40] Scene 3: Datetime Feature Engineering & Unit Testing
- **Screen:** Run `pytest tests/test_cleaning_and_features.py` in the terminal.
- **Presenter Script:**
  > "From the clean timestamps, we engineered core operational features: trip duration in minutes, vehicular speed in miles per hour, day-of-week indicators, and an intelligent rush hour binary flag isolating weekday peaks between 7-9 AM and 4-7 PM.
  > Here in the terminal, we execute our automated test suite via pytest. As you can see, all 9 unit tests pass with 100% success—verifying zero-distance elimination, midnight trip continuity, referential integrity across our star schema, and exact revenue reconciliation."

---

#### [02:40 - 03:50] Scene 4: Oracle SQL Star Schema & Advanced Window Functions
- **Screen:** Display Oracle SQL Developer or VS Code showing `sql/01_ddl_tables_star_schema.sql` and `sql/03_analytical_queries.sql`.
- **Presenter Script:**
  > "Next, we transition to our Enterprise Data Warehouse. We designed a clean Star Schema: a centralized `FACT_TAXI_TRIPS` table surrounded by five dimensions: `DIM_DATE`, `DIM_TIME`, `DIM_LOCATION`, `DIM_PAYMENT_TYPE`, and `DIM_RATE_CODE`.
  > In `03_analytical_queries.sql`, we leverage Oracle SQL window functions:
  > Query 1 computes hourly demand ranks using `RANK() OVER (ORDER BY COUNT(*) DESC)` alongside congestion ranks based on average speed.
  > Query 2 provides a comparative analysis of rush hour versus off-peak performance.
  > Query 3 uses `DENSE_RANK()` to extract the top 10 most popular routes.
  > Query 4 computes a 3-hour moving average using `AVG() OVER (ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING)`.
  > And in `04_views_and_procedures.sql`, we provide production reporting views and a PL/SQL stored procedure that automates data anomaly auditing into a dedicated logging table."

---

#### [03:50 - 05:00] Scene 5: Power BI Dashboard & Visualizations
- **Screen:** Open Power BI Desktop or display `reports/figures/hourly_trip_heatmap.png`, `peak_hour_distribution.png`, and `top_10_popular_routes.png`.
- **Presenter Script:**
  > "Now let's examine the executive Power BI reporting suite.
  > Page 1 delivers high-level operational visibility: 24,792 completed trips, \$605,984 in gross revenue, an average base fare of \$18.42, and an average trip distance of 4.31 miles.
  > Page 2 fulfills our core acceptance criteria with our Hour-of-Day by Day-of-Week Demand Heatmap. Notice the intense red hotspots concentrated on Friday and Thursday evenings between 17:00 and 19:00.
  > Adjacent to the heatmap, our dual-axis chart demonstrates the inverse congestion relationship: as trip volume surges during evening rush hour, average vehicular speed plummets from 22 mph in the early morning down to just 10.45 mph at 6 PM.
  > Page 3 highlights high-density corridors: routes between Midtown Center, Times Square, and the Upper East Side dominate volume, while airport corridors connecting JFK and LaGuardia generate over 28% of total revenue despite representing just 11.8% of trips."

---

#### [05:00 - 05:45] Scene 6: Business Recommendations & Wrap-Up
- **Screen:** Display `docs/business_insights_summary.md` and reconciliation summary table.
- **Presenter Script:**
  > "To conclude, our analysis offers three concrete recommendations for fleet operators:
  > First, introduce dynamic velocity-linked surge pricing during the 16:30–19:00 window to compensate drivers for gridlock delays.
  > Second, establish predictive airport staging corridors aligned with real-time flight arrival banks at JFK and LaGuardia.
  > And third, integrate pre-ingestion streaming checks to prevent meter corruption at the source.
  > Most importantly, our metrics across Python, Oracle SQL, and Power BI achieve an exact 0.000% variance, ensuring complete enterprise data consistency.
  > Thank you for your time."
