# Module 3b Code Generation Plan

## Step 1: Implement guard.py
- [x] Import the `re` module at the top of the file
- [x] Define the regex pattern `r'\b[eE]\d{3}\b'` to match staff IDs (one letter E or e, followed by exactly 3 digits, with word boundaries)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Check if any found ID differs from the asker_id (case-insensitive comparison)
- [x] If an unauthorized ID is found, return `{"title": "Cannot access other employee data", "reason": "You can only view your own information."}`
- [x] If no unauthorized IDs are found, return `None`
- [x] Remove the `NotImplementedError` line

## Step 2: Implement agent.py - Imports and constants
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import `TypedDict` from `typing` for state type annotation
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp` (already imported)
- [x] Import helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Keep the `MAX_AI_CALLS = 4` constant (already defined)

## Step 3: Implement agent.py - State schema
- [x] Define `AgentState` as a TypedDict with these fields:
  - `conversation`: list of types.Content objects (the message history Gemini needs)
  - `tools`: list of tool definitions from the MCP server
  - `asker_id`: string (who is asking, passed to tool calls)
  - `reply`: string (the model's final text answer)
  - `steps`: list of dicts (the "What I did" lines shown to the user)
  - `ai_calls`: int (counter for the 4-call limit)
  - `input_tokens`: int (summed across all AI calls)
  - `output_tokens`: int (summed across all AI calls)
  - `total_tokens`: int (summed across all AI calls)
  - `tool_results`: list of dicts with "name" and "data" (for handler.py's citations)

## Step 4: Implement agent.py - model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Store the result and append `result["content"]` to the conversation
- [x] If `result["text"]` is not empty, store it in `state["reply"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]` values to the token counters
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Store `result["tool_calls"]` in state (temporary field for the router to check)
- [x] Return the updated state

## Step 5: Implement agent.py - tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the tool calls from state (stored by model_step)
- [x] For each tool call, call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` inside a try-except to catch errors
- [x] Store each result (or exception) and the time it took
- [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
- [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]` (only if not an exception)
- [x] After all tools are called, append `tool_reply(calls_and_results)` to the conversation
- [x] Return the updated state

## Step 6: Implement agent.py - routing function
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS` — if true, return `END`
- [x] Check if the last model call requested tools (look at the temporary tool_calls field) — if yes, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Implement agent.py - build and run the graph
- [x] Define the main `async def answer(session, text, asker_id)` function
- [x] Call `await list_tools(session)` to get the MCP server's tools
- [x] Create initial state with:
  - `conversation`: a list with one Content object for the user's message
  - `tools`: the list from list_tools
  - `asker_id`: the asker_id parameter
  - `session`: the session object (needed by tool_step)
  - `reply`: empty string
  - `steps`: empty list
  - All counters set to 0
  - `tool_results`: empty list
- [x] Create `StateGraph(AgentState)`
- [x] Add node `"model"` pointing to `model_step`
- [x] Add node `"tools"` pointing to `tool_step`
- [x] Set entry point to `"model"`
- [x] Add conditional edge from `"model"` using `should_continue` routing to `"tools"` or `END`
- [x] Add edge from `"tools"` back to `"model"`
- [x] Compile the graph
- [x] Invoke the graph with the initial state
- [x] Extract the final state and return a dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- [x] Remove the `NotImplementedError` line

## Step 8: Run the locked tests
- [x] Execute `uv run pytest tests/test_module3b.py`
- [x] Verify all 7 tests pass
- [x] If any fail, debug and fix before proceeding

## Step 9: Run integration tests with ask.py
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Execute `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify the response mentions EXP-0033 only
- [x] Execute `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify the response is refused with steps showing only "refusal", no "ai" or "tool"

## Step 10: Run code quality check
- [x] Execute `uv run check.py`
- [x] Verify all checks pass

## Step 11: Test through the chat route
- [x] The locked test `test_two_messages_in_a_row_through_the_chat_page` already tests this
- [x] Verify it passes (should be included in step 8's pytest run)
