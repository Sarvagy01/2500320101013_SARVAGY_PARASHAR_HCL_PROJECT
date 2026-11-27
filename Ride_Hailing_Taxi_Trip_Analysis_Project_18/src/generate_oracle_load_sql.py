"""
generate_oracle_load_sql.py
===========================
Generates 02_load_data.sql containing direct Oracle INSERT statements for
Dimension tables and 1000 Fact rows, plus SQL*Loader (.ctl) scripts.
"""

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
OUT_SQL = os.path.join(BASE_DIR, "sql", "02_load_data.sql")
CTL_DIR = os.path.join(BASE_DIR, "sql")

def generate():
    lines = []
    lines.append("-- =============================================================================")
    lines.append("-- Project 18: Ride-Hailing or Taxi Trip Analysis")
    lines.append("-- File: 02_load_data.sql")
    lines.append("-- Description: Seed data for Dimension tables and sample Fact rows")
    lines.append("-- =============================================================================\n")
    lines.append("SET DEFINE OFF;\n")

    # 1. Dim_Payment_Type
    lines.append("-- -------------------------------------------------------------")
    lines.append("-- 1. Load DIM_PAYMENT_TYPE")
    lines.append("-- -------------------------------------------------------------")
    df_pmt = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_payment_type.csv"))
    for _, r in df_pmt.iterrows():
        lines.append(f"INSERT INTO DIM_PAYMENT_TYPE (PAYMENT_TYPE_KEY, PAYMENT_TYPE_NAME) VALUES ({r['PaymentTypeKey']}, '{r['PaymentTypeName']}');")
    lines.append("COMMIT;\n")

    # 2. Dim_Rate_Code
    lines.append("-- -------------------------------------------------------------")
    lines.append("-- 2. Load DIM_RATE_CODE")
    lines.append("-- -------------------------------------------------------------")
    df_rate = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_rate_code.csv"))
    for _, r in df_rate.iterrows():
        lines.append(f"INSERT INTO DIM_RATE_CODE (RATE_CODE_KEY, RATE_CODE_NAME) VALUES ({r['RateCodeKey']}, '{r['RateCodeName']}');")
    lines.append("COMMIT;\n")

    # 3. Dim_Location
    lines.append("-- -------------------------------------------------------------")
    lines.append("-- 3. Load DIM_LOCATION (Zones)")
    lines.append("-- -------------------------------------------------------------")
    df_loc = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_location.csv"))
    for _, r in df_loc.iterrows():
        zone_esc = str(r['Zone']).replace("'", "''")
        lines.append(f"INSERT INTO DIM_LOCATION (LOCATION_KEY, BOROUGH, ZONE, SERVICE_ZONE) VALUES ({r['LocationKey']}, '{r['Borough']}', '{zone_esc}', '{r['ServiceZone']}');")
    lines.append("COMMIT;\n")

    # 4. Dim_Date
    lines.append("-- -------------------------------------------------------------")
    lines.append("-- 4. Load DIM_DATE")
    lines.append("-- -------------------------------------------------------------")
    df_date = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_date.csv"))
    for _, r in df_date.iterrows():
        lines.append(f"INSERT INTO DIM_DATE (DATE_KEY, FULL_DATE, DAY_OF_WEEK, DAY_NAME, DAY_OF_MONTH, MONTH_NUMBER, MONTH_NAME, QUARTER, YEAR, IS_WEEKEND) VALUES ({r['DateKey']}, TO_DATE('{r['FullDate']}', 'YYYY-MM-DD'), {r['DayOfWeek']}, '{r['DayName']}', {r['DayOfMonth']}, {r['MonthNumber']}, '{r['MonthName']}', {r['Quarter']}, {r['Year']}, {r['IsWeekend']});")
    lines.append("COMMIT;\n")

    # 5. Dim_Time (sample hourly intervals)
    lines.append("-- -------------------------------------------------------------")
    lines.append("-- 5. Load DIM_TIME (Standard 24 Hourly Slots)")
    lines.append("-- -------------------------------------------------------------")
    df_time = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_time.csv"))
    df_time_hourly = df_time[df_time['Minute'] == 0]
    for _, r in df_time_hourly.iterrows():
        lines.append(f"INSERT INTO DIM_TIME (TIME_KEY, HOUR, MINUTE, TIME_STRING, TIME_OF_DAY_BUCKET, IS_RUSH_HOUR) VALUES ({r['TimeKey']}, {r['Hour']}, {r['Minute']}, '{r['TimeString']}', '{r['TimeOfDayBucket']}', {r['IsRushHour']});")
    lines.append("COMMIT;\n")

    # 6. Fact_Taxi_Trips (sample 500 rows for instant testing in SQL Developer / Live SQL)
    lines.append("-- -------------------------------------------------------------")
    lines.append("-- 6. Load FACT_TAXI_TRIPS (Sample 500 Clean Verified Records)")
    lines.append("-- -------------------------------------------------------------")
    df_fact = pd.read_csv(os.path.join(PROCESSED_DIR, "fact_taxi_trips.csv")).head(500)
    for _, r in df_fact.iterrows():
        lines.append(
            f"INSERT INTO FACT_TAXI_TRIPS ("
            f"TRIP_KEY, PICKUP_DATE_KEY, DROPOFF_DATE_KEY, PICKUP_HOUR, "
            f"PICKUP_LOCATION_KEY, DROPOFF_LOCATION_KEY, PAYMENT_TYPE_KEY, RATE_CODE_KEY, "
            f"PASSENGER_COUNT, TRIP_DISTANCE, TRIP_DURATION_MINUTES, TRIP_SPEED_MPH, "
            f"FARE_AMOUNT, EXTRA, MTA_TAX, TIP_AMOUNT, TOLLS_AMOUNT, "
            f"IMPROVEMENT_SURCHARGE, CONGESTION_SURCHARGE, TOTAL_AMOUNT, "
            f"FARE_PER_MILE, FARE_PER_MINUTE, IS_RUSH_HOUR, IS_WEEKEND"
            f") VALUES ("
            f"{int(r['TripKey'])}, {int(r['PickupDateKey'])}, {int(r['DropoffDateKey'])}, {int(r['PickupHour'])}, "
            f"{int(r['PickupLocationKey'])}, {int(r['DropoffLocationKey'])}, {int(r['PaymentTypeKey'])}, {int(r['RateCodeKey'])}, "
            f"{int(r['PassengerCount'])}, {r['TripDistance']:.2f}, {r['TripDurationMinutes']:.2f}, {r['TripSpeedMph']:.2f}, "
            f"{r['FareAmount']:.2f}, {r['Extra']:.2f}, {r['MTATax']:.2f}, {r['TipAmount']:.2f}, {r['TollsAmount']:.2f}, "
            f"{r['ImprovementSurcharge']:.2f}, {r['CongestionSurcharge']:.2f}, {r['TotalAmount']:.2f}, "
            f"{r['FarePerMile']:.2f}, {r['FarePerMinute']:.2f}, {int(r['IsRushHour'])}, {int(r['IsWeekend'])}"
            f");"
        )
    lines.append("COMMIT;\n")

    lines.append("-- Verification Query")
    lines.append("SELECT COUNT(*) AS TOTAL_LOADED_FACT_ROWS FROM FACT_TAXI_TRIPS;")

    with open(OUT_SQL, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[SQL] Generated Oracle SQL load script -> {OUT_SQL}")

    # Generate SQL*Loader Control File for bulk full load
    ctl_content = """LOAD DATA
INFILE 'fact_taxi_trips.csv'
INTO TABLE FACT_TAXI_TRIPS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    TRIP_KEY,
    PICKUP_DATE_KEY,
    DROPOFF_DATE_KEY,
    PICKUP_HOUR,
    PICKUP_LOCATION_KEY,
    DROPOFF_LOCATION_KEY,
    PAYMENT_TYPE_KEY,
    RATE_CODE_KEY,
    PASSENGER_COUNT,
    TRIP_DISTANCE,
    TRIP_DURATION_MINUTES,
    TRIP_SPEED_MPH,
    FARE_AMOUNT,
    EXTRA,
    MTA_TAX,
    TIP_AMOUNT,
    TOLLS_AMOUNT,
    IMPROVEMENT_SURCHARGE,
    CONGESTION_SURCHARGE,
    TOTAL_AMOUNT,
    FARE_PER_MILE,
    FARE_PER_MINUTE,
    IS_RUSH_HOUR,
    IS_WEEKEND
)
"""
    with open(os.path.join(CTL_DIR, "fact_taxi_trips.ctl"), "w", encoding="utf-8") as f:
        f.write(ctl_content)
    print(f"[SQL] Generated SQL*Loader control file -> {os.path.join(CTL_DIR, 'fact_taxi_trips.ctl')}")

if __name__ == "__main__":
    generate()
