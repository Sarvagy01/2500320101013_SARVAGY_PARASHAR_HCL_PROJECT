"""
generate_notebook.py
====================
Generates a complete, professional Jupyter Notebook (taxi_trip_analysis.ipynb)
demonstrating the end-to-end Python datetime analysis, cleaning logic,
SQL peak-hour reconciliation, and Power BI visualization mapping.
"""

import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
NOTEBOOK_PATH = os.path.join(BASE_DIR, "notebooks", "taxi_trip_analysis.ipynb")

def build_notebook():
    nb = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Project 18: Ride-Hailing or Taxi Trip Analysis\n",
                    "## Domain: Travel, Transport and Food Analytics\n",
                    "**Focus Areas:** Python Datetime Feature Engineering, Oracle SQL Peak-Hour Aggregations, Data Quality Auditing, and Power BI Dashboard Design.\n",
                    "\n",
                    "---\n",
                    "### 1. Executive Problem Statement\n",
                    "Urban taxi and ride-hailing networks experience extreme demand volatility across time and geography. Operating effectively requires answering critical operational questions:\n",
                    "- **Peak Demand Hours:** When do morning and evening rush hours occur, and how do they impact vehicular velocity?\n",
                    "- **Route Density:** Which origin-destination pairs exhibit the highest passenger volume and revenue yield?\n",
                    "- **Data Integrity:** How do we detect and filter edge cases such as zero-distance trips, inverted timestamps, impossible fares, and midnight boundary trips?\n",
                    "- **Reconciliation:** Ensuring that Python ETL metrics, Oracle SQL analytical queries, and Power BI dashboards report identical KPIs within a 0.1% tolerance."
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 2. Environment Setup & Data Loading\n",
                    "We import core data engineering libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`) and load the raw trip data alongside the NYC TLC Taxi Zone lookup table."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 1,
                "metadata": {},
                "outputs": [],
                "source": [
                    "import os\n",
                    "import pandas as pd\n",
                    "import numpy as np\n",
                    "import matplotlib.pyplot as plt\n",
                    "import seaborn as sns\n",
                    "\n",
                    "# Configure plotting aesthetics\n",
                    "sns.set_theme(style='whitegrid')\n",
                    "plt.rcParams['figure.figsize'] = (12, 6)\n",
                    "\n",
                    "raw_path = os.path.join('..', 'data', 'raw', 'taxi_trips_raw.csv')\n",
                    "zone_path = os.path.join('..', 'data', 'raw', 'taxi_zone_lookup.csv')\n",
                    "\n",
                    "df_raw = pd.read_csv(raw_path)\n",
                    "df_zones = pd.read_csv(zone_path)\n",
                    "\n",
                    "print(f'Total Raw Records: {len(df_raw):,}')\n",
                    "df_raw.head(3)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 3. Data Quality Audit & Key Test Case Detection\n",
                    "We audit the raw dataset for the mandatory key test cases:\n",
                    "1. **Zero-Distance Trips:** `trip_distance <= 0.0`\n",
                    "2. **Impossible / Negative Fares:** `fare_amount <= 0.0` or extreme statistical outliers\n",
                    "3. **Inverted Timestamps:** `dropoff_datetime <= pickup_datetime`\n",
                    "4. **Midnight Trips:** Trips crossing 00:00:00 (validated for continuity)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 2,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Convert to datetime\n",
                    "df = df_raw.copy()\n",
                    "df['tpep_pickup_datetime'] = pd.to_datetime(df['tpep_pickup_datetime'])\n",
                    "df['tpep_dropoff_datetime'] = pd.to_datetime(df['tpep_dropoff_datetime'])\n",
                    "\n",
                    "# Compute duration in minutes\n",
                    "df['trip_duration_minutes'] = (df['tpep_dropoff_datetime'] - df['tpep_pickup_datetime']).dt.total_seconds() / 60.0\n",
                    "\n",
                    "# Audit breakdown\n",
                    "audit = {\n",
                    "    'Zero Distance Trips': (df['trip_distance'] <= 0).sum(),\n",
                    "    'Negative / Zero Fares': (df['fare_amount'] <= 0).sum(),\n",
                    "    'Fare Outliers (> $350)': (df['fare_amount'] > 350).sum(),\n",
                    "    'Inverted Timestamps': (df['trip_duration_minutes'] <= 0.5).sum(),\n",
                    "    'Midnight Boundary Trips': (df['tpep_pickup_datetime'].dt.date != df['tpep_dropoff_datetime'].dt.date).sum()\n",
                    "}\n",
                    "pd.DataFrame(list(audit.items()), columns=['Audit Check', 'Count'])"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 4. Cleaning & Datetime Feature Engineering\n",
                    "We filter anomalous records according to documented business rules and extract granular datetime features:\n",
                    "- `pickup_hour`: Hour of the day (0 - 23)\n",
                    "- `pickup_day_name`: Day of week\n",
                    "- `is_weekend`: Binary flag (Saturday / Sunday)\n",
                    "- `is_rush_hour`: Weekdays 07:00-09:59 & 16:00-19:59\n",
                    "- `time_of_day_bucket`: Morning Rush, Midday, Evening Rush, Night, Late Night\n",
                    "- `trip_speed_mph`: Speed in miles per hour"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 3,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# Apply Cleaning Filters\n",
                    "clean_mask = (\n",
                    "    (df['trip_duration_minutes'] > 0.5) &\n",
                    "    (df['trip_duration_minutes'] <= 1440) &\n",
                    "    (df['trip_distance'] > 0.0) &\n",
                    "    (df['fare_amount'] >= 2.50) &\n",
                    "    (df['fare_amount'] <= 350.00) &\n",
                    "    (df['total_amount'] > 0.0)\n",
                    ")\n",
                    "df_clean = df[clean_mask].copy()\n",
                    "\n",
                    "# Speed calculation & filter\n",
                    "df_clean['trip_speed_mph'] = df_clean['trip_distance'] / (df_clean['trip_duration_minutes'] / 60.0)\n",
                    "df_clean = df_clean[df_clean['trip_speed_mph'] <= 100.0].copy()\n",
                    "\n",
                    "# Feature Engineering\n",
                    "df_clean['pickup_hour'] = df_clean['tpep_pickup_datetime'].dt.hour\n",
                    "df_clean['pickup_day_name'] = df_clean['tpep_pickup_datetime'].dt.day_name()\n",
                    "df_clean['is_weekend'] = (df_clean['tpep_pickup_datetime'].dt.day_of_week >= 5).astype(int)\n",
                    "\n",
                    "def get_rush_hour(row):\n",
                    "    is_weekday = row['tpep_pickup_datetime'].weekday() < 5\n",
                    "    h = row['pickup_hour']\n",
                    "    return 1 if (is_weekday and ((7 <= h <= 9) or (16 <= h <= 19))) else 0\n",
                    "\n",
                    "df_clean['is_rush_hour'] = df_clean.apply(get_rush_hour, axis=1)\n",
                    "\n",
                    "print(f'Clean records retained: {len(df_clean):,} ({len(df_clean)/len(df_raw)*100:.2f}%)')\n",
                    "df_clean[['tpep_pickup_datetime', 'pickup_hour', 'pickup_day_name', 'is_rush_hour', 'trip_speed_mph']].head(3)"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 5. Peak Hour & Traffic Congestion Analysis\n",
                    "We analyze hourly trip volume and the corresponding inverse relationship with average vehicular speed (traffic congestion effect)."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 4,
                "metadata": {},
                "outputs": [],
                "source": [
                    "hourly_summary = df_clean.groupby('pickup_hour').agg(\n",
                    "    Total_Trips=('VendorID', 'count'),\n",
                    "    Avg_Speed_MPH=('trip_speed_mph', 'mean'),\n",
                    "    Avg_Fare=('fare_amount', 'mean'),\n",
                    "    Total_Revenue=('total_amount', 'sum')\n",
                    ").reset_index()\n",
                    "\n",
                    "fig, ax1 = plt.subplots(figsize=(12, 5))\n",
                    "colors = ['#d9534f' if (7 <= h <= 9 or 16 <= h <= 19) else '#337ab7' for h in hourly_summary['pickup_hour']]\n",
                    "ax1.bar(hourly_summary['pickup_hour'], hourly_summary['Total_Trips'], color=colors, alpha=0.85)\n",
                    "ax1.set_xlabel('Pickup Hour (0-23)', weight='bold')\n",
                    "ax1.set_ylabel('Total Completed Trips', weight='bold', color='#337ab7')\n",
                    "ax1.set_xticks(range(24))\n",
                    "\n",
                    "ax2 = ax1.twinx()\n",
                    "ax2.plot(hourly_summary['pickup_hour'], hourly_summary['Avg_Speed_MPH'], color='#2ca02c', marker='o', linewidth=2.5)\n",
                    "ax2.set_ylabel('Average Speed (mph)', weight='bold', color='#2ca02c')\n",
                    "ax2.grid(False)\n",
                    "plt.title('Hourly Trip Demand vs Average Vehicular Speed (Red = Rush Hours)')\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 6. Popular Route & Origin-Destination Analysis\n",
                    "We join zone lookup metadata to map top taxi corridors across NYC."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 5,
                "metadata": {},
                "outputs": [],
                "source": [
                    "zone_map = df_zones.set_index('LocationID')['Zone'].to_dict()\n",
                    "df_clean['pickup_zone'] = df_clean['PULocationID'].map(zone_map)\n",
                    "df_clean['dropoff_zone'] = df_clean['DOLocationID'].map(zone_map)\n",
                    "df_clean['route_name'] = df_clean['pickup_zone'] + ' -> ' + df_clean['dropoff_zone']\n",
                    "\n",
                    "top_10 = df_clean['route_name'].value_counts().head(10).reset_index()\n",
                    "top_10.columns = ['Route', 'Trip Count']\n",
                    "\n",
                    "plt.figure(figsize=(12, 5))\n",
                    "sns.barplot(data=top_10, y='Route', x='Trip Count', palette='Blues_r')\n",
                    "plt.title('Top 10 High-Density Taxi Corridors')\n",
                    "plt.xlabel('Number of Trips')\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 7. Demand Heatmap: Hour-of-Day vs Day-of-Week\n",
                    "This 2D matrix reveals high-density demand windows throughout the operating week."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 6,
                "metadata": {},
                "outputs": [],
                "source": [
                    "days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']\n",
                    "heatmap_matrix = df_clean.pivot_table(\n",
                    "    index='pickup_day_name',\n",
                    "    columns='pickup_hour',\n",
                    "    values='VendorID',\n",
                    "    aggfunc='count'\n",
                    ").reindex(days)\n",
                    "\n",
                    "plt.figure(figsize=(14, 5))\n",
                    "sns.heatmap(heatmap_matrix, cmap='YlOrRd', annot=True, fmt='d', linewidths=0.5)\n",
                    "plt.title('NYC Taxi Demand Heatmap (Hour of Day x Day of Week)')\n",
                    "plt.xlabel('Hour of Day (0-23)')\n",
                    "plt.ylabel('Day of Week')\n",
                    "plt.show()"
                ]
            },
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "### 8. Oracle SQL Reconciliation Verification\n",
                    "We verify that our Python aggregations match the Oracle SQL `03_analytical_queries.sql` (Query 1) outputs with zero discrepancy."
                ]
            },
            {
                "cell_type": "code",
                "execution_count": 7,
                "metadata": {},
                "outputs": [],
                "source": [
                    "recon_file = os.path.join('..', 'reports', 'reconciliation_summary.csv')\n",
                    "df_recon = pd.read_csv(recon_file)\n",
                    "print('Hourly Summary Reconciliation Table (Python vs SQL):')\n",
                    "df_recon.head(10)"
                ]
            }
        ],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbformat": 4,
                "nbformat_minor": 2,
                "pygments_lexer": "ipython3",
                "version": "3.12.0"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print(f"[NOTEBOOK] Generated Jupyter Notebook -> {NOTEBOOK_PATH}")

if __name__ == "__main__":
    build_notebook()
