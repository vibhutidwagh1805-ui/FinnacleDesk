"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State that flows through the LangGraph."""
    conversation: list[types.Content]  # message history for Gemini
    tools: list[dict]  # MCP tool definitions
    asker_id: str  # who is asking
    session: ClientSession  # MCP session for tool calls
    reply: str  # the model's final text answer
    steps: list[dict]  # "What I did" lines for the user
    ai_calls: int  # counter for the 4-call limit
    input_tokens: int  # summed across all AI calls
    output_tokens: int  # summed across all AI calls
    total_tokens: int  # summed across all AI calls
    tool_results: list[dict]  # for handler.py's citations
    tool_calls: list  # temporary: tool calls from last model response


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the conversation and available tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # If the model provided text, store it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add token usage
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add AI step to the steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store tool calls for the router to check
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Call each tool the model requested."""
    tool_calls = state["tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            seconds = round(time.time() - start, 2)
            calls_and_results.append((call, result))
            
            # Add to tool_results for handler.py's citations
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Add tool step
            state["steps"].append(make_tool_step(call.name, result, seconds))
        except Exception as e:
            seconds = round(time.time() - start, 2)
            calls_and_results.append((call, e))
            
            # Add failed tool step
            state["steps"].append(make_tool_step(call.name, e, seconds))
    
    # Add tool results to conversation for the model's next turn
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Route to tools if the model asked for them and we haven't hit the limit, else END."""
    # Check if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model requested tools
    if state["tool_calls"]:
        return "tools"
    
    # Model provided an answer without requesting tools
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
