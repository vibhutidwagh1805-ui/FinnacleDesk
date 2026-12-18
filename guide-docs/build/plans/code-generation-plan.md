# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up timing and create inner retry function
- [x] Start the timer before any API calls using `time.time()`
- [x] Define an inner function `_call_with_retry()` that will handle the actual Gemini API call
- [x] Decorate the inner function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=2))`
- [x] This gives us: attempt 1 → wait 1s → attempt 2 → wait 2s → attempt 3 → raise if still failing

**Why an inner function?** The `@retry` decorator controls the retry loop, but we need to measure total time outside that loop. The inner function focuses on making the call; the outer function handles timing and final error conversion.

### Step 2: Implement the API call in the inner function
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object (let any exception bubble up for retry to handle)

**Why this works:** Any exception from `generate_content()` will cause tenacity to retry according to the decorator settings. After 3 failures, tenacity raises `RetryError`.

### Step 3: Call the inner function and handle RetryError
- [x] Wrap the inner function call in try/except
- [x] In the try block, call `response = _call_with_retry()`
- [x] In the except block, catch `tenacity.RetryError` and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why this matters:** The tests expect `GeminiAPIError`, not tenacity's `RetryError`. This conversion happens after all retries are exhausted.

### Step 4: Extract and map the response data
- [x] Get the reply text: `reply = getattr(response, 'text', '')` (empty string if no text attribute)
- [x] Access usage metadata: `usage = response.usage_metadata`
- [x] Map token counts to our format:
  - `input_tokens = usage.prompt_token_count`
  - `output_tokens = usage.candidates_token_count`
  - `total_tokens = usage.total_token_count`

**Why getattr?** Defensive coding: if Gemini's response doesn't have a `text` attribute, we return "" as specified in the requirements, rather than crashing.

### Step 5: Calculate duration and return result
- [x] End the timer: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`
- [x] Return the dict with three keys:
  ```python
  {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why this structure?** The `@traceable` decorator above the function reads `usage_metadata` from our return value to send costs to LangSmith. The handler.py reads all three fields to build the response for the chat UI.

## Implementation Notes

**Import check:** All needed imports are already present:
- `time` for duration measurement
- `os` for environment variables
- `genai` and `types` from google.genai for the API
- `tenacity` with `retry`, `stop_after_attempt`, `wait_exponential` for retries

**No new imports needed.**

**Function signature stays the same:** The docstring and `@traceable` decorator line remain unchanged.

**Testing strategy:** After implementing, run tests in this order:
1. Unit tests first (fast, no API key needed)
2. CLI test second (uses real API)
3. Full check last (complete integration)
