"""
create_eda_composite.py
=======================
Generates a 4-quadrant composite EDA figure matching Page 4 of the reference PDF.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "taxi_trips_cleaned.csv")
ZONE_PATH = os.path.join(BASE_DIR, "data", "raw", "taxi_zone_lookup.csv")
OUT_IMG = os.path.join(BASE_DIR, "reports", "figures", "eda_composite_panel.png")

os.environ['MPLCONFIGDIR'] = os.path.join(BASE_DIR, ".mpl_cache")
plt.style.use('default')

def make_panel():
    df = pd.read_csv(DATA_PATH)
    df_zones = pd.read_csv(ZONE_PATH)
    zone_dict = df_zones.set_index('LocationID')['Zone'].to_dict()
    df['pu_zone'] = df['PULocationID'].map(zone_dict)
    df['do_zone'] = df['DOLocationID'].map(zone_dict)
    df['route'] = df['pu_zone'] + " -> " + df['do_zone']

    fig, axs = plt.subplots(2, 2, figsize=(15, 9.5), dpi=200, facecolor='#ffffff')
    plt.subplots_adjust(wspace=0.25, hspace=0.35)

    # 1. Monthly / Daily Volume & Moving Average
    daily = df.groupby('pickup_date').agg(trips=('trip_id', 'count'), rev=('total_amount', 'sum')).reset_index()
    daily['day'] = pd.to_datetime(daily['pickup_date']).dt.day
    daily['m_avg'] = daily['trips'].rolling(3, min_periods=1).mean()

    axs[0, 0].bar(daily['day'], daily['trips'], color='#3498db', alpha=0.75, width=0.65, label='Daily Trips')
    axs[0, 0].plot(daily['day'], daily['m_avg'], color='#e74c3c', linewidth=2, label='3-Day Moving Avg')
    axs[0, 0].set_title("Daily Trip Volume with 3-Day Moving Average", fontsize=10.5, weight='bold', pad=10, color='#2c3e50')
    axs[0, 0].set_xlabel("Day of Month (October 2024)", fontsize=8.5, color='#7f8c8d')
    axs[0, 0].set_ylabel("Completed Trips", fontsize=8.5, color='#2c3e50')
    axs[0, 0].legend(loc='upper right', fontsize=8)
    axs[0, 0].grid(True, linestyle='--', alpha=0.3)
    axs[0, 0].set_xticks(range(1, 32, 3))

    # 2. Hourly Demand & Speed Profile (Congestion)
    hourly = df.groupby('pickup_hour').agg(trips=('trip_id', 'count'), speed=('trip_speed_mph', 'mean')).reset_index()
    bar_cols = ['#c0392b' if (7 <= h <= 9 or 16 <= h <= 19) else '#2980b9' for h in hourly['pickup_hour']]
    axs[0, 1].bar(hourly['pickup_hour'], hourly['trips'], color=bar_cols, alpha=0.85, width=0.68)
    axs[0, 1].set_title("Hourly Ride Demand vs Speed Profile (Rush Hours Highlighted)", fontsize=10.5, weight='bold', pad=10, color='#2c3e50')
    axs[0, 1].set_xlabel("Pickup Hour of Day", fontsize=8.5, color='#7f8c8d')
    axs[0, 1].set_ylabel("Trip Volume", fontsize=8.5, color='#2980b9')
    axs[0, 1].set_xticks(range(0, 24, 2))
    axs[0, 1].grid(True, linestyle='--', alpha=0.3)

    ax_twin = axs[0, 1].twinx()
    ax_twin.plot(hourly['pickup_hour'], hourly['speed'], color='#f39c12', marker='o', markersize=3, linewidth=2)
    ax_twin.set_ylabel("Speed (mph)", fontsize=8.5, color='#f39c12')
    ax_twin.grid(False)

    # 3. Top 10 Routes
    top10 = df['route'].value_counts().head(10).sort_values(ascending=True)
    y_pos = np.arange(len(top10))
    axs[1, 0].barh(y_pos, top10.values, color='#34495e', alpha=0.85, height=0.6)
    axs[1, 0].set_yticks(y_pos)
    axs[1, 0].set_yticklabels(top10.index, fontsize=7.5, color='#2c3e50')
    axs[1, 0].set_title("Top 10 High-Density Origin -> Destination Corridors", fontsize=10.5, weight='bold', pad=10, color='#2c3e50')
    axs[1, 0].set_xlabel("Total Completed Trips", fontsize=8.5, color='#7f8c8d')
    axs[1, 0].grid(True, axis='x', linestyle='--', alpha=0.3)
    for i, v in enumerate(top10.values):
        axs[1, 0].text(v + 5, i, f"{v:,}", va='center', fontsize=7.5, weight='bold', color='#2c3e50')
    axs[1, 0].set_xlim(0, top10.values.max() * 1.15)

    # 4. Heatmap: Hour of Day x Day of Week
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heat = df.pivot_table(index='pickup_day_name', columns='pickup_hour', values='trip_id', aggfunc='count').reindex(days)
    sns.heatmap(heat, cmap='YlOrRd', ax=axs[1, 1], annot=False, cbar_kws={'label': 'Trips', 'shrink': 0.8}, linewidths=0.3)
    axs[1, 1].set_title("Passenger Demand Heatmap (Hour of Day x Day of Week)", fontsize=10.5, weight='bold', pad=10, color='#2c3e50')
    axs[1, 1].set_xlabel("Hour of Day (0-23)", fontsize=8.5, color='#7f8c8d')
    axs[1, 1].set_ylabel("Day of Week", fontsize=8.5, color='#7f8c8d')
    axs[1, 1].tick_params(axis='both', labelsize=7.5)

    plt.tight_layout()
    plt.savefig(OUT_IMG, dpi=200, bbox_inches='tight')
    plt.close()
    print(f"[SUCCESS] Created EDA Composite Panel -> {OUT_IMG}")

if __name__ == "__main__":
    make_panel()
