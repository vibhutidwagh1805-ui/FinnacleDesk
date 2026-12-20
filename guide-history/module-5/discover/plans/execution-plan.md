# Module 5: Execution Plan

## Files to Change

**links.py** (modify)
- Fill in `sign()`: import `hmac` and `hashlib`, encode the payload as UTF-8, compute HMAC-SHA256, return as 64-character lowercase hex string.
- Fill in `make_token()`: join the first three parts with dots, call `sign()` on that string, append the signature as the fourth part.
- Fill in `check_token()`: parse the token into four parts, validate the form (claim ID pattern, decision, expiry digits, signature hex), recompute the signature and compare with `hmac.compare_digest()`, check expiry against `now`, return the appropriate outcome tuple.
- Fill in `record_decision()`: execute one UPDATE statement with WHERE clause checking both `claim_id` and `status = 'manager_review'`, check the row count, return True if 1 row changed (first click) or False if 0 rows changed (already decided).

## Tests to Write

No new tests are required. The locked tests in `tests/test_module5.py` cover all four functions. If I find a gap during implementation, I can add extra tests in a new file, but the existing tests should be sufficient.

## Tests to Run

1. `uv run pytest tests/test_module5.py` - confirms the four functions meet their contracts
2. `uv run pytest` - confirms no regression in earlier modules
3. `uv run approvals.py list` - shows a waiting claim with Approve and Reject links (file RC-10 as E013 if needed)
4. `uv run approvals.py decide "<approve link>"` - prints "Decision recorded: approved"
5. Same command again - prints "Decision already recorded"
6. `uv run check.py` - all lines pass

## What I Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging, error messages, or any output from the four functions (they return values only)
- Add validation beyond what the requirements and tests specify
- Change the transaction handling (record_decision does not commit)
- Touch the secret key file or add key management code
