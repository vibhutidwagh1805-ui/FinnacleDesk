# Execution plan: Module 4

## Files to change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation:

1. **Helper function: normalize_vendor(vendor: str) -> str**  
   Convert to lowercase, strip leading/trailing spaces, collapse internal runs of spaces to one. This keeps the normalization logic in one place and makes the duplicate check readable.

2. **Build the duplicate detection set**  
   Create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`, iterating once at the start. Each duplicate check is then one lookup.

3. **Parse the expense date**  
   Convert `claim["expense_date"]` from string (YYYY-MM-DD) to `datetime.date` using `date.fromisoformat()`.

4. **Check FIN-001: meal limit**  
   Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade is not in the dict (empty string, unknown grade), mark as not passed. Otherwise compare `claim["amount"] <= limit`.

5. **Check FIN-003: deadline**  
   Calculate age as `(today - expense_date).days` and check if `age <= rules["max_age_days"]`.

6. **Check FIN-008: duplicate**  
   Normalize the claim's vendor and check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set.

7. **Decide the outcome**  
   - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
   - Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
   - Else if FIN-001 passed and all checks passed: `decision = "approved"`, `decided_by = "AUTO-001"`
   - Else (FIN-001 failed or unknown): `decision = "manager_review"`, `decided_by = ""`

8. **Return the result**  
   Build and return `{"decision": ..., "decided_by": ..., "checks": [check1, check2, check3]}` where each check has `rule_id`, `name`, `checked`, and `passed`.

## Tests to write

No new test file is needed. The locked tests in `tests/test_module4.py` cover all requirements:
- Meal limit at/over/under, different grades, unknown grade
- Deadline at 30 days, at 31 days
- Duplicates, non-duplicates, duplicate priority over deadline
- Return format (checks list, passed booleans, checked field)

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module4.py` — all 11 tests must pass
2. **Regression:** `uv run pytest` — all earlier module tests must still pass
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — expect "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` — all lines must pass (ruff linter and formatter)

## What we will not do

- We will not change any other files (`claim_decision.py`, `claims_store.py`, `receipt_reader.py`, the locked test file, or the given data files).
- We will not add extra validation beyond the three rules (the AUTO-001 guardrails are already in `claim_decision.py`).
- We will not add logging, caching, or configuration (the function is pure and fast as-is).
- We will not write a new test file unless we find a gap in the locked tests (unlikely: they are comprehensive).

## Work estimate

This is one unit of work: implement `decide_claim()` in `claim_rules.py` (approximately 60-80 lines including the helper function and docstrings for the checks), then run the four test commands.
