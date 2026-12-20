# Module 5: Requirement Verification Questions

## Question 1: Token validation order
When `check_token()` finds that a token is both malformed (wrong number of parts or invalid characters) and expired, which outcome should it return?

**Options:**
- A. "invalid" (check the form first, refuse before checking expiry) ✓ **Recommended**
- B. "expired" (check the expiry first)
- C. Either one is fine
- D. Other (please describe)

**Reason:** A malformed token should fail immediately without computing the signature or reading the expiry, so "invalid" comes first.

[Answer]: A. "invalid" (check the form first, refuse before checking expiry)

---

## Question 2: Empty or whitespace-only tokens
How should `check_token()` handle an empty string or a string with only whitespace?

**Options:**
- A. Return ("invalid", "", "") ✓ **Recommended**
- B. Strip whitespace first, then check; return invalid if empty after stripping
- C. Raise an exception
- D. Other (please describe)

**Reason:** An empty or whitespace-only token is not a valid form, so it should return "invalid" with empty claim_id and decision.

[Answer]: A. Return ("invalid", "", "")

---

## Question 3: Claim ID pattern strictness
The docstring says claim IDs "look like EXP-0035". Should `check_token()` enforce this exact pattern (uppercase EXP, hyphen, digits)?

**Options:**
- A. Yes, enforce the pattern strictly (EXP- followed by digits) ✓ **Recommended**
- B. No, accept any non-empty claim_id part
- C. Accept EXP- or other prefixes the desk might use
- D. Other (please describe)

**Reason:** The docstring's example and the tests use this exact form, so enforcing it prevents tokens for invalid claim IDs.

[Answer]: A. Yes, enforce the pattern strictly (EXP- followed by digits) 

---

## Question 4: Signature case sensitivity
The docstring says the signature is "64 lower-case hexadecimal characters". Should `check_token()` reject a token with uppercase hex characters (A-F instead of a-f)?

**Options:**
- A. Yes, reject uppercase (signature must be all lowercase) ✓ **Recommended**
- B. No, accept both cases
- C. Normalize to lowercase before comparing
- D. Other (please describe)

**Reason:** The docstring specifies lowercase, and `sign()` returns lowercase, so uppercase indicates the token was not made by our system.

[Answer]: A. Yes, reject uppercase (signature must be all lowercase)

---

## Question 5: Expiry boundary behavior
When `now` equals `expires_at` (the exact moment of expiry), is the token expired?

**Options:**
- A. Yes, expired (now >= expires_at means expired) ✓ **Recommended**
- B. No, still valid (only now > expires_at is expired)
- C. Other (please describe)

**Reason:** The docstring says "now is at or after the expiry" means expired, and the test confirms `check_token(token, KEY, NOW)` with `expires_at = NOW` returns "expired".

[Answer]: A. Yes, expired (now >= expires_at means expired)

---

## Assumptions

1. **UTF-8 encoding**: The payload in `sign()` is encoded to bytes as UTF-8 before hashing.

2. **Hexdigest format**: The signature is returned as a hexadecimal string using Python's `hexdigest()` method, which gives lowercase hex characters.

3. **Decision values**: Only "approve" and "reject" are valid decisions in a token.

4. **Expiry digits**: The expiry part must be 1 to 12 digits (a reasonable Unix timestamp range).

5. **Database atomicity**: SQLite's row count after an UPDATE is reliable for detecting whether a row was changed, even under concurrent access, because `approvals.py` uses `BEGIN IMMEDIATE` to serialize writes.

6. **No logging of sensitive data**: The functions in `links.py` do not log the key, signatures, or tokens.
