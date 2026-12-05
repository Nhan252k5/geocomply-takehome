"""Data-quality checks: coordinates, IP addresses, device ID formats."""
import ipaddress
import re
import pandas as pd

MAC_RE = re.compile(r"^([0-9A-F]{2}:){5}[0-9A-F]{2}$", re.I)
UUID_RE = re.compile(r"^[0-9A-F]{8}-([0-9A-F]{4}-){3}[0-9A-F]{12}$", re.I)


def is_valid_lat(lat):
    return pd.notna(lat) and -90 <= lat <= 90


def is_valid_lon(lon):
    return pd.notna(lon) and -180 <= lon <= 180


def is_valid_ip(ip):
    try:
        ipaddress.ip_address(str(ip))
        return True
    except ValueError:
        return False


def is_network_address(ip):
    """Valid IP ending in .0, e.g. 13.32.32.0 (suspicious, not invalid)."""
    return is_valid_ip(ip) and str(ip).endswith(".0")


def device_id_type(device_id):
    """Return 'MAC', 'UUID' or 'invalid'."""
    device_id = str(device_id)
    if MAC_RE.match(device_id):
        return "MAC"
    if UUID_RE.match(device_id):
        return "UUID"
    return "invalid"


def find_issues(row):
    """List the data-quality problems of one transaction ('' if none)."""
    issues = []
    if not is_valid_lat(row["latitude"]):
        issues.append("latitude out of range")
    if not is_valid_lon(row["longitude"]):
        issues.append("longitude out of range")
    if not is_valid_ip(row["ip_address"]):
        issues.append("invalid IP")
    if is_network_address(row["ip_address"]):
        issues.append("IP is a network address (.0)")
    if device_id_type(row["device_id"]) == "invalid":
        issues.append("malformed device ID")
    return "; ".join(issues)


def run_all_checks(df):
    """Return a copy of df with a 'dq_issues' column."""
    df = df.copy()
    df["dq_issues"] = df.apply(find_issues, axis=1)
    return df