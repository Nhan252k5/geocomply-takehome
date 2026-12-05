# Write-up

## Part 1 — Read the evidence

### 1.1 Verdicts

**Method.** For every transaction I compared six signals: device (usual or new, and whether another customer used it), GPS location, IP address, implied speed from the previous transaction, amount and vendor, and what the customer told us. All signals come from `notebooks/part1_evidence.ipynb`. I ranked them before using them:

| Strength | Signals |
|---|---|
| Strong | The same device used in a transaction that another customer disputed; the same device and session as a disputed transaction |
| Medium | A new device; a card-testing pattern (small charges, then a large one); landmark coordinates that recur across customers (likely spoofed GPS); impossible travel, which marks a pair of transactions and not the culprit |
| Weak | One shared IP (VPN exit nodes are shared by many people); IP addresses with a similar numerical prefix (no ownership or geolocation data to confirm a link); a far-away GPS location on its own (GPS can be spoofed); an unusual vendor or amount |
| Not used | Any field that fails the data-quality checks |

**Verdict rules.** An unusual signal is a reason to investigate, not proof of fraud.
- **Fraud** only when the transaction is tied to a disputed transaction by strong evidence.
- **Legit** when it matches the customer's usual device and location and has no link to fraud.
- **Can't tell** for everything else. For these rows I state which way the evidence leans and what would decide it.

Confidence is **High** when a strong signal exists and nothing points the other way, **Medium** when the evidence is good but indirect, and **Low** when signals conflict or the key field is broken.

**Result.** The full table for all 21 transactions is in the [Appendix](appendix_verdicts.md).

| Customer | Fraud | Legit | Can't tell | Amount (VND) |
|---|---|---|---|---|
| Thao | #2, #8 | #1 | #3–#7, #10 (lean fraud); #9 (split) | 4.0M fraud; 18.2M lean fraud; 5.0M split |
| Minh | none | #11–#15 | none | 0 |
| Lan | #17–#20 | #16, #21 | none | 4.84M fraud |

- **Thao's account shows clear signs of takeover, but only two transactions can be proven.** #2 and #8 use the device that was also used for Lan's disputed charge (#20); #8 sits inside that same 19-minute session. The other seven come from six devices she has never used before, with locations that are implausible (Pacific Ocean), invalid (latitude −92) or likely spoofed (the White House). That is enough to suspect them, not to prove them: a new phone, a work laptop or a family member's device would look the same. Because Thao did not say which transactions are hers, the next step is to **send her #3–#7, #9 and #10 to confirm**, and check the OTP / 3-D Secure log and device-registration dates. #9 is the most open case: its GPS is about 1 km from her home (#1), but it uses a new device, it is her largest amount and its IP is invalid.
- **Minh's transactions are all legitimate.** He uses his usual device every time, and every trip is physically possible (Singapore → Tokyo at 509 km/h is one flight). The same IP in two countries is consistent with the company VPN we were told about.
- **Lan's card was tested, then used.** Three Steam charges of 10k–20k VND within five minutes (#17–#19) are a card test, followed by the 4.8M VND Apple charge (#20). All four use the same device and the same session as the charge Lan disputed. Lan disputed only #20, so a label based on customer reports misses three fraud transactions.
- **Impossible travel marks a pair, not a culprit.** Lan #21 is flagged at 1,169 km/h only because #20, just before it, was made from Washington. #21 itself is legitimate.

**Data errors.** I separated *invalid* values (cannot be true) from *suspicious* ones (valid but implausible). I treated neither as evidence of fraud. I dropped the field and checked whether the verdict held without it.

| # | Value | Type | Changes verdict? |
|---|---|---|---|
| 7 | Latitude −92.25 | Invalid | No: stays *can't tell* (new device only) |
| 9 | IP `156.33.341.9` | Invalid | **Yes:** without the IP, the evidence is split |
| 3 | IP `13.32.32.0` (network address) | Suspicious | No: stays *can't tell* |
| 6 | Coordinates in the South Pacific Ocean | Suspicious | No: location ignored, stays *can't tell* |
| 3, 5, 8, 17–20 | Coordinates of the White House | Suspicious: likely spoofed GPS | No: location is not trusted; fraud verdicts rest on the shared device |

### 1.2 Connections

### 1.3 Code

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
