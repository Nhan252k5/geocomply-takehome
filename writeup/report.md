# Write-up

## Part 1 — Read the evidence

### 1.1 Verdicts

**Method.** For every transaction I compared six signals: device (usual or new, and whether another customer used it), GPS location, IP address, implied speed from the previous transaction, amount and vendor, and what the customer told us. All signals come from `notebooks/part1_evidence.ipynb`. I ranked them before using them:

| Strength | Signals |
|---|---|
| Strong | A device also used on another customer's account; a new device plus a far-away location plus a link to other fraud |
| Medium | A new device on its own; a card-testing pattern (small charges, then a large one); a location that recurs across customers; an IP range shared with known fraud |
| Weak | One shared IP (VPN exit nodes are shared by many people); a foreign IP; an unusual hour |
| Not used | Any field that fails the data-quality checks |

Confidence is **High** when at least one strong signal exists and nothing points the other way, **Medium** when several weaker signals agree, and **Low** when signals conflict or the key field is broken. Low confidence is reported as *can't tell*.

**Result.** The full table for all 21 transactions is in the [Appendix](appendix_verdicts.md).

| Customer | Fraud | Legit | Can't tell | Fraud amount (VND) |
|---|---|---|---|---|
| Thao | #2–#8, #10 | #1 | #9 | 22.2M (+5.0M undecided) |
| Minh | none | #11–#15 | none | 0 |
| Lan | #17–#20 | #16, #21 | none | 4.84M |

- **Thao's account was taken over.** Only #1 matches her normal pattern. Eight transactions come from six new devices, at locations from Washington, D.C. to Ukraine and Melbourne. The device in #2 and #8 is the same device used on Lan's account. **#9 is "can't tell":** its GPS is about 1 km from her home (#1), but it uses a new device, it is her largest amount, and its IP is invalid. To decide it, I would ask Thao whether she changed phones and check the OTP / 3-D Secure log.
- **Minh's transactions are all legitimate.** He uses his usual device every time, and every trip is physically possible (Singapore → Tokyo at 509 km/h is one flight). His IP stays the same across two countries, which fits the company VPN we were told about.
- **Lan's card was tested, then used.** Three Steam charges of 10k–20k VND within five minutes (#17–#19) are a card test, followed by the 4.8M VND Apple charge (#20). Lan disputed only #20, so a label based on customer reports misses three fraud transactions.
- **Impossible travel marks a pair, not a culprit.** Lan #21 is flagged at 1,169 km/h only because #20, just before it, was made from Washington. #21 itself is legitimate.

**Data errors.** I separated *invalid* values (cannot be true) from *suspicious* ones (valid but implausible). I treated neither as evidence of fraud. I dropped the field and checked whether the verdict held without it.

| # | Value | Type | Changes verdict? |
|---|---|---|---|
| 7 | Latitude −92.25 | Invalid | No: still fraud on device, IP and vendor |
| 9 | IP `156.33.341.9` | Invalid | **Yes:** without the IP, #9 moves to *can't tell* |
| 3 | IP `13.32.32.0` (network address) | Suspicious | No: device and location carry the verdict |
| 6 | Coordinates in the South Pacific Ocean | Suspicious | No: location ignored, device evidence remains |
| 3, 5, 8, 17–20 | Coordinates of the White House | Suspicious: likely spoofed GPS | No: location not trusted, verdicts rest on devices |

### 1.2 Connections

### 1.3 Code

## Part 2 — Detection design

## Part 3 — AI investigation agent

## Assumptions

- All timestamps are Vietnam time (GMT+7), as the case states, wherever the transaction took place.
- Values that look wrong in the PDF were kept as given, so the data-quality checks can detect them.
- Implied speed above 900 km/h (cruising speed of a commercial jet) is treated as impossible travel.
- When a transaction has invalid coordinates, distance is measured from the customer's last transaction with valid coordinates.
- Fraud amounts count only transactions with a *fraud* verdict; *can't tell* amounts are shown separately.
- The appendix is not counted in the 3-page limit.

## How I used AI tools
