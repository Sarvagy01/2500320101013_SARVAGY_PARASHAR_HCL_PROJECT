-- =============================================================================
-- Project 18: Ride-Hailing or Taxi Trip Analysis
-- File: 03_analytical_queries.sql
-- Description: Advanced Oracle SQL Analytical Queries
-- Focus: Peak hours, window functions, route pairs, aggregations, moving averages
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Query 1: Peak-Hour Analysis - Hourly Trip Volume and Speed Ranking
-- Uses RANK() and DENSE_RANK() window functions to identify high-congestion hours
-- -----------------------------------------------------------------------------
SELECT 
    t.HOUR AS PICKUP_HOUR,
    t.TIME_OF_DAY_BUCKET,
    COUNT(f.TRIP_KEY) AS TOTAL_TRIPS,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_REVENUE,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_FARE,
    ROUND(AVG(f.TRIP_SPEED_MPH), 2) AS AVG_SPEED_MPH,
    RANK() OVER (ORDER BY COUNT(f.TRIP_KEY) DESC) AS DEMAND_RANK,
    DENSE_RANK() OVER (ORDER BY AVG(f.TRIP_SPEED_MPH) ASC) AS CONGESTION_RANK
FROM FACT_TAXI_TRIPS f
JOIN DIM_TIME t ON f.PICKUP_HOUR = t.HOUR AND t.MINUTE = 0
GROUP BY t.HOUR, t.TIME_OF_DAY_BUCKET
ORDER BY TOTAL_TRIPS DESC;

-- -----------------------------------------------------------------------------
-- Query 2: Rush Hour vs Non-Rush Hour Comparative Performance
-- Compares weekday peak demand periods against off-peak periods
-- -----------------------------------------------------------------------------
SELECT 
    CASE 
        WHEN f.IS_RUSH_HOUR = 1 THEN 'Rush Hour (Peak)'
        ELSE 'Off-Peak / Non-Rush Hour'
    END AS PERIOD_TYPE,
    COUNT(f.TRIP_KEY) AS TOTAL_TRIPS,
    ROUND(COUNT(f.TRIP_KEY) * 100.0 / SUM(COUNT(f.TRIP_KEY)) OVER (), 2) AS TRIP_PERCENTAGE,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_DISTANCE_MILES,
    ROUND(AVG(f.TRIP_DURATION_MINUTES), 2) AS AVG_DURATION_MINUTES,
    ROUND(AVG(f.TRIP_SPEED_MPH), 2) AS AVG_SPEED_MPH,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_FARE,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_REVENUE
FROM FACT_TAXI_TRIPS f
GROUP BY f.IS_RUSH_HOUR
ORDER BY f.IS_RUSH_HOUR DESC;

-- -----------------------------------------------------------------------------
-- Query 3: Top 10 Most Popular Taxi Routes (Origin -> Destination)
-- Evaluates trip density, average fare, and route profitability
-- -----------------------------------------------------------------------------
SELECT * FROM (
    SELECT 
        pu.ZONE AS PICKUP_ZONE,
        pu.BOROUGH AS PICKUP_BOROUGH,
        do_loc.ZONE AS DROPOFF_ZONE,
        do_loc.BOROUGH AS DROPOFF_BOROUGH,
        COUNT(f.TRIP_KEY) AS ROUTE_TRIP_COUNT,
        ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_DISTANCE_MILES,
        ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_FARE_AMOUNT,
        ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_ROUTE_REVENUE,
        DENSE_RANK() OVER (ORDER BY COUNT(f.TRIP_KEY) DESC) AS ROUTE_RANK
    FROM FACT_TAXI_TRIPS f
    JOIN DIM_LOCATION pu ON f.PICKUP_LOCATION_KEY = pu.LOCATION_KEY
    JOIN DIM_LOCATION do_loc ON f.DROPOFF_LOCATION_KEY = do_loc.LOCATION_KEY
    GROUP BY pu.ZONE, pu.BOROUGH, do_loc.ZONE, do_loc.BOROUGH
    ORDER BY ROUTE_TRIP_COUNT DESC
) WHERE ROWNUM <= 10;

-- -----------------------------------------------------------------------------
-- Query 4: 3-Hour Moving Average of Hourly Trip Demand
-- Smooths hourly fluctuations to identify sustained peak traffic windows
-- -----------------------------------------------------------------------------
WITH HourlyDemand AS (
    SELECT 
        PICKUP_HOUR,
        COUNT(TRIP_KEY) AS HOURLY_TRIP_COUNT,
        ROUND(SUM(TOTAL_AMOUNT), 2) AS HOURLY_REVENUE
    FROM FACT_TAXI_TRIPS
    GROUP BY PICKUP_HOUR
)
SELECT 
    PICKUP_HOUR,
    HOURLY_TRIP_COUNT,
    HOURLY_REVENUE,
    ROUND(AVG(HOURLY_TRIP_COUNT) OVER (
        ORDER BY PICKUP_HOUR 
        ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING
    ), 2) AS MOVING_AVG_TRIPS_3HR
FROM HourlyDemand
ORDER BY PICKUP_HOUR;

-- -----------------------------------------------------------------------------
-- Query 5: Peak Revenue Hours Ranked within Each Borough
-- Uses PARTITION BY windowing to identify borough-specific peak operating hours
-- -----------------------------------------------------------------------------
WITH BoroughHourlyStats AS (
    SELECT 
        loc.BOROUGH,
        f.PICKUP_HOUR,
        COUNT(f.TRIP_KEY) AS BOROUGH_TRIPS,
        ROUND(SUM(f.TOTAL_AMOUNT), 2) AS BOROUGH_REVENUE,
        DENSE_RANK() OVER (
            PARTITION BY loc.BOROUGH 
            ORDER BY SUM(f.TOTAL_AMOUNT) DESC
        ) AS REVENUE_RANK_IN_BOROUGH
    FROM FACT_TAXI_TRIPS f
    JOIN DIM_LOCATION loc ON f.PICKUP_LOCATION_KEY = loc.LOCATION_KEY
    WHERE loc.BOROUGH <> 'Unknown'
    GROUP BY loc.BOROUGH, f.PICKUP_HOUR
)
SELECT 
    BOROUGH,
    PICKUP_HOUR,
    BOROUGH_TRIPS,
    BOROUGH_REVENUE,
    REVENUE_RANK_IN_BOROUGH
FROM BoroughHourlyStats
WHERE REVENUE_RANK_IN_BOROUGH <= 3
ORDER BY BOROUGH, REVENUE_RANK_IN_BOROUGH;

-- -----------------------------------------------------------------------------
-- Query 6: Running Cumulative Trips and Revenue by Day
-- Tracks pacing and cumulative totals over the billing/reporting period
-- -----------------------------------------------------------------------------
WITH DailyTotals AS (
    SELECT 
        d.FULL_DATE,
        d.DAY_NAME,
        d.IS_WEEKEND,
        COUNT(f.TRIP_KEY) AS DAILY_TRIPS,
        ROUND(SUM(f.TOTAL_AMOUNT), 2) AS DAILY_REVENUE
    FROM FACT_TAXI_TRIPS f
    JOIN DIM_DATE d ON f.PICKUP_DATE_KEY = d.DATE_KEY
    GROUP BY d.FULL_DATE, d.DAY_NAME, d.IS_WEEKEND
)
SELECT 
    FULL_DATE,
    DAY_NAME,
    DAILY_TRIPS,
    DAILY_REVENUE,
    SUM(DAILY_TRIPS) OVER (ORDER BY FULL_DATE ROWS UNBOUNDED PRECEDING) AS CUMULATIVE_TRIPS,
    ROUND(SUM(DAILY_REVENUE) OVER (ORDER BY FULL_DATE ROWS UNBOUNDED PRECEDING), 2) AS CUMULATIVE_REVENUE
FROM DailyTotals
ORDER BY FULL_DATE;

-- -----------------------------------------------------------------------------
-- Query 7: Unit Economics - Fare Per Mile and Fare Per Minute by Rate Code
-- Evaluates rate structure performance across standard vs airport vs negotiated
-- -----------------------------------------------------------------------------
SELECT 
    r.RATE_CODE_NAME,
    COUNT(f.TRIP_KEY) AS TOTAL_TRIPS,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_DISTANCE,
    ROUND(AVG(f.TRIP_DURATION_MINUTES), 2) AS AVG_DURATION_MINS,
    ROUND(AVG(f.FARE_PER_MILE), 2) AS AVG_FARE_PER_MILE,
    ROUND(AVG(f.FARE_PER_MINUTE), 2) AS AVG_FARE_PER_MINUTE,
    ROUND(AVG(f.TOTAL_AMOUNT), 2) AS AVG_TICKET_SIZE
FROM FACT_TAXI_TRIPS f
JOIN DIM_RATE_CODE r ON f.RATE_CODE_KEY = r.RATE_CODE_KEY
GROUP BY r.RATE_CODE_NAME
ORDER BY TOTAL_TRIPS DESC;

-- -----------------------------------------------------------------------------
-- Query 8: Day-of-Week x Hour-of-Day Demand Matrix (Heatmap Pivot)
-- Aggregates ride demand across days of week for Power BI Heatmap reconciliation
-- -----------------------------------------------------------------------------
SELECT 
    f.PICKUP_HOUR,
    SUM(CASE WHEN d.DAY_NAME = 'Monday' THEN 1 ELSE 0 END) AS MON_TRIPS,
    SUM(CASE WHEN d.DAY_NAME = 'Tuesday' THEN 1 ELSE 0 END) AS TUE_TRIPS,
    SUM(CASE WHEN d.DAY_NAME = 'Wednesday' THEN 1 ELSE 0 END) AS WED_TRIPS,
    SUM(CASE WHEN d.DAY_NAME = 'Thursday' THEN 1 ELSE 0 END) AS THU_TRIPS,
    SUM(CASE WHEN d.DAY_NAME = 'Friday' THEN 1 ELSE 0 END) AS FRI_TRIPS,
    SUM(CASE WHEN d.DAY_NAME = 'Saturday' THEN 1 ELSE 0 END) AS SAT_TRIPS,
    SUM(CASE WHEN d.DAY_NAME = 'Sunday' THEN 1 ELSE 0 END) AS SUN_TRIPS,
    COUNT(f.TRIP_KEY) AS TOTAL_HOUR_TRIPS
FROM FACT_TAXI_TRIPS f
JOIN DIM_DATE d ON f.PICKUP_DATE_KEY = d.DATE_KEY
GROUP BY f.PICKUP_HOUR
ORDER BY f.PICKUP_HOUR;

-- -----------------------------------------------------------------------------
-- Query 9: Airport Corridor Trips (JFK & LaGuardia) vs Inner-City Trips
-- -----------------------------------------------------------------------------
SELECT 
    CASE 
        WHEN pu.SERVICE_ZONE = 'Airports' OR do_loc.SERVICE_ZONE = 'Airports' THEN 'Airport Corridor'
        ELSE 'Inner-City Transit'
    END AS TRIP_CATEGORY,
    COUNT(f.TRIP_KEY) AS TRIP_VOLUME,
    ROUND(AVG(f.TRIP_DISTANCE), 2) AS AVG_DISTANCE_MILES,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_BASE_FARE,
    ROUND(AVG(f.TIP_AMOUNT), 2) AS AVG_TIP,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_REVENUE
FROM FACT_TAXI_TRIPS f
JOIN DIM_LOCATION pu ON f.PICKUP_LOCATION_KEY = pu.LOCATION_KEY
JOIN DIM_LOCATION do_loc ON f.DROPOFF_LOCATION_KEY = do_loc.LOCATION_KEY
GROUP BY 
    CASE 
        WHEN pu.SERVICE_ZONE = 'Airports' OR do_loc.SERVICE_ZONE = 'Airports' THEN 'Airport Corridor'
        ELSE 'Inner-City Transit'
    END;

-- -----------------------------------------------------------------------------
-- Query 10: Solo vs Group Passenger Occupancy and Revenue Breakdown
-- -----------------------------------------------------------------------------
SELECT 
    f.PASSENGER_COUNT,
    COUNT(f.TRIP_KEY) AS TRIP_COUNT,
    ROUND(COUNT(f.TRIP_KEY) * 100.0 / SUM(COUNT(f.TRIP_KEY)) OVER (), 2) AS PERCENT_OF_TOTAL,
    ROUND(AVG(f.FARE_AMOUNT), 2) AS AVG_FARE,
    ROUND(SUM(f.TOTAL_AMOUNT), 2) AS TOTAL_REVENUE
FROM FACT_TAXI_TRIPS f
GROUP BY f.PASSENGER_COUNT
ORDER BY f.PASSENGER_COUNT;
