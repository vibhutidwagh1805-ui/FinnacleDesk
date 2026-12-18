# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini returns an error, should we retry on all exceptions or only specific ones (like rate limits, timeouts, server errors)?

A) Retry on all exceptions from Gemini  
B) Retry only on 5xx server errors and rate limit errors  
C) Retry only on specific documented transient errors  
D) Other (please describe)

**Recommended: A** - The tests use a generic RuntimeError, suggesting we should retry any failure from the generate_content call. This keeps the logic simple for a learning module.

[Answer]:A) Retry on all exceptions from Gemini. Make at most 3 attempts in total, waiting 1 second after the first failure and 2 seconds after the second failure (exponential backoff).

---

## Question 2: What to return when the response has no text
If Gemini's response comes back successfully but the `text` attribute is empty or missing, should we:

A) Return an empty string "" for the reply field  
B) Raise a GeminiAPIError  
C) Return a placeholder message like "No response"  
D) Other (please describe)

**Recommended: A** - The docstring says `reply: the answer's text ("" if there is none)`, explicitly allowing empty strings.

[Answer]:A) Return an empty string "" as it is when the response text is empty or missing. Do not raise an error or return a placeholder.

---

## Question 3: Duration measurement scope
Should the `duration` field measure:

A) Only the successful API call time  
B) Total time including all retry attempts  
C) Only the time of the final attempt  
D) Other (please describe)

**Recommended: B** - The docstring says "the seconds the call took, including any retries", making this explicit.

[Answer]:B) Total time, including all retry attempts and waiting periods between retries. The timer must start before the first attempt and must not reset during retries.

---

## Question 4: Logging during retries
Should we log each retry attempt or stay silent until success/final failure?

A) Log each retry attempt at INFO level  
B) Log only the final success or failure  
C) Log retries at DEBUG level  
D) Other (please describe)

**Recommended: B** - The existing code has logging setup, but tenacity handles retries internally. We should let the final GeminiAPIError bubble up for handler.py to log.

[Answer]:D) No additional retry logging. The existing @traceable decorator already traces each call. Do not add extra logging for retries. Nothing should log the API key or configuration settings. Read token counts directly from the Gemini response's usage_metadata. Map prompt_token_count to input_tokens, candidates_token_count to output_tokens, and total_token_count to total_tokens. Do not estimate token counts or handle missing usage_metadata specially.

---

## Question 5: GeminiAPIError message content
When all retries fail, what should the error message say?

A) Include the original exception message  
B) A generic message like "Gemini API unavailable after 3 attempts"  
C) Just "API error"  
D) Other (please describe)

**Recommended: B** - The rules say "raise GeminiAPIError with a short message", and handler.py shows a friendly message to the user. The error message is for logging, not user display.

[Answer]:D) After the third failed attempt, raise GeminiAPIError with a short message such as "Failed to reach Gemini after 3 attempts". Do not expose sensitive information in the error message. The existing handler.py will catch GeminiAPIError and convert it into a friendly user-facing reply. Nothing should log the API key or configuration settings.

---

## Assumptions

1. **Environment**: The GEMINI_API_KEY is already in .env and valid (check.py verifies this).
2. **Response structure**: The Gemini response will have `.text` and `.usage_metadata` attributes as shown in the test's FakeClient.
3. **Tenacity configuration**: Using `@retry` decorator with the specified parameters is the expected approach.
4. **Token count names**: The response's usage_metadata has `prompt_token_count`, `candidates_token_count`, and `total_token_count` (confirmed by test expectations).
5. **Model name**: MODEL_NAME = "gemini-3.5-flash-lite" is already defined and correct.
6. **LangSmith tracing**: The @traceable decorator is already configured; we just need to return the dict with the right structure for it to read.
