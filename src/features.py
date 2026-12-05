"""Distance and implied speed from each customer's previous transaction."""
import numpy as np

from src.dq_checks import is_valid_lat, is_valid_lon


def haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def add_distance_speed(df):
    """Distance/speed from the customer's previous transaction with valid coordinates."""
    df = df.sort_values(["customer", "time_gmt7"]).copy()
    ok = df["latitude"].apply(is_valid_lat) & df["longitude"].apply(is_valid_lon)

    # Previous transaction computed among valid rows only
    valid = df[ok]
    prev = valid.groupby("customer")[["txn_id", "latitude", "longitude", "time_gmt7"]].shift(1)

    hours = (valid["time_gmt7"] - prev["time_gmt7"]).dt.total_seconds() / 3600
    dist = haversine_km(prev["latitude"], prev["longitude"], valid["latitude"], valid["longitude"])

    df["prev_txn_id"] = prev["txn_id"]
    df["dist_km"] = dist.round(0)
    df["hours"] = hours.round(2)
    df["speed_kmh"] = (dist / hours).round(0)          # unrounded values, round only at the end
    df["impossible_travel"] = df["speed_kmh"] > 900    # faster than a commercial jet
    return df