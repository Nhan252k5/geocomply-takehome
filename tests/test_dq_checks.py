"""Unit tests for src/dq_checks.py."""
from src.dq_checks import (
    device_id_type, is_network_address, is_valid_ip, is_valid_lat, run_all_checks,
)
from src.load import load_transactions


def test_latitude_out_of_range():
    assert not is_valid_lat(-92.253425)   # txn #7
    assert is_valid_lat(10.77)


def test_invalid_ip():
    assert not is_valid_ip("156.33.341.9")  # txn #9
    assert is_valid_ip("118.69.35.205")


def test_network_address():
    assert is_network_address("13.32.32.0")  # txn #3
    assert not is_network_address("156.33.241.10")


def test_device_id_type():
    assert device_id_type("F4:5C:89:A3:03:A7") == "MAC"
    assert device_id_type("86310E68-9C9A-437E-9EA7-58CCD3DEB168") == "UUID"
    assert device_id_type("BE084451-3CC0-46FB-8CCEF29D2C48B68D") == "invalid"


def test_case_data_flags_exactly_3_7_9():
    df = run_all_checks(load_transactions("data/transactions.csv"))
    flagged = df.loc[df["dq_issues"] != "", "txn_id"].tolist()
    assert sorted(flagged) == [3, 7, 9]