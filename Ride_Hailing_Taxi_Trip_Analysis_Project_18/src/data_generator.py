"""
data_generator.py
=================
Generates realistic NYC Taxi / Ride-Hailing trip datasets adhering to official
NYC TLC (Taxi and Limousine Commission) standards.

Crucially introduces controlled real-world edge cases to rigorously test the
cleaning and validation pipeline:
  - Zero-distance trips
  - Impossible fares (negative values, extreme outliers)
  - Midnight trips crossing date/hour boundaries
  - Inverted timestamps (dropoff before pickup)
  - Missing/null attributes
  - Unrealistic speeds (>100 mph)
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Fix seed for reproducible industry testing & reconciliation
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")

# Sample major NYC Taxi Zones (LocationID, Borough, Zone, ServiceZone)
POPULAR_ZONES = [
    (132, "Queens", "JFK Airport", "Airports"),
    (138, "Queens", "LaGuardia Airport", "Airports"),
    (161, "Manhattan", "Midtown Center", "Yellow Zone"),
    (230, "Manhattan", "Times Sq/Theatre District", "Yellow Zone"),
    (237, "Manhattan", "Upper East Side South", "Yellow Zone"),
    (236, "Manhattan", "Upper East Side North", "Yellow Zone"),
    (142, "Manhattan", "Lincoln Square East", "Yellow Zone"),
    (186, "Manhattan", "Penn Station/Madison Sq West", "Yellow Zone"),
    (234, "Manhattan", "Union Sq", "Yellow Zone"),
    (79,  "Manhattan", "East Village", "Yellow Zone"),
    (87,  "Manhattan", "Financial District North", "Yellow Zone"),
    (88,  "Manhattan", "Financial District South", "Yellow Zone"),
    (148, "Manhattan", "Lower East Side", "Yellow Zone"),
    (48,  "Manhattan", "Clinton East", "Yellow Zone"),
    (68,  "Manhattan", "East Chelsea", "Yellow Zone"),
    (249, "Manhattan", "West Village", "Yellow Zone"),
    (61,  "Brooklyn", "Crown Heights North", "Boro Zone"),
    (255, "Brooklyn", "Williamsburg (North Side)", "Boro Zone"),
    (33,  "Brooklyn", "Brooklyn Heights", "Boro Zone"),
    (7,   "Queens", "Astoria", "Boro Zone"),
    (43,  "Manhattan", "Central Park", "Yellow Zone"),
    (264, "Unknown", "NV", "Unknown"),
    (265, "Unknown", "NA", "Unknown")
]

def generate_zone_lookup():
    """Generates the taxi zone lookup dimension table."""
    df_zones = pd.DataFrame(POPULAR_ZONES, columns=["LocationID", "Borough", "Zone", "service_zone"])
    out_path = os.path.join(OUTPUT_DIR, "taxi_zone_lookup.csv")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df_zones.to_csv(out_path, index=False)
    print(f"[INFO] Generated Taxi Zone Lookup ({len(df_zones)} zones) -> {out_path}")
    return df_zones

def generate_taxi_trips(num_records=25000):
    """
    Generates a realistic taxi trip dataset with injected edge cases.
    Date range: October 1, 2024 - October 31, 2024 (1 full month of data).
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    start_date = datetime(2024, 10, 1, 0, 0, 0)
    end_date = datetime(2024, 10, 31, 23, 59, 59)
    total_seconds = int((end_date - start_date).total_seconds())

    records = []
    
    # Probabilities of realistic peak patterns
    # Peak hours: 07:00-09:59 (Morning Rush), 16:00-19:59 (Evening Rush)
    zone_ids = [z[0] for z in POPULAR_ZONES if z[1] != "Unknown"]
    airport_ids = [132, 138]
    midtown_ids = [161, 230, 186, 237, 236]

    print(f"[INFO] Generating {num_records} raw taxi trip records with edge cases...")

    for i in range(1, num_records + 1):
        # 1. Random timestamp distributed across the month
        offset_sec = random.randint(0, total_seconds)
        pickup_dt = start_date + timedelta(seconds=offset_sec)
        
        # Bias towards rush hour on weekdays (simulate realistic taxi patterns)
        is_weekday = pickup_dt.weekday() < 5
        hour = pickup_dt.hour
        
        # Determine trip distance and duration
        # Typical NYC taxi trip: 1.5 - 4.5 miles, 8 - 25 minutes
        # Airport trips: 12 - 18 miles, 35 - 70 minutes
        is_airport_trip = random.random() < 0.12
        if is_airport_trip:
            puloc = random.choice(airport_ids) if random.random() < 0.5 else random.choice(midtown_ids)
            doloc = random.choice(midtown_ids) if puloc in airport_ids else random.choice(airport_ids)
            distance = round(np.random.normal(14.5, 3.0), 2)
            duration_minutes = random.uniform(35, 65)
            rate_code = 2  # JFK flat rate or standard
        else:
            puloc = random.choice(zone_ids)
            doloc = random.choice(zone_ids)
            distance = round(max(0.3, np.random.exponential(2.2)), 2)
            # Duration based on distance and city speed (avg 10-15 mph in city)
            avg_speed_mph = random.uniform(8.0, 18.0)
            duration_minutes = (distance / avg_speed_mph) * 60 + random.uniform(1.0, 5.0)
            rate_code = 1  # Standard rate

        duration_minutes = max(2.0, duration_minutes)
        dropoff_dt = pickup_dt + timedelta(minutes=duration_minutes)

        # Base fare calculation (NYC TLC rate formula approx: $3.00 base + $2.50 per mile + time)
        base_fare = 3.00 + (distance * 2.50) + (duration_minutes * 0.50)
        
        # Extra charges (overnight $1.00 8pm-6am, rush hour $2.50 4pm-8pm on weekdays)
        extra = 0.0
        if is_weekday and 16 <= hour < 20:
            extra = 2.50
        elif hour >= 20 or hour < 6:
            extra = 1.00
            
        mta_tax = 0.50
        improvement_surcharge = 0.30
        congestion_surcharge = 2.50 if (puloc in midtown_ids or doloc in midtown_ids) else 0.0
        tolls_amount = 6.94 if is_airport_trip and random.random() < 0.7 else 0.0
        
        payment_type = 1 if random.random() < 0.75 else 2  # 75% credit card, 25% cash
        tip_amount = round(base_fare * random.choice([0.15, 0.20, 0.25]), 2) if payment_type == 1 else 0.0
        fare_amount = round(base_fare, 2)
        total_amount = round(fare_amount + extra + mta_tax + tip_amount + tolls_amount + improvement_surcharge + congestion_surcharge, 2)
        
        passenger_count = random.choices([1, 2, 3, 4, 5, 6], weights=[0.68, 0.15, 0.06, 0.04, 0.05, 0.02])[0]
        vendor_id = random.choice([1, 2])
        store_and_fwd = 'Y' if random.random() < 0.02 else 'N'

        # =========================================================================
        # INJECT REQUIRED KEY TEST CASES (approx 3% of the dataset)
        # =========================================================================
        edge_case_type = "NORMAL"

        # Edge Case 1: Zero-distance trips (approx 100 trips)
        if i % 250 == 0:
            edge_case_type = "ZERO_DISTANCE"
            distance = 0.0
            # Some with small fee, some with zero
            fare_amount = random.choice([0.0, 3.00, 5.00])
            total_amount = fare_amount

        # Edge Case 2: Impossible / Negative fares (approx 60 trips)
        elif i % 400 == 0:
            edge_case_type = "IMPOSSIBLE_NEGATIVE_FARE"
            fare_amount = -abs(round(random.uniform(5.0, 45.0), 2))
            total_amount = fare_amount

        # Edge Case 3: Impossible Extreme Outlier Fares (approx 40 trips)
        elif i % 650 == 0:
            edge_case_type = "IMPOSSIBLE_OUTLIER_FARE"
            fare_amount = random.choice([9999.00, 4500.00, 15000.00, 850.00])
            total_amount = fare_amount + 50.0

        # Edge Case 4: Midnight trips crossing 00:00 boundary (approx 300 trips)
        elif i % 80 == 0:
            edge_case_type = "MIDNIGHT_BOUNDARY_TRIP"
            # Start at 23:45 - 23:58 on day D, end at 00:15 - 00:35 on day D+1
            midnight_day = random.randint(1, 30)
            pickup_dt = datetime(2024, 10, midnight_day, 23, random.randint(40, 58), random.randint(0, 59))
            dur = random.uniform(20.0, 45.0)
            dropoff_dt = pickup_dt + timedelta(minutes=dur)
            distance = round(random.uniform(3.0, 10.0), 2)
            fare_amount = round(3.00 + (distance * 2.50) + (dur * 0.50), 2)
            total_amount = round(fare_amount + 1.0 + 0.50 + 0.30, 2)

        # Edge Case 5: Impossible inverted timestamps (dropoff before pickup)
        elif i % 700 == 0:
            edge_case_type = "INVERTED_TIMESTAMPS"
            dropoff_dt = pickup_dt - timedelta(minutes=random.uniform(10.0, 30.0))

        # Edge Case 6: Impossible speed (> 120 mph)
        elif i % 900 == 0:
            edge_case_type = "IMPOSSIBLE_SPEED"
            distance = 55.0  # 55 miles in 5 minutes!
            duration_minutes = 4.0
            dropoff_dt = pickup_dt + timedelta(minutes=duration_minutes)

        # Edge Case 7: Missing / Null passenger counts or locations
        elif i % 850 == 0:
            edge_case_type = "NULL_VALUES"
            passenger_count = np.nan

        records.append({
            "VendorID": vendor_id,
            "tpep_pickup_datetime": pickup_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "tpep_dropoff_datetime": dropoff_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "passenger_count": passenger_count,
            "trip_distance": distance,
            "RatecodeID": rate_code,
            "store_and_fwd_flag": store_and_fwd,
            "PULocationID": puloc,
            "DOLocationID": doloc,
            "payment_type": payment_type,
            "fare_amount": fare_amount,
            "extra": extra,
            "mta_tax": mta_tax,
            "tip_amount": tip_amount,
            "tolls_amount": tolls_amount,
            "improvement_surcharge": improvement_surcharge,
            "total_amount": total_amount,
            "congestion_surcharge": congestion_surcharge,
            "test_case_label": edge_case_type
        })

    df = pd.DataFrame(records)
    out_csv = os.path.join(OUTPUT_DIR, "taxi_trips_raw.csv")
    df.to_csv(out_csv, index=False)
    print(f"[SUCCESS] Generated {len(df)} raw taxi trip records -> {out_csv}")
    print(f"[SUMMARY] Injected Test Case Breakdown:\n{df['test_case_label'].value_counts()}")
    return df

if __name__ == "__main__":
    generate_zone_lookup()
    generate_taxi_trips(num_records=25000)
