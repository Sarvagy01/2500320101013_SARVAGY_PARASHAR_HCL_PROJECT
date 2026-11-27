# Power BI DAX Measures & Data Model Blueprint
## Project 18: Ride-Hailing or Taxi Trip Analysis

---

### 1. Data Model Relationships Setup in Power BI

When importing the Star Schema CSV files from `data/processed/`, configure the following one-to-many (`1:*`), single cross-filter direction relationships:

| From Table (Dimension) | From Column (PK) | To Table (Fact) | To Column (FK) | Cardinality | Active |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Dim_Date** | `DateKey` | **Fact_Taxi_Trips** | `PickupDateKey` | 1 to Many (1:*) | **Yes** (Primary) |
| **Dim_Date** | `DateKey` | **Fact_Taxi_Trips** | `DropoffDateKey` | 1 to Many (1:*) | No (Inactive) |
| **Dim_Time** | `Hour` (or `TimeKey`)| **Fact_Taxi_Trips** | `PickupHour` | 1 to Many (1:*) | **Yes** |
| **Dim_Location** | `LocationKey` | **Fact_Taxi_Trips** | `PickupLocationKey` | 1 to Many (1:*) | **Yes** (Primary) |
| **Dim_Location** | `LocationKey` | **Fact_Taxi_Trips** | `DropoffLocationKey` | 1 to Many (1:*) | No (Inactive) |
| **Dim_Payment_Type** | `PaymentTypeKey` | **Fact_Taxi_Trips** | `PaymentTypeKey` | 1 to Many (1:*) | **Yes** |
| **Dim_Rate_Code** | `RateCodeKey` | **Fact_Taxi_Trips** | `RateCodeKey` | 1 to Many (1:*) | **Yes** |

---

### 2. Comprehensive DAX Measures Repository

Create a dedicated calculation table named `_Measures` and insert the following production-grade DAX measures:

#### 2.1 Core Volume & Revenue Measures
```dax
-- 1. Total Completed Trips
Total Trips = 
COUNTROWS('Fact_Taxi_Trips')

-- 2. Total Gross Revenue
Total Revenue = 
SUM('Fact_Taxi_Trips'[TotalAmount])

-- 3. Total Base Fare
Total Base Fare = 
SUM('Fact_Taxi_Trips'[FareAmount])

-- 4. Average Base Fare per Trip
Avg Base Fare = 
AVERAGE('Fact_Taxi_Trips'[FareAmount])

-- 5. Total Distance Traveled (Miles)
Total Distance Miles = 
SUM('Fact_Taxi_Trips'[TripDistance])

-- 6. Average Trip Distance (Miles)
Avg Trip Distance = 
AVERAGE('Fact_Taxi_Trips'[TripDistance])

-- 7. Average Trip Duration (Minutes)
Avg Trip Duration Mins = 
AVERAGE('Fact_Taxi_Trips'[TripDurationMinutes])

-- 8. Average Vehicular Velocity (mph)
Avg Trip Speed MPH = 
AVERAGE('Fact_Taxi_Trips'[TripSpeedMph])
```

#### 2.2 Temporal & Rush-Hour Segment Measures
```dax
-- 9. Rush Hour Trips (Weekday 07-09, 16-19)
Rush Hour Trips = 
CALCULATE(
    [Total Trips],
    'Fact_Taxi_Trips'[IsRushHour] = 1
)

-- 10. Rush Hour Trip Percentage
Rush Hour Trip Pct = 
DIVIDE([Rush Hour Trips], [Total Trips], 0)

-- 11. Weekend Trips Count
Weekend Trips = 
CALCULATE(
    [Total Trips],
    'Fact_Taxi_Trips'[IsWeekend] = 1
)

-- 12. Weekend Trip Percentage
Weekend Trip Pct = 
DIVIDE([Weekend Trips], [Total Trips], 0)
```

#### 2.3 Unit Economics & Tipping Measures
```dax
-- 13. Total Tips Collected
Total Tips = 
SUM('Fact_Taxi_Trips'[TipAmount])

-- 14. Average Tip per Trip
Avg Tip Amount = 
AVERAGE('Fact_Taxi_Trips'[TipAmount])

-- 15. Average Tip Percentage of Fare
Tip Percentage = 
DIVIDE([Total Tips], [Total Base Fare], 0)

-- 16. Effective Revenue per Mile
Revenue Per Mile = 
DIVIDE([Total Base Fare], [Total Distance Miles], 0)

-- 17. Effective Revenue per Minute
Revenue Per Minute = 
DIVIDE([Total Base Fare], SUM('Fact_Taxi_Trips'[TripDurationMinutes]), 0)

-- 18. Airport Corridor Trip Share
Airport Trips = 
CALCULATE(
    [Total Trips],
    'Fact_Taxi_Trips'[RateCodeKey] = 2 || 
    'Fact_Taxi_Trips'[PickupLocationKey] IN {132, 138} || 
    'Fact_Taxi_Trips'[DropoffLocationKey] IN {132, 138}
)
```

---

### 3. Step-by-Step Power BI Desktop Build Instructions

1. **Launch Power BI Desktop** -> Click **Get Data** -> Select **Text/CSV**.
2. Navigate to `<Project Directory>\data\processed\` and load:
   - `fact_taxi_trips.csv`
   - `dim_date.csv`
   - `dim_location.csv`
   - `dim_time.csv`
   - `dim_payment_type.csv`
   - `dim_rate_code.csv`
   *(Or alternatively load the pre-flattened file `powerbi/exports/pbi_taxi_trips_enriched.csv` for 1-click exploration).*
3. In **Model View**, verify that relationships match Section 1 above.
4. Click **New Table** -> Name it `_Measures = ROW("Setup", 1)` -> Paste the DAX measures from Section 2.
5. Create the visual report pages as specified in `powerbi/powerbi_dashboard_spec.md`.
