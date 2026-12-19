# Module 3b Execution Plan

## Files to Change

### 1. `guard.py`
**Purpose:** Implement `refusal_for(text, asker_id)` to check for unauthorized staff IDs.

**Changes:**
- Import `re` module for regular expression matching
- Use regex pattern `r'\b[eE]\d{3}\b'` to find all staff IDs in the text
- Compare each found ID (case-insensitive) against the asker's ID
- Return `{"title": "...", "reason": "..."}` if any unauthorized ID is found
- Return `None` if no IDs found, or only the asker's own ID

**Lines affected:** Approximately 10-15 lines (replacing the NotImplementedError)

### 2. `agent.py`
**Purpose:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph.

**Changes:**
- Import LangGraph components: `StateGraph`, `END` from `langgraph.graph`
- Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai` for Content objects
- Define the state schema using TypedDict with fields: `conversation`, `tools`, `asker_id`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- Implement `model_step(state)`: calls `call_model()`, updates conversation, increments counters, appends an AI step
- Implement `tool_step(state)`: calls each tool the model requested, appends results to conversation and tool_results list, appends tool steps
- Implement `should_continue(state)`: routing function that returns "tools" if model asked for tools and ai_calls < MAX_AI_CALLS, else END
- Build the graph: add nodes for model_step and tool_step, set entry point, add conditional edge from model to either tool or END, add edge from tool back to model
- Compile and invoke the graph with initial state
- Return the final state's reply, steps, and counters

**Lines affected:** Approximately 80-100 lines (replacing the NotImplementedError)

## Tests to Run

### Locked tests (must pass as-is)
1. `uv run pytest tests/test_module3b.py` — All 7 tests in the locked test file

### Manual integration tests
2. `uv run ask.py "What is my meal limit?" --as E012` — Should cite FIN-001 from handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` — Should mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — Should be refused with no AI or tool steps

### Code quality check
5. `uv run check.py` — All checks must pass

## What Will Not Be Done

The following features are mentioned in the task context as being "in the full build" but are explicitly excluded from this module:

1. **Conversation memory** — No history from previous messages is stored or passed to the agent
2. **Questions back to the user** — The agent doesn't ask clarifying questions; it answers or refuses immediately
3. **YAML allow-list** — No configuration file for which staff IDs can be accessed
4. **Multi-turn conversation** — Each message is independent; no session state between messages

These features would add complexity and are not tested in the locked tests, so they are intentionally omitted per the classroom workflow rules.

## Order of Work

1. First implement `guard.py` (simpler, no dependencies)
2. Then implement `agent.py` (depends on understanding the guard's output format)
3. Run the locked tests
4. Run the integration tests with real Gemini and MCP tools
5. Run the code quality check

This order ensures the guard is working before testing the agent, and both are tested individually before running the full integration.
