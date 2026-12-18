# Execution Plan - Module 1: The Gemini Call

## Files to Modify

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** Function raises `NotImplementedError("Module 1: fill in call_gemini()")`

**Changes needed:**
- Add a wrapper function to handle the actual API call
- Decorate the wrapper with `@retry` from tenacity for retry logic
- Measure total duration including all retries
- Create Gemini client with API key from environment
- Call `generate_content()` with model, contents, and system instruction config
- Extract text from response (or empty string if none)
- Extract token counts from `usage_metadata` and map to our dict format
- Return dict with `reply`, `usage_metadata`, and `duration`
- Catch tenacity's RetryError and convert to GeminiAPIError with a short message

**Lines affected:** Lines 36-47 (inside the `call_gemini` function body)

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module1.py`

**Expected result:** All 6 tests pass except `test_live_gemini_answers` (skipped without RUN_LIVE=1)

**What this verifies:**
- Returns the answer text
- Returns real token counts from usage_metadata
- Sends correct model, message, and instruction
- Reports call duration
- Retries once on single failure
- Gives up after 3 attempts and raises GeminiAPIError

### 2. CLI test
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Expected result:** JSON output with:
- `reply`: actual answer text from Gemini
- `usage`: object with `input_tokens`, `output_tokens`, `total_tokens` all > 0
- `steps`: array with one AI step showing tokens and seconds

**What this verifies:** End-to-end flow through handler.py to Gemini and back

### 3. Full system check
**Command:** `uv run check.py`

**Expected result:** All 7 checks PASS:
- Environment Settings
- Chat Page (GET /)
- Employees Endpoint (GET /api/employees)
- Chat Endpoint (POST /api/chat)
- Gemini API
- LangSmith Tracing
- Handler Function

**What this verifies:** Complete integration including FastAPI endpoints

## What We Will NOT Do

1. **Not modifying locked files:** `tests/test_module1.py` stays unchanged
2. **Not modifying given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` stay unchanged
3. **Not changing dependencies:** `pyproject.toml` stays unchanged
4. **Not adding logging:** No extra logging for retries or token counts (tracing handles this)
5. **Not handling special error types:** Retry on all exceptions, not just specific ones
6. **Not adding features:** Only implementing what's in the requirements (no image support, no history, no streaming)

## Implementation Approach

This is a single unit of work: fill in one function body. The approach:

1. **Inner function pattern:** Create an inner function decorated with `@retry` to handle the actual API call, so we can measure total time outside the retry loop
2. **Time measurement:** Start timer before calling the retry-decorated function, end after it completes or raises
3. **Retry conversion:** Wrap the retry-decorated call in try/except to catch RetryError and convert to GeminiAPIError
4. **Safe response handling:** Use `getattr(response, 'text', '')` for missing text fields

This keeps the logic clear: outer function measures time and handles final error, inner function focuses on the API call with automatic retries.
