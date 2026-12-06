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

**Result.** The full table for all 21 transactions is in [Appendix A](appendix_verdicts.md#appendix-a--part-1-verdict-table).

| Customer | Fraud | Legit | Can't tell | Amount (VND) |
|---|---|---|---|---|
| Thao | #2, #8 | #1 | #3–#7, #10 (lean fraud); #9 (split) | 4.0M fraud; 18.2M lean fraud; 5.0M split |
| Minh | none | #11–#15 | none | 0 |
| Lan | #17–#20 | #16, #21 | none | 4.84M fraud |

- **Thao's account shows clear signs of takeover, but only two transactions can be proven.** #2 and #8 use the device that was also used for Lan's disputed charge (#20); #8 sits inside that same 19-minute session. The other seven use six devices she had never used before, and several of their locations are implausible (#6, Pacific Ocean), invalid (#7, latitude −92) or likely spoofed (#3, #5, White House). That is enough to suspect them, not to prove them: a new phone, a work laptop or a family member's device would also show up as a new device. Because Thao did not say which transactions are hers, the next step is to **send her #3–#7, #9 and #10 to confirm**, and check the OTP / 3-D Secure log and device-registration dates. #9 is the most open case: its GPS is about 1 km from her home (#1), but it uses a new device, it is her largest amount and its IP is invalid.
- **Minh's transactions are all legitimate.** He uses his usual device every time, and every trip is physically possible (Singapore → Tokyo at 509 km/h is one flight). The same IP in two countries is consistent with the company VPN we were told about.
- **Lan's card was tested, then used.** Three Steam charges of 10k–20k VND within five minutes (#17–#19) are a card test, followed by the 4.8M VND Apple charge (#20). All four come from the same device in one 19-minute session, and the last one is the charge Lan disputed. Lan disputed only #20, so a label based on customer reports misses three fraud transactions.
- **Impossible travel marks a pair, not a culprit.** Lan #21 is flagged at 1,169 km/h only because #20, just before it, carries Washington coordinates. #21 itself is legitimate.

**Data errors.** Invalid values (#7 latitude −92.25, #9 IP `156.33.341.9`) are dropped. Suspicious values (#3 IP ending in `.0`, #6 Pacific Ocean coordinates, the White House coordinates) are never trusted as a location. Only #9 changes verdict, to *can't tell*. Details in [Appendix B](appendix_verdicts.md#appendix-b--data-errors-and-their-effect-on-verdicts).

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

All Part 1 numbers above come from this code. Run `python -m pytest -q` and open `notebooks/part1_evidence.ipynb` (see README). The core code is reproduced in [Appendix E](appendix_verdicts.md#appendix-e--core-code).

| File | What it does |
|---|---|
| `src/load.py` | Reads the CSVs, normalises column names, parses times as GMT+7, sorts by customer and time |
| `src/dq_checks.py` | Flags invalid latitude/longitude, invalid IPs, IPs ending in `.0`, malformed device IDs |
| `src/features.py` | Haversine distance and implied speed from the customer's previous transaction with valid coordinates |
| `sql/shared_devices.sql` | DuckDB query: devices used by more than one customer |
| `tests/` | 8 test cases for Part 1 (5 data-quality, 3 distance/speed); 19 in the repository with Part 2 |

**Output.** The checks flag exactly #3, #7 and #9. Impossible travel is flagged for #3, #9 and #21, while Minh's trips are feasible (91 and 509 km/h). The SQL query finds one device, `A8:20:66:58:8D:41`, used by both Thao (#2, #8) and Lan (#17–#20). Full output in [Appendix C](appendix_verdicts.md#appendix-c--part-1-code-output).

**Tests:** the 8 Part 1 test cases pass (`19 passed` for the whole repository). One test runs the checks on the case data and asserts that exactly #3, #7 and #9 are flagged. Two tests cover speed: Lan #21 is impossible travel from #20, and #8 is compared with #6 because #7's latitude is invalid.

**How the output supports the answers.** The data-quality flags are the data errors in 1.1. The speed results show that Minh's trips are feasible (1.2) and that impossible travel flags the legitimate #21. The shared device is the strong Thao–Lan link in 1.2.

## Part 2 — Detection design

All numbers come from `src/signals.py` and `notebooks/part2_detection.ipynb` (11 test cases in `tests/test_signals.py`, including checks that impossible inputs are rejected).

### 2.1 Choose a rule

**Deploy Rule B for the analyst queue. Do not send Rule A to analysts.**

| Rule | Precision | Recall | Fits 300 reviews? | Expected fraud caught per day (random review) |
|---|---|---|---|---|
| A | 150 / 1,500 = **10%** | 150 / 200 = **75%** | No: 5× the budget | About **30** (300 × 10%), i.e. 15% recall |
| B | 90 / 250 = **36%** | 90 / 200 = **45%** | Yes: 50 slots spare | **90**, i.e. 45% recall |

Rule A's 75% recall exists only on paper: analysts can look at one flag in five. Rule B catches three times as much fraud with the same team.

*Assumption:* when a rule flags more than 300, analysts pick 300 flags **at random**, so the catch is an *expected* value (300 × precision). In practice analysts would sort by risk score and catch more than 30 from Rule A; random review is the baseline when no score is available, and the comparison with B would need A's score distribution.

**Both?** The overlap is not given, but both rules draw from the same 200 fraud cases, so they must share **at least 40** (150 + 90 − 200). Flags raised only by A therefore have a precision of about **4–9%**. Spending B's 50 spare slots on random A-only flags adds only **2–4 fraud cases a day**. So I would use A in one of two ways, not as a review queue:
- as a **ranked** source for the 50 spare slots, if A's flags come with a risk score; or
- as a trigger for **step-up verification** (OTP), which costs no analyst time. The cost is friction on about 1,350 flagged transactions a day that are **not confirmed as fraud** (1,500 − 150). Not all of them are genuine, since some fraud is never reported, but many will be legitimate customers such as VPN users like Minh.

**Missing information that could change this answer:**
- The real overlap between A and B, in flags and in fraud.
- The **money** at stake. B targets large amounts and may stop more loss than its case count suggests.
- What a flag does: block, review or step-up. Also the cost of a false positive (a frozen card, as with Minh).
- Whether one month is representative.
- For A, the quality of IP geolocation. We had none in Part 1, so Rule A could not even be computed on the case data.

**How "confirmed fraud" from customer reports can mislead (Part 1):**
- **Small fraud goes unreported.** Lan did not report the card test (#17–#19). The true number of fraud cases is therefore above 200, and unreported fraud that a rule *did* flag is counted against it as a false positive.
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

**Rule B on the case data** flags **none** of the 21 transactions ([Appendix D](appendix_verdicts.md#appendix-d--rule-b-on-the-case-data)). Thao's amounts rise slowly, and Lan's card test makes the device familiar before the 4.8M VND charge (#20), under the default reading *first_seen* (device never seen in the customer's history). Steady amounts and a warm-up charge are how a fraud ring would beat B.

### 2.2 Add a signal: a device used by another customer recently

**Signal.** Flag a transaction if its device was used by a **different customer in the previous 30 days** (`shared_device_flag` in `src/signals.py`). It uses only past data, so it can run in real time. Neither rule sees it: A compares IP with GPS, and B looks only at the customer's own history.

| Check | Question it asks | Lan #20 |
|---|---|---|
| Rule B (`first_seen`) | Is this device new **for this customer**? | **Missed**: the device was already in Lan's history from the card test (#17) |
| Shared-device signal | Was this device used by **another customer** recently? | **Flagged**: the same device was used on Thao's account (#2 and, 8 minutes earlier, #8) |

This is the key difference: a fraudster can make a device look familiar to one account by warming it up, but the same device ID still links it to the other accounts it touched, unless the fraudster changes the ID for every victim (see below).

**On the case data** it flags Thao #8 and Lan #17–#20, including the disputed #20. It cannot flag Thao #2, the first account the device touched. A 7-day window misses Lan #17–#19, because the device's previous use (Thao #2) was 14 days earlier.

**When it would flag an innocent customer:**
- Family members or colleagues sharing a phone or laptop; shop kiosks.
- A second-hand phone after resale.
- **Default or colliding device IDs.** Since Android 6, apps that read the MAC address get the same placeholder, `02:00:00:00:00:00`, on every phone. If that value reached the device-ID field, thousands of strangers would "share" one device. Known placeholder IDs must be excluded.

**How a fraud ring would adapt:** use a fresh or spoofed device ID for each victim (emulators, device farms). Countermeasures: a device fingerprint built from many attributes instead of one ID, and the other cross-account pattern from Part 1, the same fake GPS point (the White House) recurring on different accounts.

## Part 3 — AI investigation agent

## Assumptions

- All timestamps are Vietnam time (GMT+7), as the case states, wherever the transaction took place.
- Values that look wrong in the PDF were kept as given, so the data-quality checks can detect them.
- Implied speed above 900 km/h (cruising speed of a commercial jet) is treated as impossible travel.
- Part 2: when a rule flags more than analysts can review, they are assumed to review a random subset; caught fraud is then an expected value. Rule B's "new device" is read as *first seen in the customer's history* unless stated otherwise.
- Distance and speed are measured from the customer's **previous transaction with valid coordinates**, which is not necessarily the immediately preceding transaction. Example: #7 has an invalid latitude, so #8 is compared with #6.
- Amounts are reported by verdict: *fraud*, *can't tell (lean fraud)* and *can't tell (split)* are shown separately, never added together.
- "Vietnamese IP" or IP location is never claimed: no IP geolocation or ownership data is available.
- The appendix is not counted in the 3-page limit.

## How I used AI tools
