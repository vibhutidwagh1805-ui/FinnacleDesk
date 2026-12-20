# Module 5: Requirements

## Goal
The manager decides claims marked for review by opening an Approve or a Reject link and pressing Confirm. The links are tamper-proof: each carries an HMAC-SHA256 signature that breaks if any character changes. Only the first decision counts: if the manager clicks Approve twice, or Approve then Reject, the second click changes nothing.

## Functional Requirements

**FR1: Sign a payload with HMAC-SHA256**  
`sign(payload, key)` returns the HMAC-SHA256 of the payload (encoded as UTF-8) with the secret key, as 64 lowercase hexadecimal characters.

**FR2: Make a signed token**  
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined by dots.

**FR3: Check a token's form, signature and expiry**  
`check_token(token, key, now)` validates the token and returns `(outcome, claim_id, decision)`:
- If the token's form is wrong (not exactly four dot-separated parts, claim_id not matching `EXP-\d+`, decision not "approve" or "reject", expiry not 1-12 digits, signature not exactly 64 lowercase hex characters), or if the signature doesn't match, return `("invalid", "", "")`.
- If the form and signature are correct but `now >= expires_at`, return `("expired", claim_id, decision)`.
- Otherwise return `("ok", claim_id, decision)`.

**FR4: Record the manager's decision once**  
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `'manager'`, but only if the claim's current status is `'manager_review'`. Use one UPDATE statement with a WHERE clause that includes both conditions. If the UPDATE changed a row (row count is 1), return `True` (this click was first). If it changed nothing (row count is 0), return `False` (someone already decided). Never commit; the caller owns the transaction.

## Guardrails

**G1: Signatures are compared in constant time**  
Use `hmac.compare_digest()` to compare signatures, never `==`. This prevents timing attacks where measuring how long the comparison takes reveals how many characters matched.

**G2: First click wins, even under concurrent access**  
Two clicks at the same moment must not both succeed. The WHERE clause (`status = 'manager_review'`) in the UPDATE ensures that only one UPDATE can change the row; the other finds nothing to change and returns row count 0.

**G3: The secret key never leaves approvals.py**  
The functions in `links.py` receive the key as a parameter but never print, log, or store it. The key is held in `data/approval.key`, which is already in `.gitignore`.

## How Each Requirement Will Be Tested

- **FR1, FR2**: `tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` checks that `sign()` returns the expected hash and that different payloads or keys produce different signatures. `test_a_good_link_works` checks that `make_token()` builds the correct form.

- **FR3**: `test_a_changed_letter_is_refused` checks that any change to the token (in the signature, decision, claim_id, or expiry) returns "invalid". `test_a_link_signed_with_another_key_is_refused` checks that a token made with a different key is invalid. `test_a_badly_formed_token_is_refused` checks that tokens with the wrong form return "invalid". `test_an_expired_link_is_refused` checks that a token at or after its expiry returns "expired".

- **FR4, G2**: `test_the_first_click_records_the_decision` checks that the first call to `record_decision()` returns `True` and updates the row. `test_a_second_click_changes_nothing` checks that a second call returns `False` and leaves the row unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` checks that a claim not in `'manager_review'` status is never updated.

- **G1**: Code review confirms that `check_token()` uses `hmac.compare_digest()`.

- **G3**: The key check at Finish (`git diff --cached --name-only | xargs grep ...`) confirms the key never appears in staged files.

- **Integration**: `uv run approvals.py decide "<link>"` confirms the full flow: a valid link records the decision, and the same link again prints "already recorded".
