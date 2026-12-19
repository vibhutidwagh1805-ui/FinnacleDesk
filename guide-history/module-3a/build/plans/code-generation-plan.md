# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput` class (inherits from `BaseModel`, has no fields)

- [x] **Step 2:** Add the `@mcp.tool()` decorator and function signature for `get_my_expense_claims` that takes a `Context` parameter

- [x] **Step 3:** Write the docstring describing what the tool returns, each field's format, and that it takes no input

- [x] **Step 4:** Read the asker with `getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 5:** Check if asker is None and raise `ValueError` with message containing "asker"

- [x] **Step 6:** Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 7:** Open and read `data/expense_claims.csv` using `csv.DictReader`, building a list of all rows

- [x] **Step 8:** Filter the list to keep only rows where `row["employee_id"] == asker_id`

- [x] **Step 9:** Convert the `amount` field from string to integer for each filtered row

- [x] **Step 10:** Sort the filtered claims by `expense_date` in descending order (newest first)

- [x] **Step 11:** Return the sorted list as a JSON string using `json.dumps(claims, ensure_ascii=False)`

- [ ] **Step 12:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [ ] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [ ] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists only E012's claims (EXP-0031, EXP-0027)

- [ ] **Step 15:** Run `uv run check.py` and verify all checks pass
