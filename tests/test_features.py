"""Unit tests for src/features.py."""
from src.features import add_distance_speed, haversine_km
from src.load import load_transactions


def test_haversine_hanoi_to_hcmc():
    d = haversine_km(21.0285, 105.8542, 10.7769, 106.7009)
    assert abs(d - 1140) < 30   # known distance ~1,140 km


def test_lan_20_to_21_is_impossible_travel():
    df = add_distance_speed(load_transactions("data/transactions.csv"))
    row = df[df["txn_id"] == 21].iloc[0]
    assert row["prev_txn_id"] == 20
    assert row["impossible_travel"]

    
def test_invalid_coordinates_are_skipped():
    df = add_distance_speed(load_transactions("data/transactions.csv"))
    row8 = df[df["txn_id"] == 8].iloc[0]
    assert row8["prev_txn_id"] == 6      