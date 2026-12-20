# Requirement verification questions: Module 4

## Question 1: Order of rule checking
The docstring says "The three rules, in this order" and the tests show a duplicate should "win over the deadline" (meaning if a claim is both duplicate and late, we refuse it as FIN-008, not FIN-003). Should we:

A. Check FIN-001 (meal limit), then FIN-003 (deadline), then FIN-008 (duplicate), and refuse with the first one that fails
B. Check all three rules and record all results, but when refusing, prefer FIN-008 over FIN-003
C. Check FIN-008 first (duplicates), then FIN-003 (deadline), then FIN-001 (meal limit)
D. Other (please describe)

**Recommended:** B — Run all three checks so the `checks` list is complete and shows what was compared for each rule, but when deciding the outcome, treat a duplicate (FIN-008) as the reason for refusal even if the deadline (FIN-003) also failed. This gives the employee the clearest feedback.

[Answer]: B — Run all three checks so the `checks` list is complete and shows what was compared for each rule, but when deciding the outcome, treat a duplicate (FIN-008) as the reason for refusal even if the deadline (FIN-003) also failed. This gives the employee the clearest feedback.

---

## Question 2: Vendor normalization details
The duplicate rule says vendors match "ignoring capitals and extra spaces". Should we:

A. Convert to lowercase and collapse multiple spaces to one, keeping leading/trailing spaces
B. Convert to lowercase, trim leading/trailing spaces, and collapse internal spaces to one
C. Convert to lowercase and remove all spaces entirely
D. Other (please describe)

**Recommended:** B — This matches common practice: "Cafe  Aroma " becomes "cafe aroma". The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`, which supports this approach.

[Answer]: B — This matches common practice: "Cafe  Aroma " becomes "cafe aroma". The test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`, which supports this approach.

---

## Question 3: Edge case: empty or missing grade
When the grade is an empty string or not in the meal_limit dictionary, should we:

A. Refuse the claim (decided_by FIN-001)
B. Send to manager review (decided_by "")
C. Assume the lowest grade (1) and use that limit
D. Other (please describe)

**Recommended:** B — The docstring says "otherwise 'manager_review' with decided_by '' (for example over the meal limit, or no limit known for the grade)". Anything we're not sure about goes to a human, not to automatic approval or refusal.

[Answer]: B — The docstring says "otherwise 'manager_review' with decided_by '' (for example over the meal limit, or no limit known for the grade)". Anything we're not sure about goes to a human, not to automatic approval or refusal.

---

## Question 4: Date comparison boundary
For the 30-day deadline (max_age_days = 30), a claim that is exactly 30 days old should:

A. Pass (30 days is within the limit)
B. Fail (only 29 days or less pass)
C. Go to manager review
D. Other (please describe)

**Recommended:** A — The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" and the test `test_thirty_days_old_passes` confirms this. The age is `(today - expense_date).days`, and we check if it is ≤ 30.

[Answer]: A — The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" and the test `test_thirty_days_old_passes` confirms this. The age is `(today - expense_date).days`, and we check if it is ≤ 30.

---

## Question 5: Checks list completeness
The result must include a `checks` list. Should this list:

A. Include all three rules (FIN-001, FIN-003, FIN-008) in every result, regardless of outcome
B. Only include the checks we performed before deciding (stop at the first failure)
C. Include FIN-001, FIN-003, FIN-008, plus the AUTO-001 checks (those are added in claim_decision.py)
D. Other (please describe)

**Recommended:** A — The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, meaning all three checks appear. The AUTO-001 checks are added later by `claim_decision.py`, not by `decide_claim()`.

[Answer]: A — The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, meaning all three checks appear. The AUTO-001 checks are added later by `claim_decision.py`, not by `decide_claim()`.

---

## Question 6: Check "checked" field format
Each check needs a "checked" field that says what was compared. For the meal limit check, should this be:

A. Just the numbers: "2500 against 2500"
B. With context: "amount ₹2,500 against limit ₹2,500 for grade 3"
C. A short phrase: "₹2500 (grade 3 limit ₹2500)"
D. Other (please describe)

**Recommended:** B — Descriptive enough to understand at a glance, matching the style in `claim_decision.py` which writes "text that tries to give orders: ..." The test `test_each_check_says_what_was_compared` only requires that `check["checked"]` is non-empty and `check["passed"]` is boolean, so we have flexibility here, but clarity helps the student and the manager reviewing the claim.

[Answer]: B — Descriptive enough to understand at a glance, matching the style in `claim_decision.py` which writes "text that tries to give orders: ..." The test `test_each_check_says_what_was_compared` only requires that `check["checked"]` is non-empty and `check["passed"]` is boolean, so we have flexibility here, but clarity helps the student and the manager reviewing the claim.

---

## Assumptions

1. **Date format:** The `expense_date` field in the claim dict is a string in YYYY-MM-DD format, and we convert it to `datetime.date` for comparison with `today` (which arrives as a `date` object).

2. **Earlier claims format:** Each dict in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in YYYY-MM-DD format). We normalize the vendor and parse the date to build the duplicate-detection set.

3. **Rules dict structure:** The `rules` dict has the shape `{"meal_limit": {"1": 1500.0, "2": 2000.0, ...}, "max_age_days": 30}` as shown in the test fixture.

4. **Return value keys:** We return exactly `{"decision": str, "decided_by": str, "checks": list}` with no extra keys. Each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.

5. **Decision values:** The only valid decisions are `"approved"`, `"refused"`, and `"manager_review"`. Any other value would break the system, so we never return anything else.

If any assumption is wrong, please let me know now.
