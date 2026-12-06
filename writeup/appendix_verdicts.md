# Appendices

## Appendix A — Part 1 verdict table

Evidence for every row comes from `notebooks/part1_evidence.ipynb`. "Ring device" means `A8:20:66:58:8D:41`, the device used on both Thao's and Lan's accounts, including Lan's disputed charge (#20).

**Verdict rules.** *Fraud* only when strong evidence ties the transaction to a disputed transaction: the same device within the same short transaction sequence (here, one 19-minute window). The data has no session ID, so the time window stands in for one. *Legit* when it matches the customer's usual device and location with no link to fraud. *Can't tell* otherwise, with the direction the evidence leans and what would decide it.

**Note on IP addresses.** Some IP addresses share a similar numerical prefix with other suspicious transactions, but no verified network ownership or IP geolocation information is available. A similar prefix is therefore treated as weak evidence only, and no verdict depends on it. For the same reason, the table does not say where an IP is located.

| # | Customer | Verdict | Confidence | Key evidence (and what would decide it) | Data error? | Changes verdict? |
|---|---|---|---|---|---|---|
| 1 | Thao | Legit | High | Usual device, home location (Ho Chi Minh City) | No | — |
| 2 | Thao | Can't tell (lean fraud) | Medium | Ring device, later used in the 19-minute window that produced Lan's disputed charge. Not *fraud*: #2 is 14 days before that window, and nothing else ties it to the dispute (GPS in Hai Phong, Vietnam). *Decide:* Thao's confirmation, OTP log | No | — |
| 3 | Thao | Can't tell (lean fraud) | Medium | New device `BC:3D…` (reused in #10); White House coordinates. Impossible travel from #2 only shows #2 and #3 cannot both be Thao's. No link to a disputed transaction. *Decide:* Thao's confirmation | Valid IPv4 flagged by `.0` heuristic; White House coordinates (both suspicious) | No |
| 4 | Thao | Can't tell (lean fraud) | Low | New device; GPS in Ukraine (could be spoofed). IP shared with Minh #15 (weak). *Decide:* Thao's confirmation, OTP log | No | — |
| 5 | Thao | Can't tell (lean fraud) | Medium | New iOS-style device (UUID); White House coordinates, the same likely-spoofed point as the ring's transactions. IP prefix similar to other suspicious transactions (weak). *Decide:* Thao's confirmation | White House coordinates (suspicious) | No |
| 6 | Thao | Can't tell (lean fraud) | Low | New device is the only usable signal. IP prefix similar to #4 (weak). *Decide:* Thao's confirmation | Coordinates in the Pacific Ocean (suspicious) | No: location ignored |
| 7 | Thao | Can't tell (lean fraud) | Low | New iOS-style device; luxury vendor (weak). *Decide:* Thao's confirmation, merchant delivery address | Latitude −92.25 (invalid) | No: GPS ignored |
| 8 | Thao | Fraud | High | Ring device, used between Lan's #19 (20:36) and #20 (20:50), inside the same 19-minute window that produced Lan's disputed charge | White House coordinates (suspicious) | No |
| 9 | Thao | Can't tell (split) | Low | The invalid IP is dropped; the remaining evidence conflicts. For: GPS about 1 km from #1 (home). Against: new device, largest amount (5M VND). Speed from #8 does not decide it, because #8 is fraud. *Decide:* did Thao change phones; OTP log; raw IP from source logs | IP `156.33.341.9` (invalid) | No: made without the IP; the remaining evidence is split |
| 10 | Thao | Can't tell (lean fraud) | Medium | Same device as #3; GPS in Melbourne. IP prefix similar to other suspicious transactions (weak). Its verdict should follow #3's. *Decide:* Thao's confirmation | No | — |
| 11 | Minh | Legit | High | Usual device, home location; same IP as #14 | No | — |
| 12 | Minh | Legit | High | Usual device; 91 km/h from #11; airport vendor; IP consistent with the company VPN he told us about | No | — |
| 13 | Minh | Legit | High | Usual device; 509 km/h from #12 (one flight); same IP as #12 in another country, consistent with a VPN | No | — |
| 14 | Minh | Legit | High | Usual device, home location; same IP as #11 | No | — |
| 15 | Minh | Legit | Medium | Usual device, home location, small amount. Only flag: IP shared with Thao #4, two days earlier (weak) | No | — |
| 16 | Lan | Legit | High | Usual device, home location (Hanoi); same IP as #21 | No | — |
| 17 | Lan | Fraud | High | Ring device; first of three small Steam charges, a pattern consistent with card testing (not disputed by Lan), within the same 19-minute window as the disputed #20 | White House coordinates (suspicious) | No |
| 18 | Lan | Fraud | High | Ring device; small charge consistent with card testing, 2 minutes after #17 | White House coordinates (suspicious) | No |
| 19 | Lan | Fraud | High | Ring device; small charge consistent with card testing, 3 minutes after #18 | White House coordinates (suspicious) | No |
| 20 | Lan | Fraud | High | Disputed by Lan. Ring device; large charge right after three small charges (likely card testing), 8 minutes after the same device was used on Thao's account (#8) | White House coordinates (suspicious) | No |
| 21 | Lan | Legit | High | Usual device, home location (Hanoi); same IP as #16. Impossible travel from #20 (1,169 km/h) is caused by #20 being fraud | No | — |

## Appendix B — Data errors and their effect on verdicts

*Invalid* values cannot be true and are dropped; I then check whether the verdict holds without them. *Suspicious* values are valid but implausible; they are never trusted as a real location, and only their recurrence across accounts is used as a signal.

| # | Value | Type | Changes verdict? |
|---|---|---|---|
| 7 | Latitude −92.25 | Invalid | No: stays *can't tell* without GPS (new device, luxury vendor) |
| 9 | IP `156.33.341.9` | Invalid | No: the verdict is made without the IP. What remains conflicts (GPS near home; new device, largest amount), so *can't tell (split)*. A valid IP from source logs could settle it |
| 3 | IP `13.32.32.0` (valid IPv4, flagged by `.0` heuristic) | Suspicious | No: stays *can't tell* |
| 6 | Coordinates in the South Pacific Ocean | Suspicious | No: location ignored, stays *can't tell* |
| 3, 5, 8, 17–20 | Coordinates of the White House | Suspicious: likely spoofed GPS | No: location is not trusted; fraud verdicts rest on the shared device |

## Appendix C — Part 1 code output

### C.1 Data-quality checks (`src/dq_checks.py`)

Exactly three transactions are flagged.

| # | Customer | Latitude | IP address | Issue |
|---|---|---|---|---|
| 3 | Thao | 38.8977 | 13.32.32.0 | valid IPv4 flagged by .0 heuristic |
| 7 | Thao | −92.2534 | 98.139.212.180 | latitude out of range |
| 9 | Thao | 10.7728 | 156.33.341.9 | invalid IP |

### C.2 Distance and implied speed, all transactions

Output of `add_distance_speed` in `src/features.py`. "From #" is the customer's previous transaction with valid coordinates. Speed above 900 km/h is flagged as impossible travel. Impossible travel marks a **pair**, not a culprit: it flags Lan's legitimate #21 (1,169 km/h) only because #20 carries Washington coordinates.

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

### C.3 Devices used by more than one customer (`sql/shared_devices.sql`, DuckDB)

| device_id | n_customers | customers | txn_ids | first_seen | last_seen |
|---|---|---|---|---|---|
| A8:20:66:58:8D:41 | 2 | Thao, Lan | 2, 17, 18, 19, 8, 20 | 2020-09-05 20:40 | 2020-09-19 20:50 |

## Appendix D — Rule B on the case data

Rule B flags **none** of the 21 case transactions (`rule_b_flag` in `src/signals.py`, notebook section 2.1). Thao's amounts rise slowly (1M, 2M, 3M …), never above 3× her running average. For Lan, the result depends on what "new device" means, and the two readings are **different rules**, not equivalent:
- **first_seen** (used by default): the device has never appeared in the customer's history. The first small charge (#17) is the device's first use, so by #20 it is no longer new and #20 escapes.
- **not_usual**: the device is not the customer's usual device, however many times it was used before. Under this reading #20 is caught.

The case does not say which one GeoTech uses. Either way, steady amounts and a warm-up charge are how a fraud ring would beat B.

## Appendix E — Core code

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

def ends_in_dot_zero(ip):              # heuristic only: no subnet mask to prove a network address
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

## Appendix F — Extended notes

### F.1 Evidence strength and verdict rules (Part 1.1)

| Strength | Signals |
|---|---|
| Strong | The same device as a disputed transaction, within the same short transaction sequence (minutes apart; the data has no session ID) |
| Medium | The same device as a disputed transaction, but days or weeks apart (#2); a new device; a card-testing pattern (small charges, then a large one); landmark coordinates that recur across customers (likely spoofed GPS); impossible travel, which marks a pair of transactions and not the culprit |
| Weak | One shared IP (VPN exit nodes are shared by many people); IP addresses with a similar numerical prefix (no ownership or geolocation data to confirm a link); a far-away GPS location on its own (GPS can be spoofed); an unusual vendor or amount |
| Not used | Any field with an *invalid* value (fails the data-quality checks) |

**Verdict rules.** An unusual signal is a reason to investigate, not proof of fraud.
- **Fraud** only when the transaction is tied to a disputed transaction by strong evidence.
- **Legit** when it matches the customer's usual device and location and has no link to fraud.
- **Can't tell** for everything else. For these rows I state which way the evidence leans and what would decide it.

A verdict is a **classification under these rules, not a ground-truth label**. For example, Lan #17–#19 are classified as fraud because they sit in the same short sequence on the device linked to her disputed #20; that they were card testing is an inference, and they are not independently confirmed fraud.

Confidence is **High** when a strong signal exists and nothing points the other way, **Medium** when the evidence is good but indirect, and **Low** when signals conflict or the key field is broken. The agent in Part 3 uses the same High/Medium/Low scale instead of a probability, because no calibration data exists to give a number like 0.8 a meaning. After launch, the share of high-confidence verdicts that analysts overturn shows whether the labels mean what they claim.

### F.2 Minh's freeze in full (Part 1.2)

**Was the bank right to freeze Minh's card? Probably not, on the evidence we have.** All five of his transactions use his usual device, every trip is physically possible, and he had told the bank he travels and uses a company VPN. A foreign or VPN IP is a reason for **step-up verification** (OTP or a call), not a freeze. Two things I cannot tell from the data, and would ask the bank:
- **What triggered the freeze.** If the trigger was the IP shared with Thao #4, it was a weak link to a transaction that is itself unproven.
- **When the freeze happened.** The card was frozen on Sep 12, yet #15 was processed at 23:50 that day. Either the freeze came later that night, or a timestamp is wrong.

**Action.** Flag device `A8:20:66:58:8D:41` and investigate every account linked to it; it has already been used on two customers, who may both be victims. Consider a scoped, temporary restriction only after an analyst verifies the device ID (not a placeholder or shared value), assesses the potential impact on legitimate customers, and approves the action.

### F.3 Rule choice: missing information, label bias, monitoring (Part 2.1)

**Missing information that could change this answer:**
- The real overlap between A and B, in flags and in fraud.
- The **money** at stake. B targets large amounts and may stop more loss than its case count suggests.
- What a flag does: block, review or step-up. Also the cost of a false positive (a frozen card, as with Minh).
- Whether one month is representative.
- For A, the quality of IP geolocation. We had none in Part 1, so Rule A could not even be computed on the case data.

**How "confirmed fraud" from customer reports can mislead (Part 1):**
- **Small fraud goes unreported.** Lan did not report the small charges #17–#19, which look like card testing. The true number of fraud cases is therefore above 200, and unreported fraud that a rule *did* flag is counted against it as a false positive.
- **Customers are unsure.** Thao did not say which transactions were hers; seven of her ten stay *can't tell*.
- **Stopped fraud is never confirmed.** Minh's card was frozen and he never complained. A rule that blocks well produces fewer disputes, so it looks worse on these labels.
- **Big charges get noticed.** Rule B looks for large amounts, which customers are most likely to dispute, so part of B's precision may come from the labelling, not the rule.

**What this does to the numbers.** If the confirmed labels themselves are correct, unreported fraud among the flags can only be missing from the 150 and 90, so **measured precision is likely a lower bound**. **The direction of recall cannot be determined.** Unreported fraud enlarges the denominator (true fraud > 200), which pushes recall down, but some of that unreported fraud may already sit among the flags, which pushes it up. Without knowing how much unreported fraud each rule flags, I cannot say whether 75% and 45% are too high or too low.

**After deployment: how to check that Rule B works.**
- **Precision from analysts' verdicts, weekly.** Use the analysts' own decision on each reviewed flag, not only later customer disputes, so the measure does not wait for disputes or depend on who complains.
- **Missed fraud.** Track disputes on transactions B did *not* flag. Better, have analysts review a small **random sample of unflagged transactions** each week: it is the only unbiased way to estimate recall and to find fraud nobody reports.
- **Money, not only counts.** VND stopped versus VND lost to fraud B missed.
- **Workload and harm.** Flags per day against the 300 budget; complaints and step-up failures from genuine customers.
- **Drift and evasion.** Watch for the patterns from Part 1 that beat B: warm-up charges before a large one, and slowly rising amounts. A drop in B's catch while disputes stay level would suggest fraudsters have adapted.
- **Label delay.** Chargebacks can arrive weeks later, so a month's precision should be recomputed once its disputes have settled.

### F.4 Shared-device signal: false positives and adaptation (Part 2.2)

**When it would flag an innocent customer:**
- Family members or colleagues sharing a phone or laptop; shop kiosks.
- A second-hand phone after resale.
- **Default or colliding device IDs.** Since Android 6, apps that read the MAC address get the same placeholder, `02:00:00:00:00:00`, on every phone. If that value reached the device-ID field, thousands of strangers would "share" one device. Known placeholder IDs must be excluded.

**How a fraud ring would adapt:** use a fresh or spoofed device ID for each victim (emulators, device farms). Countermeasures: a device fingerprint built from many attributes instead of one ID, and the other cross-account pattern from Part 1, the same fake GPS point (the White House) recurring on different accounts.

### F.5 Sentence-by-sentence review of the agent's summary (Part 3.1)

| Sentence | Accept? | Why |
|---|---|---|
| "Verdict: FRAUD" | **Accept** | Directionally consistent with the evidence, as a verdict on **transaction #20**. It does not mean Lan committed fraud: she is likely the victim of an account takeover. |
| "(confidence 98%)" | Reject | No basis for the number, and none of the five supporting claims below holds up. |
| "made in Washington, D.C." | Reject as fact | The GPS is the White House point, which recurs on other fraud and is likely spoofed. We cannot say where #20 was made. |
| "at 8:50 PM local time, an unusual hour" | **Reject: wrong** | 20:50 is Vietnam time (GMT+7). In Washington (EDT, UTC−4) it is **09:50 AM**. Nothing in Lan's history defines an "unusual hour". |
| "Device … has never been seen on any account before" | **Reject: false** | The opposite is true and is the strongest evidence: the device was used on Thao's account (#2 on Sep 5; #8, 8 minutes earlier) and on Lan's own #17–#19. |
| "IP 156.33.242.9" | **Reject: wrong value** | #20's IP is `156.33.242.12`. `.9` belongs to Thao #8, so the agent mixed up records. |
| "is a known VPN address" | Reject | No IP-reputation data exists in the case. Unsupported. |
| "history of chargebacks" | **Reject: invented** | Lan disputed one transaction, this one. Disputing a fraud is what a victim does. |
| "block the device" | **Reject as an immediate action** | The device spans two customers who may both be victims. Flag it and escalate to an analyst, who decides whether to restrict it (the agent never acts). |
| "close the customer's account" | **Reject** | Lan is likely the victim. Investigate the disputed charge, then consider a refund (#20, and #17–#19 if confirmed) and a card reissue under GeoTech's policy; link the case to Thao's. |

**Verdict right, reasoning wrong.** The verdict is correct by luck: the same reasoning (foreign location, "VPN" IP, odd hour) would also convict Minh, who is legitimate. **Missing evidence:** the small charges #17–#19 on the same device (likely card testing); the cross-account link to Thao; Lan's normal transactions (#16, #21) on her usual device in Hanoi; and the fact that the GPS is unreliable.

### F.6 Grounding check on the agent's summary (Part 3.4)

**On the summary above:** "8:50 PM local" is contradicted by `compute_geo_time` (09:50 EDT). "Never seen on any account" is contradicted by `find_entity_links` (Thao #2, #8; Lan #17–#19). "IP 156.33.242.9" fails the value match against `get_transaction` (`.12`). "Known VPN" and "unusual hour" have no supporting output. "History of chargebacks" is contradicted by `get_customer_history` (one dispute). "Washington, D.C." is stated as fact while the location is flagged as suspicious. The 98% confidence fails, "close the account" is not an allowed action for a disputing customer, and "block the device" must be marked high-impact for analyst approval.

**What it could still miss:** correct facts with wrong logic ("VPN, so fraud"); evidence the agent left out, beyond the required checklist (the suspected card test is caught only if a tool reports it); errors in the tool data itself; and vague wording that cannot be matched to a value ("rarely", "recently").

## Appendix G — Agent flow diagram (Mermaid)

Same flow as Part 3.2; GitHub renders this block as a diagram.

```mermaid
flowchart TD
    A[Dispute: txn ID, customer, statement] --> B{Inputs complete?}
    B -- no --> H[needs_human]
    B -- yes --> C[Tools: transaction, history, geo-time, entity links, IP intel]
    C --> E{Tool failed or key field invalid?}
    E -- yes --> H
    E -- no --> F[LLM drafts; every claim cites a tool call]
    F --> G[Grounding check in code]
    G -- fail, one retry --> F
    G -- fails again --> H
    G -- pass --> I{Conflict, low confidence, or statement contradicts data?}
    I -- yes --> H
    I -- no --> J[Summary + recommended action]
    H --> K[Analyst decides; agent never acts]
    J --> K
```
