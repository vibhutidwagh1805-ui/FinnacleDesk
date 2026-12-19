# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims. This tool enforces data privacy: an employee can only see their own claims, never someone else's, because the tool learns who is asking from the system (the request's `_meta`), not from the AI model.

## Functional Requirements

**FR1: Return only the asker's claims**  
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker's ID. If the asker has no claims or is an unknown employee ID (not in the CSV), return an empty list (not an error). Load the CSV fresh on every call.

**Test:** Call the tool as E017; verify it returns only EXP-0033 (E017's one claim). Call it as E012; verify it returns EXP-0031 and EXP-0027 (E012's two claims). Call it as E999 (unknown employee); verify it returns an empty list. The test `test_an_unknown_employee_gets_no_claims` confirms this.

**FR2: Sort claims newest first**  
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** For E012, the first claim in the list must be EXP-0031 (expense_date 2026-12-02), followed by EXP-0027 (2026-11-20).

**FR3: Return every column from the CSV in the correct format**  
Each claim is a JSON object with all 9 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings. Amounts are integers (rupees). Empty CSV fields like `decided_by` (empty for pending claims) must be preserved as empty strings `""`, not null or omitted.

**Test:** Check that E017's claim has all 9 fields and that `expense_date` is the string "2026-12-07" and `amount` is the integer 4200. The test `test_each_claim_has_the_described_fields` confirms all 8 required fields (decided_by is the 9th).

**FR4: Take absolutely no inputs from the AI model**  
The tool has zero input parameters, enforced by a Pydantic input model that accepts no fields (an empty class). The AI model cannot name an employee or provide any arguments; it can only call the tool with empty arguments `{}`.

**Test:** Check the tool's `inputSchema` and verify it has no properties. The test `test_the_tool_takes_no_inputs` confirms this.

**FR5: Read the asker from the system metadata**  
The tool reads who is asking using exactly `getattr(ctx.request_context.meta, "asker_id", None)`. The metadata is an object, not a dictionary, so we use `getattr()` not dictionary access. This value is set by `mcp_runtime.py` and never comes from the model.

**Test:** Call the tool through the MCP session without setting `meta` (simulating a system error). Verify the tool returns an error containing the word "asker". The test `test_a_call_with_no_asker_is_refused` confirms this.

## Guardrails

**G1: No cross-employee data leakage**  
The tool must never return another employee's claims. This is enforced by: (1) no input parameters, so the model can't specify an employee, and (2) filtering the CSV by the asker's ID from `_meta`.

**How code enforces it:** The Pydantic input model has no fields. The tool reads `asker_id` from `ctx.request_context.meta` with `getattr()`, never from the model's arguments. The filtering logic is `row["employee_id"] == asker_id`.

**G2: Fail visibly if the asker metadata is missing**  
If `ctx.request_context.meta.asker_id` is None (a system error, not a business case), the tool must raise an error containing the word "asker". It must not guess an employee, return all claims, or return an empty list. This is different from an unknown employee ID (which returns empty list): missing metadata means the system is broken.

**How code enforces it:** After reading with `getattr(ctx.request_context.meta, "asker_id", None)`, check `if asker_id is None: raise ValueError("Missing asker in request metadata")` or similar message containing "asker".

**G3: Fail visibly if the data file is missing**  
If `data/expense_claims.csv` is missing or unreadable, raise an error. Don't silently return an empty list.

**How code enforces it:** Use `Path("data/expense_claims.csv").open()` without catching FileNotFoundError, or catch it and re-raise with a message like "Expense claims data file not found".

**G4: Use Python logging to stderr only, never print()**  
The MCP server communicates over stdout. Any logging must go to stderr using Python's `logging` module. Never use `print()` in the MCP server code.

**How code enforces it:** Use `logger.info("get_my_expense_claims called by %s", asker_id)` following the pattern in `search_handbook`. Code review confirms no `print()` statements exist in the tool.

## How Each Requirement Will Be Tested

- **FR1-FR5 and G1-G2:** Run `uv run pytest tests/test_module3a.py`. All 7 tests must pass.
- **FR1 specific:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033. Run `uv run tools_check.py --as E012` and verify it lists only E012's claims.
- **G3-G4 and integration:** Run `uv run check.py` to verify the desk still works end-to-end.
- **G4 specific:** Inspect the tool's code to confirm it uses `logger` not `print()`.
