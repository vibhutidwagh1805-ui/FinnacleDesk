# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts and timing. The function must handle temporary failures by retrying, and must report costs accurately so FinnacleDesk knows what each conversation costs.

## Functional Requirements

### FR1: Call Gemini API
The function must call Gemini using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client
- `client.models.generate_content()` with:
  - `model=MODEL_NAME` (already defined as "gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini who it is)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return the answer with accurate token counts
The function must return a dict with three fields:
- `reply`: the text from the response (empty string "" if no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count`
- `duration`: total seconds the call took (float), including all retries and waits

Token counts must come from Gemini's response, never estimated. LangSmith reads these numbers to calculate the cost of each call.

**Tests:**
- `test_it_returns_the_answer` checks the reply field contains Gemini's text
- `test_it_returns_the_real_token_counts` verifies token counts come from usage_metadata
- `test_it_reports_how_long_the_call_took` checks duration is a number >= 0

### FR3: Retry on failure
If the API call fails (any exception), retry up to 3 attempts total with exponential backoff:
- Wait 1 second after the first failure
- Wait 2 seconds after the second failure
- After the third failure, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts"

The timer for `duration` must include all retry attempts and waiting periods.

**Tests:**
- `test_a_failure_is_retried` verifies a single failure triggers one retry
- `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts, then raises GeminiAPIError

### FR4: Use tenacity for retry logic
Implement retries using tenacity's `@retry` decorator (already imported) with:
- `stop_after_attempt(3)` - maximum 3 attempts
- `wait_exponential(multiplier=1, min=1, max=2)` - wait 1s, 2s between attempts (two waits for three attempts)
- `retry_error_callback` - convert tenacity's RetryError into GeminiAPIError after the third failure

After the third failed attempt, the function must raise `GeminiAPIError`, not tenacity's default `RetryError`.

**Test:** Verified by the retry behavior tests working correctly.

## Guardrails

### G1: API key security
The API key must:
- Be read only from the environment variable `GEMINI_API_KEY` (via `os.getenv()`)
- Never be printed to console, logged, or written to any file
- Not appear in error messages

**Test:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Preserve tracing
The `@traceable` decorator line above `call_gemini()` must remain unchanged so LangSmith can:
- Record each call as an AI step
- Track token usage and costs
- Link calls to conversation history

**Test:** Manual inspection of `gemini_client.py` before commit.

### G3: No changes to locked files
These files must not be modified:
- `tests/test_module1.py` (locked test file)
- `handler.py`, `main.py`, `ask.py`, `check.py` (given files)
- `pyproject.toml` (library versions are pinned)

**Test:** `git diff` shows only `gemini_client.py` changed (or new test files).

## Success Criteria

The module is complete when all three checks pass with real output:

1. **Unit tests pass**: `uv run pytest tests/test_module1.py` shows all tests passed except the live test (skipped without RUN_LIVE=1)

2. **CLI test works**: `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing token counts > 0

3. **Full check passes**: `uv run check.py` shows PASS for all 7 checks including "Gemini answers test question"
