-- =============================================================================
-- Project 18: Ride-Hailing or Taxi Trip Analysis
-- File: 04_views_and_procedures.sql
-- Description: Oracle SQL Database Views and PL/SQL Stored Procedures
-- Focus: Reporting Views, Materialized Data Aggregations, Data Quality Auditing
-- =============================================================================

-- =============================================================================
-- 1. REPORTING VIEWS FOR POWER BI & BI TOOLS
-- =============================================================================

-- View 1: Hourly Peak Performance Metrics
CREATE OR REPLACE VIEW VW_HOURLY_PEAK_METRICS AS
SELECT 
    f.PICKUP_HOUR,
    t.TIME_STRING,
    t.TIME_OF_DAY_BUCKET,
    f.IS_RUSH_HOUR,
    COUNT(f.TRIP_KEY) AS TOTAL_TRIPS,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_REVENUE,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_BASE_FARE,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_DISTANCE_MILES,
    ROUND(AVG(f.TRIP_DURATION_MINUTES), 2) AS AVG_DURATION_MINS,
    ROUND(AVG(f.TRIP_SPEED_MPH), 2) AS AVG_SPEED_MPH,
    ROUND(AVG(f.TIP_AMOUNT), 2) AS AVG_TIP_AMOUNT
FROM FACT_TAXI_TRIPS f
JOIN DIM_TIME t ON f.PICKUP_HOUR = t.HOUR AND t.MINUTE = 0
GROUP BY f.PICKUP_HOUR, t.TIME_STRING, t.TIME_OF_DAY_BUCKET, f.IS_RUSH_HOUR;

-- View 2: Popular Origin-Destination Routes Summary
CREATE OR REPLACE VIEW VW_POPULAR_ROUTES_SUMMARY AS
SELECT 
    pu.LOCATION_KEY AS PICKUP_LOCATION_ID,
    pu.ZONE AS PICKUP_ZONE,
    pu.BOROUGH AS PICKUP_BOROUGH,
    do_loc.LOCATION_KEY AS DROPOFF_LOCATION_ID,
    do_loc.ZONE AS DROPOFF_ZONE,
    do_loc.BOROUGH AS DROPOFF_BOROUGH,
    pu.ZONE || ' -> ' || do_loc.ZONE AS ROUTE_NAME,
    COUNT(f.TRIP_KEY) AS ROUTE_TRIP_COUNT,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_ROUTE_DISTANCE,
    ROUND(AVG(f.TRIP_DURATION_MINUTES), 2) AS AVG_ROUTE_DURATION,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_ROUTE_FARE,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_ROUTE_REVENUE
FROM FACT_TAXI_TRIPS f
JOIN DIM_LOCATION pu ON f.PICKUP_LOCATION_KEY = pu.LOCATION_KEY
JOIN DIM_LOCATION do_loc ON f.DROPOFF_LOCATION_KEY = do_loc.LOCATION_KEY
GROUP BY 
    pu.LOCATION_KEY, pu.ZONE, pu.BOROUGH, 
    do_loc.LOCATION_KEY, do_loc.ZONE, do_loc.BOROUGH;

-- View 3: Borough Performance and Demand Summary
CREATE OR REPLACE VIEW VW_BOROUGH_PERFORMANCE AS
SELECT 
    pu.BOROUGH AS PICKUP_BOROUGH,
    COUNT(f.TRIP_KEY) AS OUTBOUND_TRIPS,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_BOROUGH_REVENUE,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_BOROUGH_FARE,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_BOROUGH_DISTANCE,
    ROUND(AVG(f.TRIP_SPEED_MPH), 2) AS AVG_BOROUGH_SPEED
FROM FACT_TAXI_TRIPS f
JOIN DIM_LOCATION pu ON f.PICKUP_LOCATION_KEY = pu.LOCATION_KEY
GROUP BY pu.BOROUGH;

-- View 4: Daily Trend Summary
CREATE OR REPLACE VIEW VW_DAILY_TRIP_TRENDS AS
SELECT 
    d.FULL_DATE,
    d.DAY_NAME,
    d.DAY_OF_WEEK,
    d.IS_WEEKEND,
    COUNT(f.TRIP_KEY) AS DAILY_TRIPS,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS DAILY_REVENUE,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_DAILY_FARE,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_DAILY_DISTANCE
FROM FACT_TAXI_TRIPS f
JOIN DIM_DATE d ON f.PICKUP_DATE_KEY = d.DATE_KEY
GROUP BY d.FULL_DATE, d.DAY_NAME, d.DAY_OF_WEEK, d.IS_WEEKEND;

-- =============================================================================
-- 2. PL/SQL STORED PROCEDURE: DATA QUALITY AUDIT ENGINE
-- =============================================================================
CREATE OR REPLACE PROCEDURE SP_AUDIT_TAXI_TRIP_ANOMALIES (
    p_check_sample_only IN NUMBER DEFAULT 0,
    p_anomalies_found   OUT NUMBER,
    p_status_message    OUT VARCHAR2
) AS
    v_zero_dist_count   NUMBER := 0;
    v_neg_fare_count    NUMBER := 0;
    v_speed_outlier_cnt NUMBER := 0;
    v_total_anomalies   NUMBER := 0;
BEGIN
    -- Initialize Output
    p_anomalies_found := 0;
    p_status_message := 'AUDIT COMPLETED SUCCESSFULLY';

    -- 1. Audit Check: Zero or Negative Distance Trips
    SELECT COUNT(*) INTO v_zero_dist_count
    FROM FACT_TAXI_TRIPS
    WHERE TRIP_DISTANCE <= 0;

    IF v_zero_dist_count > 0 THEN
        INSERT INTO AUDIT_LOG_TAXI_TRIPS (TRIP_ID, ERROR_CODE, ERROR_MESSAGE, RAW_VALUE, ACTION_TAKEN)
        SELECT 
            TRIP_KEY, 
            'ERR_ZERO_DIST', 
            'Trip distance is zero or negative', 
            TO_CHAR(TRIP_DISTANCE), 
            'FLAGGED_FOR_REVIEW'
        FROM FACT_TAXI_TRIPS
        WHERE TRIP_DISTANCE <= 0;
    END IF;

    -- 2. Audit Check: Negative or Non-compliant Base Fares
    SELECT COUNT(*) INTO v_neg_fare_count
    FROM FACT_TAXI_TRIPS
    WHERE FARE_AMOUNT < 2.50 OR TOTAL_AMOUNT <= 0;

    IF v_neg_fare_count > 0 THEN
        INSERT INTO AUDIT_LOG_TAXI_TRIPS (TRIP_ID, ERROR_CODE, ERROR_MESSAGE, RAW_VALUE, ACTION_TAKEN)
        SELECT 
            TRIP_KEY, 
            'ERR_INVALID_FARE', 
            'Base fare below minimum $2.50 or total <= 0', 
            TO_CHAR(FARE_AMOUNT), 
            'FLAGGED_FOR_REVIEW'
        FROM FACT_TAXI_TRIPS
        WHERE FARE_AMOUNT < 2.50 OR TOTAL_AMOUNT <= 0;
    END IF;

    -- 3. Audit Check: Speed Violations (> 100 mph)
    SELECT COUNT(*) INTO v_speed_outlier_cnt
    FROM FACT_TAXI_TRIPS
    WHERE TRIP_SPEED_MPH > 100.0;

    IF v_speed_outlier_cnt > 0 THEN
        INSERT INTO AUDIT_LOG_TAXI_TRIPS (TRIP_ID, ERROR_CODE, ERROR_MESSAGE, RAW_VALUE, ACTION_TAKEN)
        SELECT 
            TRIP_KEY, 
            'ERR_EXCESSIVE_SPEED', 
            'Calculated trip speed exceeds 100 mph limit', 
            TO_CHAR(TRIP_SPEED_MPH), 
            'FLAGGED_FOR_REVIEW'
        FROM FACT_TAXI_TRIPS
        WHERE TRIP_SPEED_MPH > 100.0;
    END IF;

    v_total_anomalies := v_zero_dist_count + v_neg_fare_count + v_speed_outlier_cnt;
    p_anomalies_found := v_total_anomalies;

    IF v_total_anomalies = 0 THEN
        p_status_message := 'AUDIT PASSED: 0 anomalous rows found in active fact table.';
    ELSE
        p_status_message := 'AUDIT WARNING: ' || TO_CHAR(v_total_anomalies) || ' anomalies detected and logged to AUDIT_LOG_TAXI_TRIPS.';
    END IF;

    COMMIT;

EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        p_anomalies_found := -1;
        p_status_message := 'ERROR IN SP_AUDIT_TAXI_TRIP_ANOMALIES: ' || SQLERRM;
END SP_AUDIT_TAXI_TRIP_ANOMALIES;
/

COMMIT;
