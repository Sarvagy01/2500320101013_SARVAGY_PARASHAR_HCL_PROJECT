"""
eda_and_analysis.py
===================
Executes Exploratory Data Analysis (EDA) on cleaned taxi trip data.
Generates key visualizations and summary reports:
  1. Hour-of-Day x Day-of-Week Demand Heatmap
  2. Hourly Demand & Average Speed Distribution (Peak vs Off-Peak)
  3. Top 10 Most Popular Origin-Destination Routes
  4. Fare Amount vs Trip Distance Correlation
  5. Day of Week Trip Volume & Revenue
  6. Hourly Reconciliation Summary CSV (matching Oracle SQL Query 1)
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CLEAN_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "taxi_trips_cleaned.csv")
ZONE_LOOKUP_PATH = os.path.join(BASE_DIR, "data", "raw", "taxi_zone_lookup.csv")
FIG_DIR = os.path.join(BASE_DIR, "reports", "figures")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
POWERBI_EXPORTS_DIR = os.path.join(BASE_DIR, "powerbi", "exports")

# Set visualization aesthetics
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

def run_analysis():
    print("[EDA] Loading Cleaned Taxi Data...")
    os.makedirs(FIG_DIR, exist_ok=True)
    os.makedirs(POWERBI_EXPORTS_DIR, exist_ok=True)

    df = pd.read_csv(CLEAN_DATA_PATH)
    df_zones = pd.read_csv(ZONE_LOOKUP_PATH)
    
    # Merge zone names
    zone_dict = df_zones.set_index('LocationID')['Zone'].to_dict()
    borough_dict = df_zones.set_index('LocationID')['Borough'].to_dict()
    
    df['pickup_zone'] = df['PULocationID'].map(zone_dict).fillna("Unknown Zone")
    df['dropoff_zone'] = df['DOLocationID'].map(zone_dict).fillna("Unknown Zone")
    df['pickup_borough'] = df['PULocationID'].map(borough_dict).fillna("Unknown")
    df['route_name'] = df['pickup_zone'] + " -> " + df['dropoff_zone']

    print(f"[EDA] Successfully loaded {len(df):,} cleaned trip records.")

    # -------------------------------------------------------------------------
    # Visualization 1: Hour-of-Day x Day-of-Week Heatmap
    # -------------------------------------------------------------------------
    print("[EDA] Generating Heatmap (Hour-of-Day x Day-of-Week)...")
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heatmap_data = df.pivot_table(
        index='pickup_day_name', 
        columns='pickup_hour', 
        values='trip_id', 
        aggfunc='count'
    ).reindex(days_order)

    plt.figure(figsize=(14, 6))
    ax = sns.heatmap(
        heatmap_data, 
        cmap='YlOrRd', 
        annot=True, 
        fmt='d', 
        cbar_kws={'label': 'Trip Count'},
        linewidths=0.5
    )
    plt.title("NYC Taxi Trips: Hour-of-Day vs Day-of-Week Demand Heatmap", fontsize=14, weight='bold', pad=15)
    plt.xlabel("Pickup Hour of Day (0 - 23)", fontsize=11, labelpad=10)
    plt.ylabel("Day of Week", fontsize=11, labelpad=10)
    plt.tight_layout()
    heatmap_fig_path = os.path.join(FIG_DIR, "hourly_trip_heatmap.png")
    plt.savefig(heatmap_fig_path, dpi=300)
    plt.close()
    print(f"[EDA] Saved Heatmap -> {heatmap_fig_path}")

    # -------------------------------------------------------------------------
    # Visualization 2: Hourly Demand and Average Speed Distribution
    # -------------------------------------------------------------------------
    print("[EDA] Generating Peak-Hour & Speed Distribution Chart...")
    hourly_stats = df.groupby('pickup_hour').agg(
        total_trips=('trip_id', 'count'),
        avg_speed_mph=('trip_speed_mph', 'mean'),
        avg_fare=('fare_amount', 'mean')
    ).reset_index()

    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    # Bar chart for trip volume
    colors = ['#d9534f' if (7 <= h <= 9 or 16 <= h <= 19) else '#337ab7' for h in hourly_stats['pickup_hour']]
    bars = ax1.bar(hourly_stats['pickup_hour'], hourly_stats['total_trips'], color=colors, alpha=0.85, width=0.7)
    ax1.set_xlabel("Pickup Hour (0 - 23)", fontsize=11, weight='bold', labelpad=10)
    ax1.set_ylabel("Total Trip Volume", fontsize=11, weight='bold', color='#337ab7')
    ax1.tick_params(axis='y', labelcolor='#337ab7')
    ax1.set_xticks(range(24))

    # Line chart for average speed
    ax2 = ax1.twinx()
    line = ax2.plot(hourly_stats['pickup_hour'], hourly_stats['avg_speed_mph'], color='#2ca02c', marker='o', linewidth=2.5, label='Avg Speed (mph)')
    ax2.set_ylabel("Average Speed (mph)", fontsize=11, weight='bold', color='#2ca02c')
    ax2.tick_params(axis='y', labelcolor='#2ca02c')
    ax2.grid(False)

    plt.title("Hourly Ride Demand & Traffic Congestion (Speed) Profile\n[Red = Rush Hours (07-09, 16-19)]", fontsize=13, weight='bold', pad=15)
    plt.tight_layout()
    peak_fig_path = os.path.join(FIG_DIR, "peak_hour_distribution.png")
    plt.savefig(peak_fig_path, dpi=300)
    plt.close()
    print(f"[EDA] Saved Peak Hour Chart -> {peak_fig_path}")

    # -------------------------------------------------------------------------
    # Visualization 3: Top 10 Popular Origin-Destination Routes
    # -------------------------------------------------------------------------
    print("[EDA] Generating Top 10 Routes Bar Chart...")
    top_routes = df.groupby('route_name').agg(
        trip_count=('trip_id', 'count'),
        avg_fare=('fare_amount', 'mean'),
        total_revenue=('total_amount', 'sum')
    ).sort_values('trip_count', ascending=False).head(10).reset_index()

    plt.figure(figsize=(12, 6))
    barplot = sns.barplot(
        data=top_routes, 
        y='route_name', 
        x='trip_count', 
        palette='Blues_r'
    )
    for p in barplot.patches:
        width = p.get_width()
        barplot.annotate(
            f"{int(width):,}", 
            (width + 10, p.get_y() + p.get_height() / 2.),
            ha='left', va='center', fontsize=10, weight='semibold', color='#333333'
        )

    plt.title("Top 10 Most Popular Origin-Destination Routes in NYC", fontsize=13, weight='bold', pad=15)
    plt.xlabel("Total Completed Trips", fontsize=11, labelpad=10)
    plt.ylabel("Origin -> Destination", fontsize=11)
    plt.xlim(0, top_routes['trip_count'].max() * 1.15)
    plt.tight_layout()
    routes_fig_path = os.path.join(FIG_DIR, "top_10_popular_routes.png")
    plt.savefig(routes_fig_path, dpi=300)
    plt.close()
    print(f"[EDA] Saved Top Routes Chart -> {routes_fig_path}")

    # -------------------------------------------------------------------------
    # Visualization 4: Fare Amount vs Trip Distance
    # -------------------------------------------------------------------------
    print("[EDA] Generating Fare vs Distance Scatter Plot...")
    sample_df = df.sample(min(2000, len(df)), random_state=42)
    plt.figure(figsize=(10, 6))
    sns.regplot(
        data=sample_df, 
        x='trip_distance', 
        y='fare_amount', 
        scatter_kws={'alpha': 0.3, 'color': '#1f77b4'}, 
        line_kws={'color': '#d9534f', 'linewidth': 2}
    )
    plt.title("Fare Amount vs Trip Distance (Cleaned Model Sample)", fontsize=13, weight='bold', pad=15)
    plt.xlabel("Trip Distance (Miles)", fontsize=11)
    plt.ylabel("Base Fare Amount ($)", fontsize=11)
    plt.xlim(0, 30)
    plt.ylim(0, 120)
    plt.tight_layout()
    scatter_fig_path = os.path.join(FIG_DIR, "fare_vs_distance_scatter.png")
    plt.savefig(scatter_fig_path, dpi=300)
    plt.close()
    print(f"[EDA] Saved Fare vs Distance Plot -> {scatter_fig_path}")

    # -------------------------------------------------------------------------
    # Visualization 5: Day of Week Trip Volume & Revenue
    # -------------------------------------------------------------------------
    print("[EDA] Generating Day of Week Trend...")
    dow_stats = df.groupby('pickup_day_name').agg(
        total_trips=('trip_id', 'count'),
        total_revenue=('total_amount', 'sum')
    ).reindex(days_order).reset_index()

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=dow_stats, x='pickup_day_name', y='total_trips', color='#5bc0de', ax=ax)
    plt.title("Total Trip Volume by Day of Week", fontsize=13, weight='bold', pad=15)
    plt.xlabel("Day of Week", fontsize=11)
    plt.ylabel("Trip Volume", fontsize=11)
    plt.tight_layout()
    dow_fig_path = os.path.join(FIG_DIR, "trips_by_day_of_week.png")
    plt.savefig(dow_fig_path, dpi=300)
    plt.close()
    print(f"[EDA] Saved Day of Week Plot -> {dow_fig_path}")

    # -------------------------------------------------------------------------
    # Generate Reconciliation Summary Table (Direct comparison with Oracle SQL)
    # -------------------------------------------------------------------------
    print("[EDA] Generating Reconciliation Summary Table...")
    recon_df = df.groupby('pickup_hour').agg(
        TOTAL_TRIPS=('trip_id', 'count'),
        TOTAL_REVENUE=('total_amount', lambda s: round(s.sum(), 2)),
        AVG_FARE=('fare_amount', lambda s: round(s.mean(), 2)),
        AVG_SPEED_MPH=('trip_speed_mph', lambda s: round(s.mean(), 2)),
        AVG_DISTANCE=('trip_distance', lambda s: round(s.mean(), 2))
    ).reset_index().rename(columns={'pickup_hour': 'PICKUP_HOUR'})
    
    recon_df['DEMAND_RANK'] = recon_df['TOTAL_TRIPS'].rank(ascending=False, method='min').astype(int)
    recon_df = recon_df.sort_values('PICKUP_HOUR')

    recon_csv_path = os.path.join(REPORTS_DIR, "reconciliation_summary.csv")
    recon_df.to_csv(recon_csv_path, index=False)
    print(f"[EDA] Saved Reconciliation Summary Table -> {recon_csv_path}")

    # -------------------------------------------------------------------------
    # Export Power BI Enriched Datasets
    # -------------------------------------------------------------------------
    pbi_export_path = os.path.join(POWERBI_EXPORTS_DIR, "pbi_taxi_trips_enriched.csv")
    df_pbi = df[[
        'trip_id', 'tpep_pickup_datetime', 'tpep_dropoff_datetime',
        'pickup_date', 'pickup_hour', 'pickup_day_name', 'is_weekend',
        'is_rush_hour', 'time_of_day_bucket', 'pickup_borough', 'pickup_zone',
        'dropoff_zone', 'route_name', 'passenger_count', 'trip_distance',
        'trip_duration_minutes', 'trip_speed_mph', 'fare_amount', 'tip_amount',
        'total_amount', 'fare_per_mile', 'payment_type'
    ]]
    df_pbi.to_csv(pbi_export_path, index=False)
    print(f"[EDA] Exported Power BI Ready Enriched CSV -> {pbi_export_path}")

    print("\n[EDA] Exploratory Data Analysis & Visualizations Complete!")

if __name__ == "__main__":
    run_analysis()
