# Code generation plan: Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()` to convert vendor names to lowercase, strip leading/trailing spaces, and collapse internal runs of spaces to one space.

- [x] **Step 2:** In `decide_claim()`, parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`.

- [x] **Step 3:** Build the duplicate detection set by iterating over `earlier_claims` and creating a set of `(_normalize_vendor(c["vendor"]), c["expense_date"])` tuples.

- [x] **Step 4:** Implement FIN-001 meal limit check: look up `claim["grade"]` in `rules["meal_limit"]`, handle missing/empty grade, compare amount to limit, build check dict with rule_id "FIN-001", name "Meal limit for grade", checked field showing amount vs limit for grade, and passed boolean.

- [x] **Step 5:** Implement FIN-003 deadline check: calculate `(today - expense_date).days`, compare to `rules["max_age_days"]`, build check dict with rule_id "FIN-003", name "Claim age within deadline", checked field showing age vs limit, and passed boolean.

- [x] **Step 6:** Implement FIN-008 duplicate check: normalize claim vendor, check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set, build check dict with rule_id "FIN-008", name "No duplicate claim", checked field showing vendor and date checked, and passed boolean.

- [x] **Step 7:** Implement decision logic: if FIN-008 failed set decision="refused" and decided_by="FIN-008"; else if FIN-003 failed set decision="refused" and decided_by="FIN-003"; else if all three passed set decision="approved" and decided_by="AUTO-001"; else set decision="manager_review" and decided_by="".

- [x] **Step 8:** Return `{"decision": decision, "decided_by": decided_by, "checks": [check_001, check_003, check_008]}` with the three check dicts in order.

- [x] **Step 9:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 10:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [ ] **Step 11:** Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify response shows "Approved automatically (AUTO-001)".

- [ ] **Step 12:** Run `uv run check.py` and verify all lines pass.
