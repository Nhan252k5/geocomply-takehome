"""Unit tests for src/signals.py."""
import pandas as pd
import pytest

from src.load import load_customers, load_transactions
from src.signals import fraud_overlap_bounds, rule_b_flag, rule_metrics, shared_device_flag


def flagged_ids(df, flags):
    return sorted(df.loc[flags, "txn_id"])


@pytest.fixture
def tx():
    return load_transactions("data/transactions.csv")


@pytest.fixture
def usual_devices():
    c = load_customers("data/customers.csv")
    return dict(zip(c["customer"], c["usual_device"]))


def test_rule_metrics_from_the_case():
    a = rule_metrics(flagged=1500, fraud_in_flagged=150, total_fraud=200, capacity=300)
    b = rule_metrics(flagged=250, fraud_in_flagged=90, total_fraud=200, capacity=300)
    assert a["precision"] == pytest.approx(0.10) and a["recall"] == pytest.approx(0.75)
    assert b["precision"] == pytest.approx(0.36) and b["recall"] == pytest.approx(0.45)
    assert a["expected_caught_random_review"] == pytest.approx(30)   # 300 of 1,500 reviewed at random
    assert b["expected_caught_random_review"] == pytest.approx(90)   # all 250 reviewed


def test_rules_must_share_at_least_40_fraud_cases():
    assert fraud_overlap_bounds(150, 90, 200) == (40, 90)


def test_shared_device_flags_lan_and_thao_8(tx):
    assert flagged_ids(tx, shared_device_flag(tx)) == [8, 17, 18, 19, 20]


def test_shared_device_respects_window(tx):
    # Thao #2 (Sep 5) is 14 days before Lan #17: outside a 7-day window
    assert flagged_ids(tx, shared_device_flag(tx, window_days=7)) == [8, 20]


def test_same_customer_reusing_a_device_is_not_flagged():
    t = pd.to_datetime(["2020-09-01 10:00", "2020-09-02 10:00"]).tz_localize("Asia/Ho_Chi_Minh")
    df = pd.DataFrame({"customer": ["X", "X"], "device_id": ["D1", "D1"], "time_gmt7": t})
    assert not shared_device_flag(df).any()


def test_rule_b_misses_the_case_fraud(tx, usual_devices):
    # The small charges (likely card testing) make the device "seen" before the big charge, so Lan #20 escapes
    assert flagged_ids(tx, rule_b_flag(tx, usual_devices)) == []
    # "not_usual" is a different rule: any device other than the usual one counts as new
    assert flagged_ids(tx, rule_b_flag(tx, usual_devices, new_device="not_usual")) == [20]


@pytest.mark.parametrize("args", [
    dict(flagged=0, fraud_in_flagged=0, total_fraud=200, capacity=300),     # no flags
    dict(flagged=250, fraud_in_flagged=90, total_fraud=0, capacity=300),    # no fraud
    dict(flagged=250, fraud_in_flagged=300, total_fraud=200, capacity=300), # more fraud than flags
    dict(flagged=250, fraud_in_flagged=90, total_fraud=200, capacity=-1),   # negative budget
])
def test_rule_metrics_rejects_impossible_inputs(args):
    with pytest.raises(ValueError):
        rule_metrics(**args)


def test_rule_b_rejects_unknown_new_device_mode(tx, usual_devices):
    with pytest.raises(ValueError):
        rule_b_flag(tx, usual_devices, new_device="firstseen")   # typo must not silently run
