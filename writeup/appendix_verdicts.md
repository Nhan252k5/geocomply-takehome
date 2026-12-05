# Appendix A — Part 1 verdict table

Evidence for every row comes from `notebooks/part1_evidence.ipynb`. "Ring device" means `A8:20:66:58:8D:41`, the device used on both Thao's and Lan's accounts, including Lan's disputed charge (#20).

**Verdict rules.** *Fraud* only when strong evidence ties the transaction to a disputed transaction. *Legit* when it matches the customer's usual device and location with no link to fraud. *Can't tell* otherwise, with the direction the evidence leans and what would decide it.

**Note on IP addresses.** Some IP addresses share a similar numerical prefix with other suspicious transactions, but no verified network ownership or IP geolocation information is available. A similar prefix is therefore treated as weak evidence only, and no verdict depends on it. For the same reason, the table does not say where an IP is located.

| # | Customer | Verdict | Confidence | Key evidence (and what would decide it) | Data error? | Changes verdict? |
|---|---|---|---|---|---|---|
| 1 | Thao | Legit | High | Usual device, home location (Ho Chi Minh City) | No | — |
| 2 | Thao | Fraud | Medium | Ring device, which was later used for Lan's disputed charge. Medium, not High: #2 is two weeks before that session, and its GPS (Hai Phong) is in Vietnam | No | — |
| 3 | Thao | Can't tell (lean fraud) | Medium | New device `BC:3D…` (reused in #10); White House coordinates. Impossible travel from #2 adds little, because #2 is already fraud. No link to a disputed transaction. *Decide:* Thao's confirmation | IP is a network address; White House coordinates (both suspicious) | No |
| 4 | Thao | Can't tell (lean fraud) | Low | New device; GPS in Ukraine (could be spoofed). IP shared with Minh #15 (weak). *Decide:* Thao's confirmation, OTP log | No | — |
| 5 | Thao | Can't tell (lean fraud) | Medium | New iOS-style device (UUID); White House coordinates, the same likely-spoofed point as the ring's transactions. IP prefix similar to other suspicious transactions (weak). *Decide:* Thao's confirmation | White House coordinates (suspicious) | No |
| 6 | Thao | Can't tell (lean fraud) | Low | New device is the only usable signal. IP prefix similar to #4 (weak). *Decide:* Thao's confirmation | Coordinates in the Pacific Ocean (suspicious) | No: location ignored |
| 7 | Thao | Can't tell (lean fraud) | Low | New iOS-style device; luxury vendor (weak). *Decide:* Thao's confirmation, merchant delivery address | Latitude −92.25 (invalid) | No: GPS ignored |
| 8 | Thao | Fraud | High | Ring device, used between Lan's #19 (20:36) and #20 (20:50), inside the session that produced Lan's disputed charge | White House coordinates (suspicious) | No |
| 9 | Thao | Can't tell (split) | Low | For: GPS about 1 km from #1 (home). Against: new device, largest amount (5M VND). Speed from #8 does not decide it, because #8 is the fraud. *Decide:* did Thao change phones; OTP log; raw IP from source logs | IP `156.33.341.9` (invalid) | **Yes:** without the IP, evidence is split |
| 10 | Thao | Can't tell (lean fraud) | Medium | Same device as #3; GPS in Melbourne. IP prefix similar to other suspicious transactions (weak). Its verdict should follow #3's. *Decide:* Thao's confirmation | No | — |
| 11 | Minh | Legit | High | Usual device, home location; same IP as #14 | No | — |
| 12 | Minh | Legit | High | Usual device; 91 km/h from #11; airport vendor; IP consistent with the company VPN he told us about | No | — |
| 13 | Minh | Legit | High | Usual device; 509 km/h from #12 (one flight); same IP as #12 in another country, consistent with a VPN | No | — |
| 14 | Minh | Legit | High | Usual device, home location; same IP as #11 | No | — |
| 15 | Minh | Legit | Medium | Usual device, home location, small amount. Only flag: IP shared with Thao #4, two days earlier (weak) | No | — |
| 16 | Lan | Legit | High | Usual device, home location (Hanoi); same IP as #21 | No | — |
| 17 | Lan | Fraud | High | Ring device; first of three small Steam charges (card test), in the same session as the disputed #20 | White House coordinates (suspicious) | No |
| 18 | Lan | Fraud | High | Ring device; card test, 2 minutes after #17 | White House coordinates (suspicious) | No |
| 19 | Lan | Fraud | High | Ring device; card test, 3 minutes after #18 | White House coordinates (suspicious) | No |
| 20 | Lan | Fraud | High | Disputed by Lan. Ring device; large charge right after the card test, 8 minutes after the same device was used on Thao's account (#8) | White House coordinates (suspicious) | No |
| 21 | Lan | Legit | High | Usual device, home location (Hanoi); same IP as #16. Impossible travel from #20 (1,169 km/h) is caused by #20 being fraud | No | — |


## Appendix B — Distance and implied speed, all transactions

Output of `add_distance_speed` in `src/features.py`. "From #" is the customer's previous transaction with valid coordinates. Speed above 900 km/h is flagged as impossible travel.

| # | Customer | From # | Distance (km) | Hours | Speed (km/h) | Impossible? |
|---|---|---|---|---|---|---|
| 1 | Thao | — | — | — | — | — (first transaction) |
| 2 | Thao | 1 | 1,119 | 73.95 | 15 | No |
| 3 | Thao | 2 | 13,362 | 8.77 | 1,524 | **Yes** |
| 4 | Thao | 3 | 7,866 | 98.67 | 80 | No |
| 5 | Thao | 4 | 7,866 | 134.57 | 58 | No |
| 6 | Thao | 5 | 9,552 | 22.58 | 423 | No |
| 7 | Thao | — | — | — | — | — (invalid latitude) |
| 8 | Thao | 6 | 9,552 | 71.45 | 134 | No |
| 9 | Thao | 8 | 14,478 | 13.27 | 1,091 | **Yes** |
| 10 | Thao | 9 | 6,710 | 113.97 | 59 | No |
| 11 | Minh | — | — | — | — | — (first transaction) |
| 12 | Minh | 11 | 1,089 | 11.92 | 91 | No |
| 13 | Minh | 12 | 5,298 | 10.42 | 509 | No |
| 14 | Minh | 13 | 4,321 | 134.75 | 32 | No |
| 15 | Minh | 14 | 0 | 73.58 | 0 | No |
| 16 | Lan | — | — | — | — | — (first transaction) |
| 17 | Lan | 16 | 13,345 | 296.18 | 45 | No |
| 18 | Lan | 17 | 0 | 0.03 | 0 | No |
| 19 | Lan | 18 | 0 | 0.05 | 0 | No |
| 20 | Lan | 19 | 0 | 0.23 | 0 | No |
| 21 | Lan | 20 | 13,345 | 11.42 | 1,169 | **Yes** |

## Appendix C — Core code

Short excerpts; the full files are in the repository.

**Data-quality checks** (`src/dq_checks.py`):

```python
def is_valid_lat(lat):
    return pd.notna(lat) and -90 <= lat <= 90

def is_valid_ip(ip):
    try:
        ipaddress.ip_address(str(ip))     # rejects any octet above 255
        return True
    except ValueError:
        return False

def is_network_address(ip):
    return is_valid_ip(ip) and str(ip).endswith(".0")
```

**Distance and implied speed** (`src/features.py`):

```python
valid = df[ok]                                        # rows with valid lat/lon
prev = valid.groupby("customer")[["txn_id", "latitude", "longitude", "time_gmt7"]].shift(1)
hours = (valid["time_gmt7"] - prev["time_gmt7"]).dt.total_seconds() / 3600
dist = haversine_km(prev["latitude"], prev["longitude"], valid["latitude"], valid["longitude"])
df["speed_kmh"] = (dist / hours).round(0)
df["impossible_travel"] = df["speed_kmh"] > 900
```

**Devices used by more than one customer** (`sql/shared_devices.sql`):

```sql
SELECT Device_id                           AS device_id,
       COUNT(DISTINCT Customer)            AS n_customers,
       string_agg(DISTINCT Customer, ', ') AS customers,
       list(txn_id ORDER BY Time_gmt7)     AS txn_ids,
       MIN(Time_gmt7) AS first_seen, MAX(Time_gmt7) AS last_seen
FROM read_csv_auto('data/transactions.csv')
GROUP BY Device_id
HAVING COUNT(DISTINCT Customer) > 1;
```
