# Write-up

## Part 1 — Read the evidence

### 1.1 Verdicts

**Method.** For every transaction I compared six signals: device (usual or new, and whether another customer used it), GPS location, IP address, implied speed from the previous transaction, amount and vendor, and what the customer told us. All signals come from `notebooks/part1_evidence.ipynb`. I ranked them before using them:

| Strength | Signals |
|---|---|
| Strong | The same device used in a transaction that another customer disputed; the same device and session as a disputed transaction |
| Medium | A new device; a card-testing pattern (small charges, then a large one); landmark coordinates that recur across customers (likely spoofed GPS); impossible travel, which marks a pair of transactions and not the culprit |
| Weak | One shared IP (VPN exit nodes are shared by many people); IP addresses with a similar numerical prefix (no ownership or geolocation data to confirm a link); a far-away GPS location on its own (GPS can be spoofed); an unusual vendor or amount |
| Not used | Any field with an *invalid* value (fails the data-quality checks) |

**Verdict rules.** An unusual signal is a reason to investigate, not proof of fraud.
- **Fraud** only when the transaction is tied to a disputed transaction by strong evidence.
- **Legit** when it matches the customer's usual device and location and has no link to fraud.
- **Can't tell** for everything else. For these rows I state which way the evidence leans and what would decide it.

Confidence is **High** when a strong signal exists and nothing points the other way, **Medium** when the evidence is good but indirect, and **Low** when signals conflict or the key field is broken.

**Result.** The full table for all 21 transactions is in [Appendix A](appendix_verdicts.md).

| Customer | Fraud | Legit | Can't tell | Amount (VND) |
|---|---|---|---|---|
| Thao | #2, #8 | #1 | #3–#7, #10 (lean fraud); #9 (split) | 4.0M fraud; 18.2M lean fraud; 5.0M split |
| Minh | none | #11–#15 | none | 0 |
| Lan | #17–#20 | #16, #21 | none | 4.84M fraud |

- **Thao's account shows clear signs of takeover, but only two transactions can be proven.** #2 and #8 use the device that was also used for Lan's disputed charge (#20); #8 sits inside that same 19-minute session. The other seven use six devices she had never used before, and several of their locations are implausible (#6, Pacific Ocean), invalid (#7, latitude −92) or likely spoofed (#3, #5, White House). That is enough to suspect them, not to prove them: a new phone, a work laptop or a family member's device would also show up as a new device. Because Thao did not say which transactions are hers, the next step is to **send her #3–#7, #9 and #10 to confirm**, and check the OTP / 3-D Secure log and device-registration dates. #9 is the most open case: its GPS is about 1 km from her home (#1), but it uses a new device, it is her largest amount and its IP is invalid.
- **Minh's transactions are all legitimate.** He uses his usual device every time, and every trip is physically possible (Singapore → Tokyo at 509 km/h is one flight). The same IP in two countries is consistent with the company VPN we were told about.
- **Lan's card was tested, then used.** Three Steam charges of 10k–20k VND within five minutes (#17–#19) are a card test, followed by the 4.8M VND Apple charge (#20). All four come from the same device in one 19-minute session, and the last one is the charge Lan disputed. Lan disputed only #20, so a label based on customer reports misses three fraud transactions.
- **Impossible travel marks a pair, not a culprit.** Lan #21 is flagged at 1,169 km/h only because #20, just before it, carries Washington coordinates. #21 itself is legitimate.

**Data errors.** I separated *invalid* values (cannot be true) from *suspicious* ones (valid but implausible). An invalid value is dropped, and I checked whether the verdict holds without it. A suspicious value is never trusted as a real location; the only thing I use is the pattern of the same suspicious value recurring across accounts (the White House point, a medium signal).

| # | Value | Type | Changes verdict? |
|---|---|---|---|
| 7 | Latitude −92.25 | Invalid | No: stays *can't tell* without GPS (new device, luxury vendor) |
| 9 | IP `156.33.341.9` | Invalid | **Yes:** without the IP, the evidence is split |
| 3 | IP `13.32.32.0` (network address) | Suspicious | No: stays *can't tell* |
| 6 | Coordinates in the South Pacific Ocean | Suspicious | No: location ignored, stays *can't tell* |
| 3, 5, 8, 17–20 | Coordinates of the White House | Suspicious: likely spoofed GPS | No: location is not trusted; fraud verdicts rest on the shared device |

### 1.2 Connections

**Thao and Lan are linked; Minh most likely is not.** One caution first: GeoTech pulled these three customers *because* they were flagged in the same month, so being in September 2020 together is a selection effect, not a link.

| Link | Between | Strength | Why |
|---|---|---|---|
| Same device `A8:20:66:58:8D:41` | Thao #2, #8 and Lan #17–#20 | **Strong** | On Sep 19 the device alternates between the two accounts within 19 minutes (Lan 20:31–20:36, Thao 20:42, Lan 20:50), and one of those transactions is Lan's dispute. Even if the ID were spoofed, the same spoofed ID in the same session points to the same actor or tool. |
| Same landmark GPS (White House) | Thao #3, #5, #8 and Lan #17–#20 | Medium | The same likely-fake location on both accounts suggests the same tooling. But a default or fake GPS value could be used by unrelated fraudsters too. |
| Similar IP prefix (`156.33.24x.x`) | Thao and Lan | Weak | Similar numbers only; no ownership or geolocation data to show they are the same network. |
| Same IP `173.166.164.121` | Thao #4 and Minh #15 | Weak | One address, used less than three days apart (Sep 10 and Sep 12). VPN exit nodes are shared by many people. #4 is itself unproven (*can't tell*), and Minh's device and location in #15 are normal. |

**Conclusion.** Thao and Lan were hit by the same actor, or at least the same tool. This rests on one strong link, the shared device. Minh is connected only by one shared IP, which is not enough to call his case related.

**Was the bank right to freeze Minh's card? Probably not, on the evidence we have.** All five of his transactions use his usual device, every trip is physically possible, and he had told the bank he travels and uses a company VPN. A foreign or VPN IP is a reason for **step-up verification** (OTP or a call), not a freeze. Two things I cannot tell from the data, and would ask the bank:
- **What triggered the freeze.** If the trigger was the IP shared with Thao #4, it was a weak link to a transaction that is itself unproven.
- **When the freeze happened.** The card was frozen on Sep 12, yet #15 was processed at 23:50 that day. Either the freeze came later that night, or a timestamp is wrong.

**Action.** Block device `A8:20:66:58:8D:41` and search every other account for it. It has already been used on two customers.

### 1.3 Code

All Part 1 numbers above come from this code. Run `python -m pytest -q` and open `notebooks/part1_evidence.ipynb` (see README). The core code is reproduced in [Appendix C](appendix_verdicts.md#appendix-c--core-code).

| File | What it does |
|---|---|
| `src/load.py` | Reads the CSVs, normalises column names, parses times as GMT+7, sorts by customer and time |
| `src/dq_checks.py` | Flags invalid latitude/longitude, invalid IPs, IPs ending in `.0`, malformed device IDs |
| `src/features.py` | Haversine distance and implied speed from the customer's previous transaction with valid coordinates |
| `sql/shared_devices.sql` | DuckDB query: devices used by more than one customer |
| `tests/` | 8 unit tests, including the data-quality checks on the case data |

**Data-quality checks** (`src/dq_checks.py`). Output: exactly three transactions are flagged.

| # | Customer | Latitude | IP address | Issue |
|---|---|---|---|---|
| 3 | Thao | 38.8977 | 13.32.32.0 | IP is a network address (.0) |
| 7 | Thao | −92.2534 | 98.139.212.180 | latitude out of range |
| 9 | Thao | 10.7728 | 156.33.341.9 | invalid IP |

**Distance and implied speed** (`src/features.py`). Rows with invalid coordinates are left out first, so each row is compared with the previous *valid* one. Output (selected rows; all 21 are in [Appendix B](appendix_verdicts.md#appendix-b--distance-and-implied-speed-all-transactions)):

| # | Customer | From # | Distance (km) | Hours | Speed (km/h) | Impossible? |
|---|---|---|---|---|---|---|
| 3 | Thao | 2 | 13,362 | 8.77 | 1,524 | **Yes** |
| 8 | Thao | 6 | 9,552 | 71.45 | 134 | No (#7 skipped: invalid latitude) |
| 9 | Thao | 8 | 14,478 | 13.27 | 1,091 | **Yes** |
| 12 | Minh | 11 | 1,089 | 11.92 | 91 | No |
| 13 | Minh | 12 | 5,298 | 10.42 | 509 | No |
| 21 | Lan | 20 | 13,345 | 11.42 | 1,169 | **Yes** |

**Shared devices** (`sql/shared_devices.sql`, DuckDB). One device is used by more than one customer:

| device_id | n_customers | customers | txn_ids | first_seen | last_seen |
|---|---|---|---|---|---|
| A8:20:66:58:8D:41 | 2 | Thao, Lan | 2, 17, 18, 19, 8, 20 | 2020-09-05 20:40 | 2020-09-19 20:50 |

**Tests:** `8 passed`. One test runs the checks on the case data and asserts that exactly #3, #7 and #9 are flagged. Two tests cover speed: Lan #21 is impossible travel from #20, and #8 is compared with #6 because #7's latitude is invalid.

**How the output supports the answers.** The DQ table gives the data-error table in 1.1. The speed table shows that Minh's trips are feasible (1.2) and that impossible travel flags the legitimate #21. The SQL result is the strong Thao–Lan link in 1.2.

## Part 2 — Detection design

## Part 3 — AI investigation agent

## Assumptions

- All timestamps are Vietnam time (GMT+7), as the case states, wherever the transaction took place.
- Values that look wrong in the PDF were kept as given, so the data-quality checks can detect them.
- Implied speed above 900 km/h (cruising speed of a commercial jet) is treated as impossible travel.
- Distance and speed are measured from the customer's **previous transaction with valid coordinates**, which is not necessarily the immediately preceding transaction. Example: #7 has an invalid latitude, so #8 is compared with #6.
- Amounts are reported by verdict: *fraud*, *can't tell (lean fraud)* and *can't tell (split)* are shown separately, never added together.
- "Vietnamese IP" or IP location is never claimed: no IP geolocation or ownership data is available.
- The appendix is not counted in the 3-page limit.

## How I used AI tools
