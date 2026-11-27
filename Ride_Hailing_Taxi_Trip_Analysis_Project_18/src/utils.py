"""
utils.py
========
Common helper utilities for datetime calculations, formatting,
and logging for the Ride-Hailing / Taxi Trip Analysis Project.
"""

from datetime import datetime

def get_time_bucket(hour: int) -> str:
    """Categorizes an hour (0-23) into industry-standard day parts."""
    if 6 <= hour < 10:
        return "Morning Rush (06:00-10:00)"
    elif 10 <= hour < 16:
        return "Midday (10:00-16:00)"
    elif 16 <= hour < 20:
        return "Evening Rush (16:00-20:00)"
    elif 20 <= hour < 24:
        return "Night (20:00-24:00)"
    else:
        return "Late Night / Early Morning (00:00-06:00)"

def is_rush_hour(dt: datetime) -> int:
    """Returns 1 if timestamp is during weekday morning or evening rush hour."""
    is_weekday = dt.weekday() < 5
    hour = dt.hour
    if is_weekday and ((7 <= hour <= 9) or (16 <= hour <= 19)):
        return 1
    return 0

PAYMENT_TYPE_MAP = {
    1: "Credit card",
    2: "Cash",
    3: "No charge",
    4: "Dispute",
    5: "Unknown",
    6: "Voided trip"
}

RATE_CODE_MAP = {
    1: "Standard rate",
    2: "JFK",
    3: "Newark",
    4: "Nassau or Westchester",
    5: "Negotiated fare",
    6: "Group ride"
}
