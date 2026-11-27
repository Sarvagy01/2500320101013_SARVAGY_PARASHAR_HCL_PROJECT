# Project 18: Star-Schema Data Model & ER Architecture
## Dimensional Architecture for Ride-Hailing and Taxi Analytics

---

### 1. Conceptual & Dimensional Architecture

To optimize analytical performance, support slice-and-dice queries across temporal and geographic attributes, and enable seamless integration with Power BI and Oracle SQL, the data model is structured as an **Enterprise Star Schema**.

```
                   +---------------------+
                   |      DIM_DATE       |
                   |---------------------|
                   | PK  DateKey         |
                   |     FullDate        |
                   |     DayOfWeek       |
                   |     DayName         |
                   |     DayOfMonth      |
                   |     MonthNumber     |
                   |     MonthName       |
                   |     Quarter         |
                   |     Year            |
                   |     IsWeekend       |
                   +----------+----------+
                              |
                              | 1:N (PickupDateKey, DropoffDateKey)
                              |
+---------------------+       |       +---------------------+
|      DIM_TIME       |       |       |    DIM_LOCATION     |
|---------------------|       |       |---------------------|
| PK  TimeKey         |       |       | PK  LocationKey     |
|     Hour            |       |       |     Borough         |
|     Minute          |       |       |     Zone            |
|     TimeString      |       |       |     ServiceZone     |
|     TimeOfDayBucket |       |       +----------+----------+
|     IsRushHour      |       |                  |
+----------+----------+       |                  | 1:N (PickupLoc, DropoffLoc)
           |                  |                  |
           | 1:N (PickupHour) |                  |
           |                  v                  |
   +-------+-------------------------------------+-------+
   |                  FACT_TAXI_TRIPS                    |
   |-----------------------------------------------------|
   | PK  TripKey                                         |
   | FK  PickupDateKey   --------> DIM_DATE.DateKey      |
   | FK  DropoffDateKey  --------> DIM_DATE.DateKey      |
   | FK  PickupHour      --------> DIM_TIME.Hour         |
   | FK  PickupLocationKey  -----> DIM_LOCATION.LocKey   |
   | FK  DropoffLocationKey -----> DIM_LOCATION.LocKey   |
   | FK  PaymentTypeKey  --------> DIM_PAYMENT_TYPE.Key  |
   | FK  RateCodeKey     --------> DIM_RATE_CODE.Key     |
   |     PassengerCount                                  |
   |     TripDistance                                    |
   |     TripDurationMinutes                             |
   |     TripSpeedMph                                    |
   |     FareAmount                                      |
   |     Extra                                           |
   |     MTATax                                          |
   |     TipAmount                                       |
   |     TollsAmount                                     |
   |     ImprovementSurcharge                            |
   |     CongestionSurcharge                             |
   |     TotalAmount                                     |
   |     FarePerMile                                     |
   |     FarePerMinute                                   |
   |     IsRushHour                                      |
   |     IsWeekend                                       |
   +-------+-------------------------------------+-------+
           |                                     |
           | 1:N (PaymentTypeKey)                | 1:N (RateCodeKey)
           v                                     v
+---------------------+               +---------------------+
|  DIM_PAYMENT_TYPE   |               |    DIM_RATE_CODE    |
|---------------------|               |---------------------|
| PK  PaymentTypeKey  |               | PK  RateCodeKey     |
|     PaymentTypeName |               |     RateCodeName    |
+---------------------+               +---------------------+
```

---

### 2. Entity-Relationship (ER) Schema Specifications

#### 2.1 Fact Table: `FACT_TAXI_TRIPS`
Stores atomic trip metrics at the individual completed journey level.
- **Primary Key:** `TripKey` (Unique trip identifier, NUMBER)
- **Foreign Keys:**
  - `PickupDateKey` -> `DIM_DATE.DateKey` (Date trip commenced)
  - `DropoffDateKey` -> `DIM_DATE.DateKey` (Date trip concluded, supporting midnight transitions)
  - `PickupHour` -> `DIM_TIME.Hour` (Hourly partition for congestion analysis)
  - `PickupLocationKey` -> `DIM_LOCATION.LocationKey` (Origin zone)
  - `DropoffLocationKey` -> `DIM_LOCATION.LocationKey` (Destination zone)
  - `PaymentTypeKey` -> `DIM_PAYMENT_TYPE.PaymentTypeKey` (Payment method)
  - `RateCodeKey` -> `DIM_RATE_CODE.RateCodeKey` (Pricing rate structure)
- **Degenerate Dimensions & Flags:**
  - `IsRushHour` (1/0 flag for rapid filtering)
  - `IsWeekend` (1/0 flag for weekend trend slicing)
- **Additive Measures:**
  - `PassengerCount`, `TripDistance`, `TripDurationMinutes`, `TripSpeedMph`, `FareAmount`, `Extra`, `MTATax`, `TipAmount`, `TollsAmount`, `ImprovementSurcharge`, `CongestionSurcharge`, `TotalAmount`.
- **Semi-Additive / Calculated Rates:**
  - `FarePerMile` (`FareAmount / TripDistance`)
  - `FarePerMinute` (`FareAmount / TripDurationMinutes`)

#### 2.2 Dimension 1: `DIM_DATE`
Supports comprehensive calendar drill-downs across Year, Quarter, Month, and Day of Week.
- `DateKey` (NUMBER 8, e.g., 20241015) - PK
- `FullDate` (DATE)
- `DayOfWeek` (NUMBER 1, 0=Monday through 6=Sunday)
- `DayName` (VARCHAR2 10, e.g., 'Tuesday')
- `DayOfMonth` (NUMBER 2, 1-31)
- `MonthNumber` (NUMBER 2, 1-12)
- `MonthName` (VARCHAR2 15, e.g., 'October')
- `Quarter` (NUMBER 1, 1-4)
- `Year` (NUMBER 4, e.g., 2024)
- `IsWeekend` (NUMBER 1, 1 if Saturday/Sunday else 0)

#### 2.3 Dimension 2: `DIM_TIME`
Supports granular intra-day time analysis and rush-hour classifications.
- `TimeKey` (NUMBER 4, e.g., 1730 for 17:30) - PK
- `Hour` (NUMBER 2, 0 to 23)
- `Minute` (NUMBER 2, 0 to 59)
- `TimeString` (VARCHAR2 5, e.g., '17:30')
- `TimeOfDayBucket` (VARCHAR2 40, e.g., 'Evening Rush (16:00-20:00)', 'Morning Rush (06:00-10:00)')
- `IsRushHour` (NUMBER 1, 1 if peak commute time)

#### 2.4 Dimension 3: `DIM_LOCATION` (NYC TLC Zones)
- `LocationKey` (NUMBER, e.g., 132 for JFK Airport) - PK
- `Borough` (VARCHAR2 50, e.g., 'Manhattan', 'Queens', 'Brooklyn')
- `Zone` (VARCHAR2 100, e.g., 'JFK Airport', 'Times Sq/Theatre District')
- `ServiceZone` (VARCHAR2 50, e.g., 'Airports', 'Yellow Zone', 'Boro Zone')

#### 2.5 Dimension 4: `DIM_PAYMENT_TYPE`
- `PaymentTypeKey` (NUMBER, 1 to 6) - PK
- `PaymentTypeName` (VARCHAR2 30, 'Credit card', 'Cash', 'No charge', 'Dispute', 'Unknown', 'Voided trip')

#### 2.6 Dimension 5: `DIM_RATE_CODE`
- `RateCodeKey` (NUMBER, 1 to 6) - PK
- `RateCodeName` (VARCHAR2 50, 'Standard rate', 'JFK', 'Newark', 'Nassau or Westchester', 'Negotiated fare', 'Group ride')

---

### 3. Database Constraints & Indexing Strategy

1. **Foreign Key Integrity:** Enforced with `REFERENCES` constraints on all dimension surrogate keys.
2. **Domain Check Constraints:**
   - `TRIP_DISTANCE > 0`
   - `TRIP_DURATION_MINUTES > 0`
   - `FARE_AMOUNT BETWEEN 2.50 AND 500.00`
   - `TOTAL_AMOUNT > 0`
   - `TRIP_SPEED_MPH <= 100.0`
3. **B-Tree Indexes for High-Velocity Queries:**
   - `IDX_FACT_PICKUP_HOUR` on `FACT_TAXI_TRIPS (PICKUP_HOUR)`
   - `IDX_FACT_PICKUP_DATE` on `FACT_TAXI_TRIPS (PICKUP_DATE_KEY)`
   - `IDX_FACT_OD_PAIR` on `FACT_TAXI_TRIPS (PICKUP_LOCATION_KEY, DROPOFF_LOCATION_KEY)`
   - `IDX_FACT_RUSH_HOUR` on `FACT_TAXI_TRIPS (IS_RUSH_HOUR, PICKUP_HOUR)`
