"""Part 2: rule metrics, Rule B on the case data, and a new shared-device signal."""
import pandas as pd


def rule_metrics(flagged, fraud_in_flagged, total_fraud, capacity):
    """Precision, recall, and the fraud analysts can expect to catch with a review budget.

    Assumption: when a rule flags more than analysts can review, they pick `capacity`
    flags AT RANDOM. The result is then an *expected* count, reviewed * precision.
    In practice analysts sort by risk score, which would catch more; random review is
    the baseline when no score is available.
    """
    if flagged <= 0:
        raise ValueError("flagged must be positive: precision is undefined with no flags")
    if total_fraud <= 0:
        raise ValueError("total_fraud must be positive: recall is undefined with no fraud")
    if not 0 <= fraud_in_flagged <= min(flagged, total_fraud):
        raise ValueError("fraud_in_flagged must be between 0 and min(flagged, total_fraud)")
    if capacity < 0:
        raise ValueError("capacity cannot be negative")

    precision = fraud_in_flagged / flagged
    recall = fraud_in_flagged / total_fraud
    reviewed = min(flagged, capacity)
    expected_caught = reviewed * precision
    return {
        "flagged": flagged,
        "precision": precision,
        "recall": recall,
        "reviewed": reviewed,
        "expected_caught_random_review": expected_caught,
        "expected_recall_random_review": expected_caught / total_fraud,
    }


def fraud_overlap_bounds(fraud_a, fraud_b, total_fraud):
    """Smallest and largest number of fraud cases that two rules can both catch.

    Both rules draw from the same `total_fraud` cases, so they must share at least
    fraud_a + fraud_b - total_fraud of them.
    """
    return max(0, fraud_a + fraud_b - total_fraud), min(fraud_a, fraud_b)


NEW_DEVICE_MODES = ("first_seen", "not_usual")


def rule_b_flag(df, usual_devices, new_device="first_seen"):
    """Rule B: new device + first purchase at this vendor + amount above 3x the customer's average.

    Only the customer's *earlier* transactions are used, so the rule could run in real time.
    The two readings of "new device" are different rules, not equivalent:
    new_device="first_seen": the device has never appeared in this customer's history
                             (the usual device counts as seen). A device stops being new
                             after its first transaction.
    new_device="not_usual":  the device is different from the customer's usual device,
                             however many times it has been used before.
    A customer's first transaction is never flagged: there is no average yet.
    """
    if new_device not in NEW_DEVICE_MODES:
        raise ValueError(f"new_device must be one of {NEW_DEVICE_MODES}, got {new_device!r}")

    flags = pd.Series(False, index=df.index)
    for customer, txns in df.sort_values("time_gmt7").groupby("customer"):
        seen_devices = {usual_devices.get(customer)}
        seen_vendors = set()
        amounts = []
        for idx, row in txns.iterrows():
            if new_device == "first_seen":
                is_new_device = row["device_id"] not in seen_devices
            else:  # "not_usual"
                is_new_device = row["device_id"] != usual_devices.get(customer)
            is_new_vendor = row["vendor"] not in seen_vendors
            is_large = bool(amounts) and row["amount_vnd"] > 3 * (sum(amounts) / len(amounts))
            flags[idx] = is_new_device and is_new_vendor and is_large

            seen_devices.add(row["device_id"])
            seen_vendors.add(row["vendor"])
            amounts.append(row["amount_vnd"])
    return flags


def shared_device_flag(df, window_days=30):
    """New signal: the device was used by a *different* customer in the previous window_days.

    Looks only at the past, so it could run in real time. A simple loop is enough for this
    data; in production this would be a lookup keyed by device ID.
    """
    window = pd.Timedelta(days=window_days)
    flags = []
    for _, row in df.iterrows():
        earlier = df[
            (df["device_id"] == row["device_id"])
            & (df["customer"] != row["customer"])
            & (df["time_gmt7"] < row["time_gmt7"])
            & (df["time_gmt7"] >= row["time_gmt7"] - window)
        ]
        flags.append(len(earlier) > 0)
    return pd.Series(flags, index=df.index)
