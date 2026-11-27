"""
test_cleaning_and_features.py
=============================
Industry-grade test suite covering key test cases specified in Project 18:
  - Zero-distance trips
  - Impossible fares (negative, zero, extreme outliers)
  - Midnight trips (boundary transition, date difference)
  - Rush hour datetime feature engineering
  - Speed anomaly detection
  - Referential integrity across Star Schema tables
  - Reconciliation of counts and revenue totals
"""

import os
import sys
import pytest
import pandas as pd
from datetime import datetime

# Local package setup
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from utils import get_time_bucket, is_rush_hour

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

@pytest.fixture(scope="module")
def cleaned_df():
    path = os.path.join(PROCESSED_DIR, "taxi_trips_cleaned.csv")
    assert os.path.exists(path), f"Cleaned file does not exist: {path}"
    return pd.read_csv(path)

@pytest.fixture(scope="module")
def star_schema_dfs():
    dim_date = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_date.csv"))
    dim_time = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_time.csv"))
    dim_loc = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_location.csv"))
    dim_pmt = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_payment_type.csv"))
    dim_rate = pd.read_csv(os.path.join(PROCESSED_DIR, "dim_rate_code.csv"))
    fact = pd.read_csv(os.path.join(PROCESSED_DIR, "fact_taxi_trips.csv"))
    return {
        "dim_date": dim_date,
        "dim_time": dim_time,
        "dim_loc": dim_loc,
        "dim_pmt": dim_pmt,
        "dim_rate": dim_rate,
        "fact": fact
    }

# -----------------------------------------------------------------------------
# Test Case 1: Zero-distance trips removed
# -----------------------------------------------------------------------------
def test_no_zero_distance_trips(cleaned_df):
    zero_dist = cleaned_df[cleaned_df['trip_distance'] <= 0]
    assert len(zero_dist) == 0, f"Found {len(zero_dist)} zero-distance trips in cleaned data!"

# -----------------------------------------------------------------------------
# Test Case 2: Impossible / Negative fares removed
# -----------------------------------------------------------------------------
def test_no_negative_or_impossible_fares(cleaned_df):
    invalid_fares = cleaned_df[(cleaned_df['fare_amount'] < 2.50) | (cleaned_df['fare_amount'] > 350.00)]
    assert len(invalid_fares) == 0, f"Found {len(invalid_fares)} impossible fare records!"

# -----------------------------------------------------------------------------
# Test Case 3: Midnight trips handled and preserved correctly
# -----------------------------------------------------------------------------
def test_midnight_trips_preserved(cleaned_df):
    pickup_dates = pd.to_datetime(cleaned_df['tpep_pickup_datetime']).dt.date
    dropoff_dates = pd.to_datetime(cleaned_df['tpep_dropoff_datetime']).dt.date
    midnight_boundary_trips = cleaned_df[pickup_dates != dropoff_dates]
    
    # Assert midnight boundary trips exist and duration is positive
    assert len(midnight_boundary_trips) > 0, "No midnight boundary trips found!"
    assert (midnight_boundary_trips['trip_duration_minutes'] > 0).all(), "Invalid midnight duration found!"

# -----------------------------------------------------------------------------
# Test Case 4: Inverted timestamps removed
# -----------------------------------------------------------------------------
def test_no_inverted_timestamps(cleaned_df):
    pickups = pd.to_datetime(cleaned_df['tpep_pickup_datetime'])
    dropoffs = pd.to_datetime(cleaned_df['tpep_dropoff_datetime'])
    inverted = cleaned_df[dropoffs <= pickups]
    assert len(inverted) == 0, f"Found {len(inverted)} inverted timestamp records!"

# -----------------------------------------------------------------------------
# Test Case 5: Speed outliers removed (> 100 mph)
# -----------------------------------------------------------------------------
def test_speed_limit_enforced(cleaned_df):
    excessive_speed = cleaned_df[cleaned_df['trip_speed_mph'] > 100.0]
    assert len(excessive_speed) == 0, f"Found {len(excessive_speed)} trips exceeding 100 mph!"

# -----------------------------------------------------------------------------
# Test Case 6: Rush hour classification logic
# -----------------------------------------------------------------------------
def test_rush_hour_logic():
    # Tuesday at 08:30 (Morning Rush) -> 1
    dt_morning_rush = datetime(2024, 10, 8, 8, 30, 0)
    assert is_rush_hour(dt_morning_rush) == 1

    # Friday at 17:45 (Evening Rush) -> 1
    dt_evening_rush = datetime(2024, 10, 11, 17, 45, 0)
    assert is_rush_hour(dt_evening_rush) == 1

    # Wednesday at 13:00 (Midday Off-Peak) -> 0
    dt_midday = datetime(2024, 10, 9, 13, 0, 0)
    assert is_rush_hour(dt_midday) == 0

    # Saturday at 18:00 (Weekend - Not weekday rush hour) -> 0
    dt_weekend = datetime(2024, 10, 12, 18, 0, 0)
    assert is_rush_hour(dt_weekend) == 0

# -----------------------------------------------------------------------------
# Test Case 7: Time-of-day bucket mapping
# -----------------------------------------------------------------------------
def test_time_buckets():
    assert "Morning Rush" in get_time_bucket(8)
    assert "Midday" in get_time_bucket(12)
    assert "Evening Rush" in get_time_bucket(18)
    assert "Night" in get_time_bucket(21)
    assert "Late Night" in get_time_bucket(3)

# -----------------------------------------------------------------------------
# Test Case 8: Star Schema referential integrity
# -----------------------------------------------------------------------------
def test_star_schema_referential_integrity(star_schema_dfs):
    fact = star_schema_dfs["fact"]
    dim_date = star_schema_dfs["dim_date"]
    dim_loc = star_schema_dfs["dim_loc"]
    dim_pmt = star_schema_dfs["dim_pmt"]
    dim_rate = star_schema_dfs["dim_rate"]

    # Date FKs
    valid_dates = set(dim_date["DateKey"])
    assert fact["PickupDateKey"].isin(valid_dates).all(), "Orphan PickupDateKey found!"
    assert fact["DropoffDateKey"].isin(valid_dates).all(), "Orphan DropoffDateKey found!"

    # Location FKs
    valid_locs = set(dim_loc["LocationKey"])
    assert fact["PickupLocationKey"].isin(valid_locs).all(), "Orphan PickupLocationKey found!"
    assert fact["DropoffLocationKey"].isin(valid_locs).all(), "Orphan DropoffLocationKey found!"

    # Payment & Rate Code FKs
    valid_pmt = set(dim_pmt["PaymentTypeKey"])
    assert fact["PaymentTypeKey"].isin(valid_pmt).all(), "Orphan PaymentTypeKey found!"

    valid_rates = set(dim_rate["RateCodeKey"])
    assert fact["RateCodeKey"].isin(valid_rates).all(), "Orphan RateCodeKey found!"

# -----------------------------------------------------------------------------
# Test Case 9: Reconciliation of counts and revenue
# -----------------------------------------------------------------------------
def test_reconciliation_totals(cleaned_df, star_schema_dfs):
    fact = star_schema_dfs["fact"]
    
    # 1. Exact row count match
    assert len(cleaned_df) == len(fact), f"Row count mismatch: {len(cleaned_df)} vs {len(fact)}"

    # 2. Total revenue matches within 0.01%
    clean_rev = cleaned_df['total_amount'].sum()
    fact_rev = fact['TotalAmount'].sum()
    pct_diff = abs(clean_rev - fact_rev) / clean_rev * 100.0
    assert pct_diff < 0.01, f"Revenue discrepancy: {pct_diff:.4f}%"

    # 3. Total distance matches within 0.01%
    clean_dist = cleaned_df['trip_distance'].sum()
    fact_dist = fact['TripDistance'].sum()
    dist_diff = abs(clean_dist - fact_dist) / clean_dist * 100.0
    assert dist_diff < 0.01, f"Distance discrepancy: {dist_diff:.4f}%"
