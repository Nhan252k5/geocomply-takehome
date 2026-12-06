# Account Takeover at GeoTech — Write-up

## Part 1 — Read the evidence

### 1.1 Verdicts

**Rules.** An anomaly is a reason to investigate, not proof. **Fraud** only when the same device ties a transaction to a disputed one within one short sequence (a 19-minute window; no session ID exists); **legit** when it matches the usual device and home; otherwise **can't tell**, with the direction it leans. Full table: [Appendix A](appendix_verdicts.md#appendix-a--part-1-verdict-table); evidence scale: [F.1](appendix_verdicts.md#f1-evidence-strength-and-verdict-rules-part-11).

| Customer | Fraud | Legit | Can't tell | Amount (VND) |
|---|---|---|---|---|
| Thao | #8 | #1 | #2–#7, #10 lean fraud; #9 split | 2.0M (+20.2M lean, 5.0M split) |
| Minh | — | #11–#15 | — | 0 |
| Lan | #17–#20 | #16, #21 | — | 4.84M fraud |

- **Thao: takeover, but only #8 is proven** (device of Lan's dispute, same 19-minute window). #2 used that device 14 days earlier: leans fraud. The other seven use six new devices and odd locations: suspicious, but a new phone looks the same; ask Thao, check OTP logs.
- **Minh: all legit.** Usual device; every trip feasible (Singapore → Tokyo, 509 km/h); one IP in two countries fits his company VPN.
- **Lan: likely card testing, then a larger unauthorized charge.** Three 10k–20k VND Steam charges in five minutes (#17–#19), then the disputed 4.8M VND (#20), one device. Only #20 was disputed; #17–#19 are *classified* fraud by the device-and-window rule, but card testing is an inference, not independently confirmed fraud.
- **Impossible travel marks a pair, not a culprit:** it flags Lan's legitimate #21 (1,169 km/h) because of #20's Washington coordinates.

**Data errors.** Invalid values (#7 latitude −92.25, #9 IP `156.33.341.9`) are dropped before any verdict; suspicious ones (#3's valid IPv4 ending in `.0`, a heuristic, not proof of a network address; #6 ocean; White House point) are not treated as reliable evidence. Without its IP, #9 still conflicts (GPS near home vs new device, largest amount): *split* ([Appendix B](appendix_verdicts.md#appendix-b--data-errors-and-their-effect-on-verdicts)).

### 1.2 Connections

GeoTech picked these customers because they were flagged in the same month, so the shared month is not a link.

- **Strong:** device `A8:20:66:58:8D:41`: Thao #2 (Sep 5), then Lan #17–#19, Thao #8, Lan #20 within 19 minutes on Sep 19.
- **Medium:** the same likely-spoofed GPS point (White House) on both accounts.
- **Weak:** similar IP prefixes `156.33.24x` (no ownership or geolocation data); one IP shared by Thao #4 and Minh #15, two days apart, with #4 itself unproven.

**Thao and Lan are linked by the same device, suggesting a common actor or tool; Minh most likely is unrelated.** **Was freezing Minh's card right? Probably not:** his own device, feasible trips and a declared VPN call for step-up verification (OTP), not a freeze. What triggered it, and why #15 went through that night, is unclear ([F.2](appendix_verdicts.md#f2-minhs-freeze-in-full-part-12)). **Action:** flag the shared device and investigate linked accounts; consider a scoped restriction only after an analyst verifies the device ID, assesses the impact on legitimate customers and approves it.

### 1.3 Code

`src/dq_checks.py` flags #3, #7, #9; `src/features.py` computes distance and speed from the previous *valid-coordinate* transaction (flags #3, #9, #21); `sql/shared_devices.sql` finds the Thao–Lan device. 19 tests pass. Output: [Appendix C](appendix_verdicts.md#appendix-c--part-1-code-output); code: [Appendix E](appendix_verdicts.md#appendix-e--core-code).

## Part 2 — Detection design

### 2.1 Choose a rule

| Rule | Precision | Recall | Expected fraud caught with 300 reviews |
|---|---|---|---|
| A | 150 / 1,500 = 10% | 75% | ≈ 30 (random 300 of 1,500) → 15% recall |
| B | 90 / 250 = 36% | 45% | 90 (all 250 reviewed) → 45% recall |

**Deploy B for the analyst queue.** A's recall is on paper only: analysts see one flag in five. *Assumption:* random review; a risk score would let A do better than 30. The rules must share **≥ 40** fraud cases (150 + 90 − 200), so A-only flags have 4–9% precision and B's 50 spare slots would add just 2–4 cases if filled at random. Use A for **step-up OTP** (no analyst time; friction on ~1,350 flags/day not confirmed as fraud). **Missing:** A–B overlap, money at stake, what a flag does, false-positive cost.

**Customer-report labels mislead.** Lan never reported the small charges before #20, Thao never said which charges were hers, and Minh's frozen card produced no dispute. Unreported fraud a rule flags counts against it, so **precision is likely a lower bound** (if confirmed labels are correct); **recall's direction cannot be determined**, since the true total is above 200 but some unreported fraud may sit among the flags. After launch: weekly analyst-verdict precision, a **random sample of unflagged transactions** for recall, and VND lost ([F.3](appendix_verdicts.md#f3-rule-choice-missing-information-label-bias-monitoring-part-21)). On the case data B flags **none** of the 21 transactions ([Appendix D](appendix_verdicts.md#appendix-d--rule-b-on-the-case-data)).

### 2.2 Add a signal

**Device used by a different customer in the previous 30 days** (`shared_device_flag`, real-time, past data only).

| Check | Question | Lan #20 |
|---|---|---|
| Rule B (`first_seen`) | Is the device new **for this customer**? | Missed: already seen at #17 |
| New signal | Did **another customer** use it recently? | Flagged: Thao #8, 8 min earlier |

On the case data it flags Thao #8 and Lan #17–#20, but not Thao #2, the first account touched. **False positives:** shared or resold phones, kiosks, and placeholder IDs such as Android's `02:00:00:00:00:00` (exclude them). **Adaptation:** fresh or spoofed device IDs; counter with multi-attribute fingerprints and the recurring fake-GPS point ([F.4](appendix_verdicts.md#f4-shared-device-signal-false-positives-and-adaptation-part-22)).

## Part 3 — AI investigation agent

### 3.1 Review

**Verdict right, reasoning wrong** (full table: [F.5](appendix_verdicts.md#f5-sentence-by-sentence-review-of-the-agents-summary-part-31)). *Accept:* FRAUD for transaction #20 (Lan is likely the takeover victim). *Reject:* an immediate device block (it spans two customers: escalate); 98% (unsupported); "Washington, D.C." (spoofed-looking GPS); "8:50 PM local" (20:50 is GMT+7, so **09:50 EDT**); "never seen on any account" (**false**: Thao #2, #8 and Lan #17–#19); IP `156.33.242.9` (#20 is `.12`; `.9` is Thao #8); "known VPN" (no data); "history of chargebacks" (invented: one dispute, this one); "close the account" (Lan is likely the victim: investigate the charge, then consider refund and reissue under GeoTech policy). The same reasoning would convict Minh. **Missing:** likely card testing, the Thao link, Lan's normal #16/#21.

### 3.2 Flow ([Mermaid version: Appendix G](appendix_verdicts.md#appendix-g--agent-flow-diagram-mermaid))

```text
Dispute (txn ID, customer, statement)
 1 Inputs complete? ------------------------------- no --> NEEDS_HUMAN
 2 TOOLS: transaction, history, geo-time, links, IP intel       ^
 3 Tool failed or key field invalid? -------------- yes ---------|
 4 LLM drafts; every claim cites a tool call                     |
 5 SELF-CHECK: grounding in code (fail: redo 4 once) - fail -----|
 6 Conflict / low confidence / statement vs data? - yes ---------|
 7 Summary + recommended action --> ANALYST decides (agent never acts)
```

### 3.3 Tools

| Tool (input) | Returns | Prevents |
|---|---|---|
| `get_transaction` (txn) | Fields + data-quality flags | Wrong IP; trusting spoofed GPS |
| `get_customer_history` (customer) | Usual device, past txns, disputes | "Chargebacks", "unusual hour" |
| `compute_geo_time` (txn) | Distance, speed, local time | "8:50 PM local" |
| `find_entity_links` (device/IP) | Other customers using it | "Never seen on any account" |
| `lookup_ip_intel` (IP) | Owner, VPN flag, source or "unknown" | "Known VPN" |

**No maths in the model:** LLMs make arithmetic and time-zone errors (the 8:50 PM mistake) and leave no audit trail; tools are deterministic and tested.

### 3.4 Grounding check

Claims return as structured data; code checks that each cites a tool call, that IPs, IDs, amounts and times **match** that output exactly, that "never"/"none" claims cite a tool that searched that scope, that confidence and action fit the evidence, and that required tools ran. On the summary it flags every rejected claim in 3.1 ([F.6](appendix_verdicts.md#f6-grounding-check-on-the-agents-summary-part-34)). **It can still miss** correct facts with wrong logic, omitted evidence, bad tool data, and vague wording.

### 3.5 Instructions (284 words)

```text
You are GeoTech's fraud investigation assistant. For one disputed transaction you write a case summary. A human analyst makes every decision.

How to work
1. Get every fact from a tool. For every case call get_transaction, get_customer_history, compute_geo_time and find_entity_links. Call lookup_ip_intel before any claim about an IP.
2. Never calculate distance, speed, time zones or local time. Use compute_geo_time.
3. Copy identifiers, amounts and times exactly from tool output.
4. Cite the tool call ID for every factual claim. If no tool supports a claim, leave it out.
5. If a tool marks a field invalid or unreliable, say so and do not use it as evidence.
6. Rate each piece of evidence strong, medium or weak. An anomaly alone, such as a foreign IP or an unusual hour, is not proof of fraud. Label inferences, such as card testing, as inferred.
7. Say what evidence is missing and what would change your verdict.
8. Confidence: high = strong evidence, nothing against; medium = indirect evidence; low = conflicting or missing evidence.

Never invent facts, history, IP reputation or customer behaviour. Never recommend closing or penalising the account of the customer who disputed. Never take any action yourself: you only recommend.

Return needs_human when evidence conflicts, a key field is invalid, a tool fails or returns no data, the customer's statement contradicts the data, or your confidence is low.
Mark a recommended action as high-impact if it blocks, freezes or affects other accounts.

Output format
verdict: fraud | legit | needs_human
confidence: high | medium | low, with one sentence on why
evidence: list of {claim, observed | inferred, strength, source: tool_call_id}
missing_evidence: what would change the verdict
recommended_action: one action, its impact (low or high), and who must approve it
```

### 3.6 Trust it

**Tests:** (1) Lan #20 → *fraud*, citing the shared device and the earlier small charges as *suspected* (inferred) card testing, with none of the 3.1 errors; (2) Minh #15 → *legit*, treating the shared IP as weak; (3) Thao #9 → *needs_human*, reporting the invalid IP and what would decide it. **Measures:** the grounding failure rate (unsupported or contradicted claims), and the share of high-confidence *fraud*/*legit* verdicts that analysts overturn.

## Assumptions

Times are GMT+7; suspect values kept as given; > 900 km/h impossible; distance from the previous **valid-coordinate** transaction (#8 vs #6); no IP location claimed; Rule B's "new device" = first seen for the customer; appendices are outside the page limit.

## How I used AI tools

An AI assistant helped plan, scaffold code and tests, and draft text; I checked every verdict and number. Where I disagreed: it classified #2–#7 and #10 as fraud; I moved them to *can't tell*, since #2 had a device link but no short time-window connection and the others rested mainly on anomalies. I also rated a similar IP prefix weak (no ownership data), rejected recall as an upper bound, and fixed code that conflated two definitions of "new device" and accepted unknown parameters.
