# Power BI Dashboard Specification & Visual Layout Guide
## Project 18: Ride-Hailing or Taxi Trip Analysis

---

### 1. Executive Dashboard Architecture

The dashboard comprises **three interactive reporting pages** designed according to modern corporate BI aesthetics (dark/light contrast, 8px grid alignment, KPI header cards, and clear visual hierarchy).

```
+-----------------------------------------------------------------------------------------+
|                               NYC TAXI MOBILITY COMMAND CENTER                          |
| [Slicer: Borough | All]  [Slicer: Day Type | All]  [Slicer: Payment | All]  [Date Range]|
+-----------------------------------------------------------------------------------------+
| [ KPI 1: Trips ]  | [ KPI 2: Revenue ] | [ KPI 3: Avg Fare ] | [ KPI 4: Rush % ]        |
|     24,792        |     $605.98K       |       $18.42        |      39.28%              |
+-------------------+--------------------+---------------------+--------------------------+
|  VISUAL 1: Daily Trip & Revenue Trend   |  VISUAL 2: Hourly Demand & Traffic Congestion |
|  (Line & Clustered Column Chart)        |  (Dual-Axis Column & Spline: Trips vs Speed)  |
+-----------------------------------------+-----------------------------------------------+
|  VISUAL 3: Hour-of-Day x Day Heatmap   |  VISUAL 4: Top 10 High-Density Transit Routes |
|  (Matrix Visual with Color Gradient)    |  (Horizontal Bar Chart with Direct Data Labels)|
+-----------------------------------------------------------------------------------------+
```

---

### 2. Page-by-Page Visual Specifications

#### Page 1: Executive Fleet & Revenue Overview
- **Header KPI Cards (4 Top Cards):**
  - **Card 1:** `Total Trips` -> Value: `24,792`, Sub-text: "100% Cleared Records".
  - **Card 2:** `Total Revenue` -> Value: `$605.98K`, Sub-text: "Net Fare + Tips + Fees".
  - **Card 3:** `Average Fare` -> Value: `$18.42`, Sub-text: "Avg Distance: 4.31 mi".
  - **Card 4:** `Rush Hour Share` -> Value: `39.28%`, Sub-text: "Commuter Density".
- **Visual 1 (Top Left): Daily Trip Volume & Revenue Trend**
  - *Type:* Clustered Column & Line Chart.
  - *Shared Axis:* `Dim_Date[FullDate]`.
  - *Column Values:* `[Total Trips]`.
  - *Line Values:* `[Total Revenue]`.
  - *Drill-Down:* Supports Year -> Month -> Week -> Day.
- **Visual 2 (Top Right): Passenger Occupancy & Fare Breakdown**
  - *Type:* Donut Chart.
  - *Legend:* `Fact_Taxi_Trips[PassengerCount]`.
  - *Values:* `[Total Trips]`.
  - *Insight:* Shows dominance of solo travelers (68%) and small groups.
- **Global Slicers (Header Strip):**
  - `Dim_Location[Borough]` (Dropdown with multi-select).
  - `Dim_Date[IsWeekend]` (Segment button: Weekday vs Weekend).
  - `Dim_Payment_Type[PaymentTypeName]` (Buttons: Credit Card, Cash).

---

#### Page 2: Peak Hour & Congestion Profile (Acceptance Criteria Focus)
- **Visual 1: Hour-of-Day vs Day-of-Week Demand Heatmap (Mandatory Deliverable)**
  - *Type:* Matrix Visual.
  - *Rows:* `Dim_Date[DayName]` (sorted by `DayOfWeek`: Monday -> Sunday).
  - *Columns:* `Dim_Time[Hour]` (0 through 23).
  - *Values:* `[Total Trips]`.
  - *Conditional Formatting:* Background Color Gradient (Yellow `#fffae6` -> Orange `#f39c12` -> Deep Red `#c0392b`).
  - *Purpose:* Immediately reveals peak surge cells (e.g. Friday 18:00, Thursday 17:00).
- **Visual 2: Hourly Demand vs Vehicular Velocity (Congestion Penalty)**
  - *Type:* Line and Clustered Column Chart.
  - *X-Axis:* `Dim_Time[Hour]` (0 to 23).
  - *Column Y-Axis:* `[Total Trips]`.
  - *Line Y-Axis:* `[Avg Trip Speed MPH]`.
  - *Visual Accent:* Color rush hour columns (07-09, 16-19) in Red `#d9534f` and off-peak in Blue `#337ab7`.
- **Visual 3: Rush Hour vs Off-Peak Summary Table**
  - *Type:* Table Visual.
  - *Columns:* Period Type, Trip Count, Trip %, Avg Duration (min), Avg Distance (mi), Avg Speed (mph), Revenue per Minute.

---

#### Page 3: Route Density & Spatial Intelligence
- **Visual 1: Top 10 Most Popular Transit Corridors**
  - *Type:* Clustered Bar Chart (Horizontal).
  - *Y-Axis:* `Route Name` (e.g., "Midtown Center -> Times Sq").
  - *X-Axis:* `[Total Trips]`.
  - *Tooltips:* `[Total Revenue]`, `[Avg Base Fare]`, `[Avg Trip Distance]`.
- **Visual 2: Borough-to-Borough Transit Matrix**
  - *Type:* Matrix Visual.
  - *Rows:* Pickup Borough.
  - *Columns:* Dropoff Borough.
  - *Values:* `[Total Trips]`.
- **Visual 3: Airport Corridor Benchmark Cards**
  - *Card A:* Airport Revenue Share (28.4%).
  - *Card B:* Airport Average Ticket Size ($54.50 vs $13.20 citywide).
  - *Card C:* Airport Average Tip Rate (19.8%).

---

### 3. Power Query (M) Script for Automated Pipeline Ingestion

```powerquery
let
    Source = Csv.Document(File.Contents("C:\Users\gaura\OneDrive\Desktop\HCLTech Project\data\processed\taxi_trips_cleaned.csv"),[Delimiter=",", Columns=25, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{
        {"trip_id", Int64.Type}, 
        {"tpep_pickup_datetime", type datetime}, 
        {"tpep_dropoff_datetime", type datetime}, 
        {"passenger_count", Int64.Type}, 
        {"trip_distance", type number}, 
        {"fare_amount", type number}, 
        {"tip_amount", type number}, 
        {"total_amount", type number}, 
        {"trip_speed_mph", type number},
        {"trip_duration_minutes", type number},
        {"pickup_hour", Int64.Type},
        {"is_rush_hour", Int64.Type},
        {"is_weekend", Int64.Type}
    })
in
    #"Changed Type"
```
