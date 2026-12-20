# Module 5: Code Generation Plan

## Step 1: Import the required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`
- [x] Add `import re` for pattern matching in `check_token()`

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Compute HMAC-SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest (lowercase): `.hexdigest()`

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: join claim_id, decision, and expires_at with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `payload.signature` (four dot-separated parts)

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Handle empty or whitespace-only tokens: strip and check if empty, return `("invalid", "", "")`
- [x] Split the token by dots: check for exactly 4 parts, return invalid if not
- [x] Validate claim_id: match pattern `EXP-\d+`, return invalid if not
- [x] Validate decision: must be "approve" or "reject", return invalid if not
- [x] Validate expiry: must be 1-12 digits, return invalid if not
- [x] Validate signature: must be exactly 64 lowercase hex characters `[0-9a-f]{64}`, return invalid if not
- [x] Recompute the expected signature: call `sign()` on the first three parts joined by dots
- [x] Compare signatures using `hmac.compare_digest()`: return invalid if they don't match
- [x] Check expiry: if `now >= int(expiry)`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if row count is 1 (first click), `False` if 0 (already decided)

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` - all tests should pass
- [x] Run `uv run pytest` - all tests including earlier modules should pass
- [x] Run `uv run check.py` - all lines should pass
- [x] Test the full flow with `approvals.py list` and `approvals.py decide`
