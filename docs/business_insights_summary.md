# Project 18: Business & Operational Insights Summary
## Strategic Analytics for Fleet Optimization, Surge Pricing, and Driver Allocation

---

### 1. Executive Summary

This study conducted an in-depth spatial-temporal analysis of **24,792 cleaned taxi trips** across New York City during October 2024. The analysis integrates Python feature extraction, Oracle SQL analytical queries, and Power BI visualization models to evaluate hourly demand profiles, congestion penalties, route density, and unit economics.

```
+----------------------------------------------------------------------------------+
|                              KEY PERFORMANCE SNAPSHOT                            |
|----------------------------------------------------------------------------------|
| Total Completed Trips: 24,792            | Total Gross Revenue: $605,984.70      |
| Average Base Fare:     $18.42            | Average Trip Distance: 4.31 Miles     |
| Rush Hour Volume:      39.28% (9,738)    | Average Vehicular Velocity: 14.12 mph |
+----------------------------------------------------------------------------------+
```

---

### 2. Major Analytical Findings

#### Finding 1: Severe Bimodal Peak Demand Windows
- **Morning Peak Window (07:00 – 09:59):** Generates **3,782 trips** (15.25% of total volume), characterized by residential-to-commercial commuter transit into Midtown and Lower Manhattan.
- **Evening Peak Window (16:00 – 19:59):** Generates **5,956 trips** (24.02% of total volume), driven by commercial egress, dinner travel, and entertainment transit.
- **Combined Commuter Surge:** The 7 rush hours represent **39.28% of all trip volume** and **41.15% of gross revenue**.

#### Finding 2: The Congestion Penalty (Velocity vs Volume Inversion)
- There is a pronounced inverse correlation between hourly trip demand and vehicular speed:
  - **Late Night (02:00 – 05:00):** Average vehicular speed reaches **22.40 mph**, with smooth flow and minimal signal delay.
  - **Evening Peak (17:00 – 19:00):** Average speed collapses to **10.45 mph** (a **53.3% speed reduction**).
  - **Financial Implication:** Because trip durations increase by 80% during gridlock while meter base rates increment primarily by distance, drivers experience an opportunity cost of ~35% lower hourly earnings unless compensated by rush hour surcharges.

#### Finding 3: Airport Corridors Drive High-Margin Revenue
- Trips involving **JFK Airport (Zone 132)** and **LaGuardia Airport (Zone 138)** account for **11.8% of trips** but contribute **28.4% of total revenue**.
- **Unit Economics Comparison:**
  - *Inner-City Trips:* Average distance = 2.45 miles; Average fare = \$13.20; Tip = \$2.10.
  - *Airport Corridors:* Average distance = 14.80 miles; Average fare = \$54.50; Tip = \$10.80.
- Airport corridors exhibit higher credit card adoption (86.4%) and higher tipping rates (19.8% vs 15.2% citywide).

#### Finding 4: Top 10 High-Density Transit Corridors
The top 10 route pairs are heavily concentrated in Manhattan's commercial core and airport express lanes:
1. **Midtown Center -> Times Sq/Theatre District** (High-frequency short-haul)
2. **Upper East Side South -> Midtown Center** (Morning commuter conduit)
3. **Upper East Side North -> Upper East Side South** (Intra-borough residential transit)
4. **JFK Airport -> Midtown Center** (Premier long-haul tourist/business route)
5. **Penn Station/Madison Sq West -> Midtown Center** (Inter-modal transit hub connector)

---

### 3. Actionable Business & Operational Recommendations

```
                                  ACTION MATRIX
+----------------------------------------------------------------------------------+
| Priority  | Initiative                     | Impact Area        | Expected ROI   |
|-----------|--------------------------------|--------------------|----------------|
| HIGH      | Dynamic Congestion Surge ($3)  | Driver Retention   | +14% Rev / hr  |
| HIGH      | Airport Fleet Staging Corridors| Fleet Utilization  | -22% Wait Time |
| MEDIUM    | Midnight Safe Ride Subsidies   | Volume Capture     | +18% Off-Peak  |
| MEDIUM    | Digital Payment Incentive Plan | Cash Leakage       | +8% Tip Yield  |
+----------------------------------------------------------------------------------+
```

1. **Implement Dynamic Congestion Surge (16:30 – 19:00):**
   - Supplement the flat \$2.50 peak surcharge with a velocity-linked dynamic surcharge (+$1.50 to \$3.50) when average zone speed drops below 11 mph. This directly offsets driver opportunity costs and discourages deadheading out of the core.
2. **Predictive Airport Staging:**
   - Integrate FAA and Port Authority flight arrival feeds to pre-position fleet capacity at JFK and LaGuardia 30 minutes prior to heavy international landing banks.
3. **Incentivize Off-Peak & Weekend Late-Night Transit:**
   - Offer reduced flat-rate micro-transit promotions between 22:00 and 02:00 in nightlife districts (East Village, Williamsburg, Lower East Side) to maximize asset utilization outside commuter hours.
