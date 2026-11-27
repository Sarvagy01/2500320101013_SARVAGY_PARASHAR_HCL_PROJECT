"""
etl_clean.py
============
Production-grade Python ETL script for cleaning, validating, and engineering
features from raw Taxi Trip / Ride-Hailing data.

Performs:
  1. Timestamp validation & Midnight trip handling
  2. Zero-distance trip detection & filtration
  3. Impossible fare detection (negative, zero, statistical outliers)
  4. Speed anomaly detection (>100 mph)
  5. Imputation of null values
  6. Datetime and trip feature engineering (duration, speed, peak hours, buckets)
  7. Export of cleaned dataset and Star Schema dimension & fact tables
  8. Generation of data quality metrics for reconciliation
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime

# Local imports
sys.path.append(os.path.dirname(__file__))
from utils import get_time_bucket, is_rush_hour, PAYMENT_TYPE_MAP, RATE_CODE_MAP

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "taxi_trips_raw.csv")
ZONE_LOOKUP_PATH = os.path.join(BASE_DIR, "data", "raw", "taxi_zone_lookup.csv")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

def run_etl():
    print("[ETL] Starting Data Extraction and Cleaning Pipeline...")
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

    # 1. Load Raw Data
    df_raw = pd.read_csv(RAW_DATA_PATH)
    total_raw_rows = len(df_raw)
    print(f"[ETL] Loaded {total_raw_rows:,} raw records.")

    audit_log = []

    # 2. Parse Datetimes
    df = df_raw.copy()
    df['tpep_pickup_datetime'] = pd.to_datetime(df['tpep_pickup_datetime'])
    df['tpep_dropoff_datetime'] = pd.to_datetime(df['tpep_dropoff_datetime'])

    # 3. Handle Missing Values / Nulls
    null_passengers = df['passenger_count'].isna().sum()
    df['passenger_count'] = df['passenger_count'].fillna(1).astype(int)
    audit_log.append({
        "rule_id": "IMPUTE_01",
        "rule_description": "Imputed missing passenger_count with default (1)",
        "rows_affected": int(null_passengers),
        "action": "IMPUTED"
    })

    # 4. Filter 1: Inverted Timestamps & Duration Outliers
    df['trip_duration_minutes'] = (df['tpep_dropoff_datetime'] - df['tpep_pickup_datetime']).dt.total_seconds() / 60.0
    
    invalid_duration_mask = (df['trip_duration_minutes'] <= 0.5) | (df['trip_duration_minutes'] > 1440)
    invalid_duration_count = invalid_duration_mask.sum()
    audit_log.append({
        "rule_id": "CLEAN_01",
        "rule_description": "Removed inverted timestamps or duration <= 0.5 min or > 24 hrs",
        "rows_affected": int(invalid_duration_count),
        "action": "REMOVED"
    })
    df = df[~invalid_duration_mask].copy()

    # 5. Filter 2: Zero-Distance Trips
    zero_dist_mask = df['trip_distance'] <= 0.0
    zero_dist_count = zero_dist_mask.sum()
    audit_log.append({
        "rule_id": "CLEAN_02",
        "rule_description": "Removed zero or negative trip distance (<= 0.0 miles)",
        "rows_affected": int(zero_dist_count),
        "action": "REMOVED"
    })
    df = df[~zero_dist_mask].copy()

    # 6. Filter 3: Impossible / Negative Fares
    negative_fare_mask = (df['fare_amount'] <= 0.0) | (df['total_amount'] <= 0.0)
    negative_fare_count = negative_fare_mask.sum()
    audit_log.append({
        "rule_id": "CLEAN_03",
        "rule_description": "Removed negative or zero fare/total amounts (<= $0.00)",
        "rows_affected": int(negative_fare_count),
        "action": "REMOVED"
    })
    df = df[~negative_fare_mask].copy()

    # 7. Filter 4: Fare Outliers (Domain & Statistical Thresholds)
    # Minimum valid base fare is $2.50. Max realistic single trip fare is $350.00.
    fare_outlier_mask = (df['fare_amount'] < 2.50) | (df['fare_amount'] > 350.00)
    fare_outlier_count = fare_outlier_mask.sum()
    audit_log.append({
        "rule_id": "CLEAN_04",
        "rule_description": "Removed fare outliers (< $2.50 or > $350.00)",
        "rows_affected": int(fare_outlier_count),
        "action": "REMOVED"
    })
    df = df[~fare_outlier_mask].copy()

    # 8. Filter 5: Impossible Speed Outliers
    df['trip_speed_mph'] = df['trip_distance'] / (df['trip_duration_minutes'] / 60.0)
    speed_outlier_mask = df['trip_speed_mph'] > 100.0
    speed_outlier_count = speed_outlier_mask.sum()
    audit_log.append({
        "rule_id": "CLEAN_05",
        "rule_description": "Removed impossible speed records (> 100 mph)",
        "rows_affected": int(speed_outlier_count),
        "action": "REMOVED"
    })
    df = df[~speed_outlier_mask].copy()

    # 9. Verify Midnight Trips Preservation
    # Ensure midnight boundary trips (pickup date != dropoff date) are retained and handled accurately
    midnight_trips = df[df['tpep_pickup_datetime'].dt.date != df['tpep_dropoff_datetime'].dt.date]
    print(f"[ETL] Verified {len(midnight_trips):,} valid midnight boundary trips preserved.")

    # 10. Feature Engineering
    df['trip_id'] = np.arange(100001, 100001 + len(df))
    df['pickup_date'] = df['tpep_pickup_datetime'].dt.date
    df['pickup_time'] = df['tpep_pickup_datetime'].dt.time
    df['pickup_hour'] = df['tpep_pickup_datetime'].dt.hour
    df['pickup_day_of_week'] = df['tpep_pickup_datetime'].dt.day_of_week  # 0=Monday, 6=Sunday
    df['pickup_day_name'] = df['tpep_pickup_datetime'].dt.day_name()
    df['is_weekend'] = (df['pickup_day_of_week'] >= 5).astype(int)
    df['is_rush_hour'] = df['tpep_pickup_datetime'].apply(is_rush_hour)
    df['time_of_day_bucket'] = df['pickup_hour'].apply(get_time_bucket)

    df['dropoff_date'] = df['tpep_dropoff_datetime'].dt.date
    df['dropoff_hour'] = df['tpep_dropoff_datetime'].dt.hour

    # Derived Rate Metrics
    df['fare_per_mile'] = (df['fare_amount'] / df['trip_distance']).round(2)
    df['fare_per_minute'] = (df['fare_amount'] / df['trip_duration_minutes']).round(2)
    df['trip_duration_minutes'] = df['trip_duration_minutes'].round(2)
    df['trip_speed_mph'] = df['trip_speed_mph'].round(2)

    # Date Keys for Star Schema
    df['pickup_date_key'] = df['tpep_pickup_datetime'].dt.strftime('%Y%m%d').astype(int)
    df['dropoff_date_key'] = df['tpep_dropoff_datetime'].dt.strftime('%Y%m%d').astype(int)

    # 11. Save Cleaned Flat Dataset
    clean_csv_path = os.path.join(PROCESSED_DIR, "taxi_trips_cleaned.csv")
    df.to_csv(clean_csv_path, index=False)
    print(f"[ETL] Saved cleaned dataset ({len(df):,} rows) -> {clean_csv_path}")

    # 12. Generate Star Schema Dimensions & Fact Table
    # -------------------------------------------------------------
    # Dim_Date
    all_dates = pd.date_range(start='2024-10-01', end='2024-11-02', freq='D')
    dim_date = pd.DataFrame({
        "DateKey": all_dates.strftime('%Y%m%d').astype(int),
        "FullDate": all_dates.strftime('%Y-%m-%d'),
        "DayOfWeek": all_dates.day_of_week,
        "DayName": all_dates.day_name(),
        "DayOfMonth": all_dates.day,
        "MonthNumber": all_dates.month,
        "MonthName": all_dates.strftime('%B'),
        "Quarter": all_dates.quarter,
        "Year": all_dates.year,
        "IsWeekend": (all_dates.day_of_week >= 5).astype(int)
    })
    dim_date.to_csv(os.path.join(PROCESSED_DIR, "dim_date.csv"), index=False)

    # Dim_Time
    dim_time_rows = []
    for h in range(24):
        for m in range(0, 60):
            time_key = h * 100 + m
            bucket = get_time_bucket(h)
            rush = 1 if ((7 <= h <= 9) or (16 <= h <= 19)) else 0
            dim_time_rows.append({
                "TimeKey": time_key,
                "Hour": h,
                "Minute": m,
                "TimeString": f"{h:02d}:{m:02d}",
                "TimeOfDayBucket": bucket,
                "IsRushHour": rush
            })
    dim_time = pd.DataFrame(dim_time_rows)
    dim_time.to_csv(os.path.join(PROCESSED_DIR, "dim_time.csv"), index=False)

    # Dim_Location (Load Zone Lookup)
    df_zones = pd.read_csv(ZONE_LOOKUP_PATH)
    dim_location = df_zones.rename(columns={
        "LocationID": "LocationKey",
        "service_zone": "ServiceZone"
    })
    dim_location.to_csv(os.path.join(PROCESSED_DIR, "dim_location.csv"), index=False)

    # Dim_Payment_Type
    dim_payment = pd.DataFrame([
        {"PaymentTypeKey": k, "PaymentTypeName": v} for k, v in PAYMENT_TYPE_MAP.items()
    ])
    dim_payment.to_csv(os.path.join(PROCESSED_DIR, "dim_payment_type.csv"), index=False)

    # Dim_Rate_Code
    dim_rate = pd.DataFrame([
        {"RateCodeKey": k, "RateCodeName": v} for k, v in RATE_CODE_MAP.items()
    ])
    dim_rate.to_csv(os.path.join(PROCESSED_DIR, "dim_rate_code.csv"), index=False)

    # Fact_Taxi_Trips
    fact_trips = df[[
        "trip_id", "pickup_date_key", "dropoff_date_key", "pickup_hour",
        "PULocationID", "DOLocationID", "payment_type", "RatecodeID",
        "passenger_count", "trip_distance", "trip_duration_minutes",
        "trip_speed_mph", "fare_amount", "extra", "mta_tax",
        "tip_amount", "tolls_amount", "improvement_surcharge",
        "congestion_surcharge", "total_amount", "fare_per_mile",
        "fare_per_minute", "is_rush_hour", "is_weekend"
    ]].rename(columns={
        "trip_id": "TripKey",
        "pickup_date_key": "PickupDateKey",
        "dropoff_date_key": "DropoffDateKey",
        "pickup_hour": "PickupHour",
        "PULocationID": "PickupLocationKey",
        "DOLocationID": "DropoffLocationKey",
        "payment_type": "PaymentTypeKey",
        "RatecodeID": "RateCodeKey",
        "passenger_count": "PassengerCount",
        "trip_distance": "TripDistance",
        "trip_duration_minutes": "TripDurationMinutes",
        "trip_speed_mph": "TripSpeedMph",
        "fare_amount": "FareAmount",
        "extra": "Extra",
        "mta_tax": "MTATax",
        "tip_amount": "TipAmount",
        "tolls_amount": "TollsAmount",
        "improvement_surcharge": "ImprovementSurcharge",
        "congestion_surcharge": "CongestionSurcharge",
        "total_amount": "TotalAmount",
        "fare_per_mile": "FarePerMile",
        "fare_per_minute": "FarePerMinute",
        "is_rush_hour": "IsRushHour",
        "is_weekend": "IsWeekend"
    })
    fact_trips.to_csv(os.path.join(PROCESSED_DIR, "fact_taxi_trips.csv"), index=False)

    # Also save a sample for Oracle SQL script direct insertion
    oracle_sample = fact_trips.head(1000)
    oracle_sample.to_csv(os.path.join(PROCESSED_DIR, "oracle_fact_sample_1000.csv"), index=False)

    # 13. Save Cleaning Audit Report
    df_audit = pd.DataFrame(audit_log)
    audit_csv_path = os.path.join(REPORTS_DIR, "data_cleaning_audit.csv")
    df_audit.to_csv(audit_csv_path, index=False)
    print(f"[ETL] Cleaning Audit Log saved -> {audit_csv_path}")

    # 14. Verification Summary
    total_removed = total_raw_rows - len(df)
    print(f"\n==================== ETL SUMMARY ====================")
    print(f"Total Raw Rows Ingested:    {total_raw_rows:,}")
    print(f"Total Anomalous Rows Filtered: {total_removed:,} ({(total_removed/total_raw_rows)*100:.2f}%)")
    print(f"Total Cleaned Rows Produced:  {len(df):,}")
    print(f"Clean Data Retention Rate:    {(len(df)/total_raw_rows)*100:.2f}%")
    print(f"=====================================================\n")

    return df

if __name__ == "__main__":
    run_etl()
