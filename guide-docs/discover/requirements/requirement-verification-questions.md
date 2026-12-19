# Module 3b Requirement Verification Questions

## Question 1: Staff ID pattern matching
When checking for staff IDs in the message text, should the guard:

A) Match only exact patterns like "E012" (capital E followed by exactly 3 digits) **[Recommended]**  
B) Match any occurrence of "E" or "e" followed by any number of digits  
C) Match staff IDs only when they appear as whole words (not part of other words)  
D) Other (please describe)

**Why recommended:** The task specifies "E012 or e012" format, and the test file shows this exact pattern. Matching exactly 3 digits prevents false positives like "E1" or "E12345".

[Answer]:The task specifies "E012 or e012" format, and the test file shows this exact pattern. Matching exactly 3 digits prevents false positives like "E1" or "E12345".

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E015's claims"), should the guard:

A) Refuse if ANY of the IDs is not the asker's own **[Recommended]**  
B) Refuse only if ALL IDs are different from the asker's  
C) Allow it if the asker's own ID is also mentioned  
D) Other (please describe)

**Why recommended:** The security principle is "refuse any attempt to access another employee's data", so even one unauthorized ID should trigger refusal.

[Answer]:The security principle is "refuse any attempt to access another employee's data" in polite way, so even one unauthorized ID should trigger refusal.

---

## Question 3: Agent loop control
When the agent reaches the 4 AI call limit, should it:

A) Return whatever reply text the model has provided so far, even if empty **[Recommended]**  
B) Return a custom error message like "Too many steps"  
C) Return the last tool result as the reply  
D) Other (please describe)

**Why recommended:** The task says return the reply (which may be empty) and the agent.py docstring says `reply: the model's final text ("" if it stopped at the limit without one)`.

[Answer]:

---

## Question 4: Tool call order in steps
When the model requests multiple tools in a single AI response, should the agent:

A) Call them sequentially, one at a time, in the order requested **[Recommended]**  
B) Call them all in parallel using asyncio.gather()  
C) Call only the first tool and ignore the rest  
D) Other (please describe)

**Why recommended:** Sequential calls are simpler, preserve clear ordering in the steps, and match the test's expectation of one tool call per step.

[Answer]:

---

## Question 5: LangGraph state structure
The state dict that flows through the graph should contain:

A) Only the fields needed to return: conversation (list of Contents), reply (str), steps (list), counters, tool_results **[Recommended]**  
B) The entire raw response from each call_model() call  
C) Separate lists for successful and failed tool calls  
D) Other (please describe)

**Why recommended:** This matches what the answer() function must return, plus the conversation history that Gemini needs, plus tracking for the 4-call limit.

[Answer]:This matches what the answer() function must return, plus the conversation history that Gemini needs, plus tracking for the 4-call lim

---

## Question 6: Refusal message tone
The refusal title and reason should be:

A) Professional and direct: "Cannot access other employee data" / "You can only view your own claims" **[Recommended]**  
B) Technical: "Unauthorized access attempt" / "Security policy violation"  
C) Apologetic: "Sorry, we can't help with that" / "Please contact HR"  
D) Other (please describe)

**Why recommended:** The task says "in plain words for the employee" and the system is a help desk, so professional and clear language works best.

[Answer]:The task says "in plain words for the employee" and the system is a help desk, so professional and clear language works best.


---

## Assumptions

1. **Case-insensitive matching**: Staff IDs can be typed in any case (E012, e012, E012) and all should be detected.

2. **No partial ID matching**: "E12" or "E0123" are not valid staff IDs; we only match the exact pattern of one letter followed by exactly 3 digits.

3. **Guard runs first**: The guard's refusal happens before any AI call or MCP tool call, as enforced by handler.py's order.

4. **LangGraph version**: Using langgraph 1.2.16 as pinned in pyproject.toml.

5. **Tool results are JSON**: The MCP tools return JSON data that can be stored directly in tool_results list.

6. **No conversation memory**: This module doesn't implement conversation history from previous messages (that's mentioned as being in "the full build").

7. **Single asker per message**: Each message has exactly one asker_id; we don't handle multiple people asking in one message.
