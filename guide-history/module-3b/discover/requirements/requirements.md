# Module 3b Requirements: The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees before any AI call, and an agent that limits AI model calls to prevent runaway costs. Both are enforced in code, not in prompts, because code cannot be talked out of a rule.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs

The guard checks every message text for staff IDs (pattern: one letter followed by exactly 3 digits, case-insensitive, such as E012 or e012). If the message contains any staff ID that is not the asker's own, return a refusal with a professional title and reason. If the message mentions no staff IDs, or only the asker's own ID, return None to allow the message through.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the steps contain only "refusal", with no AI call and no tool call.

### FR2: Guard allows the asker's own ID or no IDs

A message that mentions no staff IDs, or only the asker's own staff ID, passes the guard and continues to the agent.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own` checks three cases: no ID in the message, the asker's ID in uppercase, and the asker's ID in lowercase. All three return None.

### FR3: Agent runs an AI model loop with tools

The agent uses a LangGraph StateGraph with three parts: a model step (calls `call_model()` with the conversation and available tools), a tool step (calls each tool the model requested using `call_tool()`), and a routing edge (goes to the tool step if the model asked for tools and fewer than 4 AI calls have been made; otherwise ends).

The agent starts with the employee's message as the first Content in the conversation. After each model call, if the model asks for tools, the agent calls them one by one, adds their results as a Content using `tool_reply()`, and goes back to the model. When the model provides text without asking for tools, or when 4 AI calls have been made, the agent stops and returns the reply.

**Test:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for the claims tool once, then answers. The result has `ai_calls == 2` (one to request the tool, one to answer after receiving its result), and the reply is the model's final text.

### FR4: Agent stops after 4 AI calls maximum

The agent counts how many times `call_model()` has been called for this message. After the 4th call, the edge ends the work, even if the model is still asking for tools. The reply is whatever text the model has provided by that point (which may be empty).

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools. The agent makes at most 4 calls and stops.

### FR5: Agent returns steps in the order they happened

Each AI call and each tool call becomes a step in the returned list, using `ai_step()` for model calls and `tool_step()` for tool calls. The steps appear in chronological order: the first AI call, then any tool calls it requested, then the next AI call, and so on.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the step kinds are `["ai", "tool", "ai"]` for one tool round-trip.

### FR6: Agent sums token usage across all AI calls

The agent adds up `input_tokens`, `output_tokens` and `total_tokens` from every `call_model()` and returns the totals.

**Test:** `test_the_tokens_are_added_up` with a fake model returning 100+20=120 tokens per call, over 2 calls, expects `(200, 40, 240)`.

## Guardrails (what must never happen, and how code enforces it)

### GR1: Another employee's data is never sent to the AI model

The guard checks for other employees' staff IDs before `agent.answer()` runs. If a staff ID other than the asker's is found, the guard returns a refusal dict. `handler.py` returns this refusal immediately, so the message never reaches the agent and never reaches the AI model.

**Enforcement:** Regular expression `r'\b[eE]\d{3}\b'` finds all staff IDs in the text (word boundaries prevent matching "E" inside other words). If any found ID differs from `asker_id` (compared case-insensitively), `refusal_for()` returns a dict; otherwise it returns None. This check is code, not a prompt, so the AI model cannot bypass it.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms that when the guard refuses, `model.calls == 0` and the steps list has no "ai" or "tool" entries.

### GR2: The agent cannot loop indefinitely and spend money

The agent's routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (which is 4). When true, the edge returns `END` to stop the graph. This limit is checked in code inside the edge function, so the AI model's decisions cannot override it.

**Enforcement:** A counter `ai_calls` in the state increments by 1 in the model step every time `call_model()` runs. The edge's conditional function compares this counter to `MAX_AI_CALLS` and routes to `END` when the limit is reached, regardless of whether the model asked for more tools.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that asks for tools 100 times. The agent makes at most 4 AI calls and stops.

## How Requirements Will Be Tested

1. **Unit tests in test_module3b.py** (locked, must pass as-is): 7 tests covering the guard's pattern matching, refusal logic, the agent's loop, step ordering, token counting, and the 4-call limit.

2. **Integration tests via ask.py**: Three manual checks showing real behavior with the actual MCP tools and Gemini model (or a fake in tests):
   - Policy question citing handbook rule
   - Claims question returning only the asker's own claims
   - Refused question showing no AI or tool steps

3. **Code quality check**: `uv run check.py` validates code style, imports, and structure.

4. **Route test**: The locked test `test_two_messages_in_a_row_through_the_chat_page` ensures the agent works when called from the FastAPI route, with separate MCP connections for each message.
