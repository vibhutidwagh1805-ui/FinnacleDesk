# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent for manager review, using three business rules checked in pure Python code.

This function separates the decision logic from the AI: the receipt reader (Gemini) only extracts facts from the photo; `decide_claim()` applies the company's rules to those facts. A model can be fooled by text printed on a receipt, but code cannot.

## Functional requirements

### FR1: Meal limit check (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are:
- Grade 1: ₹1,500
- Grade 2: ₹2,000  
- Grade 3: ₹2,500

**Pass condition:** `claim["amount"] <= rules["meal_limit"][claim["grade"]]`

**Fail condition:** If the grade is empty, unknown, or not in the meal_limit dictionary, the function cannot determine the limit, so the claim goes to manager review (not approval, not refusal).

### FR2: Deadline check (FIN-003)
The expense must be at most 30 days old (configurable as `rules["max_age_days"]`). Age is calculated as `(today - expense_date).days`.

**Pass condition:** Age ≤ 30 days (30 passes, 31 fails)

**Fail condition:** Age > 30 days → refuse the claim with decided_by "FIN-003"

### FR3: Duplicate check (FIN-008)
No earlier claim from the same employee can have the same vendor and expense date. Vendor names are compared ignoring case and extra spaces: "Cafe  Aroma " matches "CAFE AROMA".

**Pass condition:** The (normalized vendor, date) pair is not in the set of earlier claims

**Fail condition:** A duplicate exists → refuse with decided_by "FIN-008". Duplicates take priority over deadline failures (if both fail, refuse as FIN-008).

### FR4: Decision logic
All three checks run, and the results are recorded in the `checks` list. The final decision is:
- **Approved** (decided_by "AUTO-001"): all three checks pass
- **Refused** (decided_by "FIN-008"): duplicate found, regardless of other checks
- **Refused** (decided_by "FIN-003"): deadline failed and no duplicate  
- **Manager review** (decided_by ""): meal limit failed or unknown, and no refusal reason

### FR5: Return format
Return `{"decision": str, "decided_by": str, "checks": list}` where:
- `decision` is "approved", "refused", or "manager_review"
- `decided_by` is "AUTO-001" (approved), "FIN-008" or "FIN-003" (refused), or "" (manager review)
- `checks` is a list of three dicts, one per rule, in order: FIN-001, FIN-003, FIN-008

Each check dict contains:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: short description ("Meal limit for grade", "Claim age within deadline", "No duplicate claim")
- `checked`: what was compared (e.g., "amount ₹2,500 against limit ₹2,500 for grade 3")
- `passed`: True or False

## Guardrails

**G1: Pure function**  
`decide_claim()` has no side effects: no AI call, no file read, no database query, no system clock. Everything it needs arrives as arguments. This makes the function:
- Easy to test (the locked tests run with no keys, no files, no database)
- Predictable (same inputs always give the same output)
- Fast (no network or I/O waits)

**How enforced:** The function signature takes `claim`, `rules`, `earlier_claims`, and `today` as parameters. The function body uses only these parameters and standard library date operations.

**G2: Safe defaults**  
Anything not clearly fine goes to "manager_review", never to automatic approval. Examples:
- Amount over the limit → manager review
- Grade unknown or not in the rules → manager review  
- An unexpected decision value → manager review (enforced by `claim_decision.py`)

**How enforced:** The decision logic checks for explicit pass conditions. If any check is ambiguous (no limit found, grade empty), the function sets `decision = "manager_review"` and `decided_by = ""`.

**G3: Efficient duplicate detection**  
Build a set of `(normalized_vendor, date)` tuples once from `earlier_claims`, then each duplicate check is a single O(1) lookup, not a loop. This scales: 100 earlier claims or 1,000 makes no difference.

**How enforced:** Use a set comprehension or loop to build `{(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}` before checking the current claim.

**G4: Date comparison as dates**  
Compare `expense_date` and `today` as `datetime.date` objects, not as strings. String comparison would fail if dates were in different formats or timezones.

**How enforced:** Parse `claim["expense_date"]` with `date.fromisoformat()` before calculating `(today - expense_date).days`.

## How each requirement will be tested

**FR1 (Meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

**FR2 (Deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

**FR3 (Duplicate):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

**FR4 (Decision logic):** `test_a_claim_that_passes_all_three_rules_is_approved` (checks all pass → approved)

**FR5 (Return format):** `test_each_check_says_what_was_compared` (checks have rule_id, name, checked, passed)

**Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)"

**Regression:** `uv run pytest` passes all earlier module tests

**Code quality:** `uv run check.py` (ruff linter and formatter)
