# Execution Plan - Module 3a

## Files to Change

**1. `finnacle_mcp_server/server.py` (modify)**
- Add an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Add the `get_my_expense_claims` tool function with the `@mcp.tool()` decorator
- Read asker with `getattr(ctx.request_context.meta, "asker_id", None)`
- Raise error if asker is None, containing the word "asker"
- Load `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter rows where `employee_id` matches asker, return empty list if none match
- Convert `amount` field from string to integer
- Sort results by `expense_date` descending
- Return as JSON string using `json.dumps()`
- Log the call with `logger.info()` to stderr

## Tests to Run

**1. `uv run pytest tests/test_module3a.py`**
- Verifies all 7 test cases pass:
  - Tool exists in MCP server
  - Employee sees only their own claims
  - Claims sorted newest first
  - All 9 fields present in correct format
  - Tool takes no inputs
  - Call with no asker is refused
  - Unknown employee gets empty list

**2. `uv run tools_check.py --as E017`**
- Manually verify it lists EXP-0033 only

**3. `uv run tools_check.py --as E012`**
- Manually verify it lists EXP-0031 and EXP-0027 only (E012's claims)

**4. `uv run check.py`**
- Verify all system checks still pass (Gemini, LangSmith, endpoints, handler, handbook)

## What We Will Not Do

- Not changing any other files besides `finnacle_mcp_server/server.py`
- Not modifying the locked test file `tests/test_module3a.py`
- Not creating a separate module or function file for CSV reading (keeping it simple, in the tool)
- Not caching the CSV data (load fresh each time)
- Not validating that asker exists in `employees.csv` (unknown employee just gets empty list)
- Not adding any new dependencies to `pyproject.toml` (Python's built-in `csv` module is sufficient)
- Not building the agent that calls this tool (that's Module 3b)
