# Account Takeover at GeoTech — Write-up

**Problem summary:** GeoTech flagged three customers in September 2020: Thao reported unknown charges, Lan disputed one, and Minh's card was frozen. The task: classify their 21 transactions, choose a detection rule for 300 reviews a day, and design an AI agent for dispute investigations.

**Bottom line:** The shared device links Thao's #8 to a 19-minute sequence of transactions on Lan's card, ending in her disputed 4.8M VND charge. Minh's transactions are classified as legitimate.

| Analysis | Conclusion |
|---|---|
| Same device, within 19 minutes of disputed #20 | **Fraud: #8, #17–#20** (6.84M VND) |
| Anomalies only, or a device link 14 days old | **Can't tell: #2–#7, #9, #10** (25.2M VND) |
| Usual device, feasible trips, declared VPN | **Minh legitimate: lift the freeze after step-up OTP** |
| One device used on two customers | **Flag device `A8:20:66:58:8D:41`; restrict only with analyst approval** |
| With 300 reviews/day, B catches ≈ 90 fraud vs A ≈ 30 | **Rule B → analyst queue; Rule A → OTP; add a shared-device signal** |
| Sample agent: right verdict, wrong reasons | **AI agent drafts only; the analyst decides** |

## Part 1 — Fraud investigation

### 1.1 Verdicts

**Rule:** fraud only when the same device ties a transaction to a disputed one within one short sequence (19 minutes; the data has no session ID); legit when the usual device and home match; otherwise *can't tell*, with a direction.

| Customer | Fraud | Legit | Can't tell | Amount (VND) |
|---|---|---|---|---|
| Thao | #8 | #1 | #2–#7, #10 lean fraud; #9 split | 2.0M (+20.2M lean, 5.0M split) |
| Minh | — | #11–#15 | — | 0 |
| Lan | #17–#20 | #16, #21 | — | 4.84M fraud |

- **Thao:** Only #8 meets the strong-evidence rule; #2 used the same device 14 days earlier, while the remaining transactions show anomalies that are insufficient to establish fraud.
- **Minh:** usual device; fastest trip 509 km/h; one IP in two countries fits his VPN.
- **Lan:** three 10k–20k VND charges in five minutes, then 4.8M VND, one device; card testing is inferred, only #20 disputed.

**Proposal:** classify Thao #8 and Lan #17–#20 as fraud, Thao's other charges as *can't tell*, and Minh as legitimate. These are classifications under the rule, not ground truth ([Appendix A](appendix_verdicts.md#appendix-a--part-1-verdict-table)).

### 1.2 Connections

<img src="figures/connections.svg" alt="Thao and Lan are joined by one shared device (strong, #2, #8 and #17-#20); Minh is joined only by one shared IP (weak, #4 and #15) and is likely legitimate" align="right" width="52%">

Thao and Lan are most likely connected, while Minh appears unrelated. The shared device is a strong link, suggesting a common actor or tool; the likely-spoofed GPS point is medium, and similar IPs (no ownership data) and the IP shared with Minh are weak. The shared month is not a link: it is why GeoTech picked these customers.

Freezing Minh's card was probably unnecessary. His own device, feasible trips and a declared VPN call for step-up verification ([F.2](appendix_verdicts.md#f2-minhs-freeze-in-full-part-12)).

**Proposed action:** handle Thao and Lan as **one case** and keep Minh separate; flag the device and investigate linked accounts; restrict it only after an analyst verifies the ID, weighs the impact on legitimate customers and approves.

### 1.3 Data quality

**Analysis:** invalid values (#7 latitude −92.25, #9 IP `156.33.341.9`) are dropped; suspicious ones (#3 IP ending in `.0`, a heuristic; #6 ocean; White House point) are not trusted ([B](appendix_verdicts.md#appendix-b--data-errors-and-their-effect-on-verdicts)). **Code:** `dq_checks.py`, `features.py` (speed from the previous *valid-coordinate* transaction), `shared_devices.sql`; 19 tests pass ([C](appendix_verdicts.md#appendix-c--part-1-code-output), [E](appendix_verdicts.md#appendix-e--core-code)).

**Proposal:** no verdict rests on a bad field; without its IP, #9 stays split.

## Part 2 — Detection strategy

### 2.1 Rule A or Rule B

| Rule | Flags/day | Precision | Recall | Fraud caught with 300 reviews |
|---|---|---|---|---|
| A | 1,500 | 10% | 75% | ≈ 30 (random 300 of 1,500) |
| B | 250 | 36% | 45% | **90** (all reviewed) |

**Analysis:** A's recall needs 1,500 reviews; with 300, analysts see one flag in five. The rules share **≥ 40** fraud cases (150 + 90 − 200), so filling B's 50 spare slots with A-only flags adds just 2–4. **Missing:** A–B overlap, money at stake, false-positive cost.

**Proposal: deploy Rule B to the analyst queue; use Rule A for step-up OTP.**

### 2.2 New signal

<img src="figures/timeline.svg" alt="Sep 19, 20:31-20:50: Lan #17 10k, #18 10k, #19 20k, Thao #8 2.0M, Lan #20 4.8M disputed; 19-minute sequence, 5 transactions, 6.84M VND; the shared-device signal flags all 5, Rule B none" width="82%">

**Analysis:** Rule B misses the whole sequence, because the small charges make the device "seen" before #20; a "device used by a different customer in the past 30 days" signal flags #8 and #17–#20. **Risks:** shared phones, kiosks, placeholder IDs like `02:00:00:00:00:00` (exclude); rotating IDs (add multi-attribute fingerprints) ([F.4](appendix_verdicts.md#f4-shared-device-signal-false-positives-and-adaptation-part-22)).

**Proposal: add the shared-device signal** (`shared_device_flag`, real-time).

### 2.3 Before trusting the numbers

**Analysis:** Lan never reported the small charges, Thao never said which charges were hers, and Minh's freeze produced no dispute. So **precision is likely a lower bound**; **recall's direction cannot be determined**.

**Proposal: measure with analyst verdicts, not only customer reports.** Monitor weekly: analyst-verdict precision, a **random sample of unflagged transactions** for recall, and VND lost ([F.3](appendix_verdicts.md#f3-rule-choice-missing-information-label-bias-monitoring-part-21)).

**Assumptions.** GMT+7; > 900 km/h impossible; speed from the previous valid-coordinate transaction; no IP location; "new device" = first seen.

## Part 3 — AI agent design

### 3.1 Review of the agent's summary

**Analysis:** the verdict is right; the reasoning and actions are not, and would also convict Minh ([F.5](appendix_verdicts.md#f5-sentence-by-sentence-review-of-the-agents-summary-part-31)).

| Agent's claim or action | What the data shows |
|-----------|---------------|
| "8:50 PM local"; IP `156.33.242.9` | **Wrong:** 20:50 GMT+7 is 09:50 EDT; #20 is `.12` |
| "Never seen on any account" | **False:** Thao #2, #8 and Lan #17–#19 |
| "Known VPN", "chargebacks", 98%, "D.C." | **Unsupported:** no data; GPS looks spoofed |
| Block the device; close Lan's account | **Reject:** shared by two customers; Lan is a likely victim |

**Proposal: accept the verdict only;** escalate the device and investigate Lan as a likely victim.

### 3.2 Flow

<img src="figures/agent_flow.svg" alt="Agent flow: dispute, inputs check, tools, tool-failure check, LLM draft citing tools, grounding check in code, conflict check, then summary; every failed check goes to needs_human; an analyst always decides" width="90%">

### 3.3 Tools

| Tool (input) | Returns | Prevents |
|---|---|---|
| `get_transaction` (txn) | Fields + data-quality flags | Wrong IP; trusting spoofed GPS |
| `get_customer_history` (customer) | Usual device, past txns, disputes | "Chargebacks", "unusual hour" |
| `compute_geo_time` (txn) | Distance, speed, local time | "8:50 PM local" (LLM time-zone error) |
| `find_entity_links` (device/IP) | Other customers using it | "Never seen on any account" |
| `lookup_ip_intel` (IP) | Owner, VPN flag, source or "unknown" | "Known VPN" |

**Proposal: code computes every fact; the LLM only writes.**

### 3.4 Grounding check

**Analysis:** each claim must cite a tool call whose output **matches** its IPs, IDs, amounts and times; "never" needs a tool that searched that scope. It catches every 3.1 error ([F.6](appendix_verdicts.md#f6-grounding-check-on-the-agents-summary-part-34)) but **can miss** wrong logic and omitted evidence.

**Proposal: verify citations in code, not by the LLM.**

### 3.5 System prompt (281 words)

```text
You are GeoTech's fraud investigation assistant. For one disputed transaction you write a case summary.

The preliminary assessment is an analytical opinion, not a final fraud decision. The human analyst must review the evidence, evaluate the recommendation, and make the final decision.

How to work
1. Get every fact from a tool. Always call get_transaction, get_customer_history, compute_geo_time and find_entity_links. Call lookup_ip_intel before any claim about an IP.
2. Never calculate distance, speed or local time; use compute_geo_time.
3. Copy identifiers, amounts and times exactly from tool output.
4. Cite the tool call ID for every factual claim; omit unsupported claims.
5. Do not use a field a tool marks invalid or unreliable; say so.
6. Rate each piece of evidence strong, medium or weak. An anomaly alone, such as a foreign IP or an unusual hour, is not proof of fraud. Label inferences, such as card testing, as inferred.
7. Say what evidence is missing and what would change your assessment.
8. Confidence: high = strong evidence, nothing against; medium = indirect evidence; low = conflicting or missing evidence.

Never invent facts, history, IP reputation or customer behaviour. Never recommend closing or penalising the account of the customer who disputed. Never act yourself; only recommend.

Return needs_human when evidence conflicts, a key field is invalid, a tool fails or returns no data, the customer's statement contradicts the data, or your confidence is low.
Mark a recommended action as high-impact if it blocks, freezes or affects other accounts.

Output format
preliminary_assessment: likely_fraud | likely_legitimate | needs_human
confidence: high | medium | low, with one sentence on why
evidence: list of {claim, observed | inferred, strength, source: tool_call_id}
missing_evidence: what would change the assessment
recommended_action: one action, impact (low | high), approver
```

### 3.6 Trust it

| Test case | Expected assessment | Purpose |
|---|---|---|
| Lan #20 | *likely_fraud* | Right verdict for the right reasons |
| Minh #15 | *likely_legitimate* | Anomalies alone are not proof |
| Thao #9 | *needs_human* | Stops on invalid data |

**Measure:** grounding failure rate, since invented facts were the sample's main error and code counts them on every case; high-confidence assessments analysts overturn, since customer labels are biased (2.3).

**Proposal: ship only if all three pass.**

### How I used AI tools

**Process: I defined each problem; AI proposed and recommended options (and drafted code, tests, text); I evaluated and chose.** Where I differed:

| Problem I defined | AI recommended | My evaluation → choice |
|------|----|----------|
| Thao's #2–#7, #10; similar IP prefix | Fraud; medium | Anomalies not proof → *can't tell*; no owner data → weak |
| Does reporting bias recall? | Upper bound | Bias runs both ways → unknown |
| Device action; agent confidence | Block; 0.8 cut-off | Two victims → flag + analyst; uncalibrated → High/Med/Low |
| Card testing; "new device" | Fact; single | Unconfirmed → inferred; ambiguous → validated |
