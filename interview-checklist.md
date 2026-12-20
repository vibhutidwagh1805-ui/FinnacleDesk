# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.FinnacleDesk is an AI-powered finance help desk built using Python and Gemini. The chat page sends messages to the server, where handler.py handles the request and connects to the AI agent and tools. We use separate modules for handbook search, employee claims, receipt checking and manager approval. This makes the system easier to maintain, test and secure.
2.We use RAG to search the finance handbook before generating an answer. The system retrieves relevant rules and gives them to Gemini as context. In handbook_search.py, found_rule_ids() checks the rule IDs returned by the search, so the AI cannot show a made-up rule like FIN-099 as a source.
3.The agent cannot access another employee's private claims or approve claims on its own. In guard.py, we check the employee ID before making any AI call, and the agent in agent.py has a limit of 4 AI calls. Claim decisions are made using Python rules, and claims that need further checking are sent to a manager for approval.
4.If Gemini is busy or an API request fails, the system retries the request up to 3 times. It uses exponential backoff, meaning the waiting time increases after every failed attempt. If all attempts fail, the system raises an error and shows the user a friendly apology instead of crashing.
5.The model receives the employee's question and the relevant handbook information or receipt details needed to answer. We use synthetic employee and claim data for this project instead of real company data. API keys are stored securely in the .env file, and the employee ID is taken from the system, not from the user's message.
6.We use different data structures in different modules. Exponential backoff handles API retries, vectors and cosine similarity help find relevant handbook rules, and sets help check rule IDs and duplicate claims quickly. We also use a LangGraph state graph for the agent, a state machine for claim status, and HMAC signatures to secure manager approval links.
7.The cost depends on the number of input and output tokens used by Gemini. We track token usage and response time after every AI call, and LangSmith helps us monitor the cost through traces. Module 3b may need 2 or 3 AI calls because the model first decides which tool to use, receives the tool result, and then generates the final answer. Module 6 uses evals to measure task success, hallucination rate, cost and latency.
8.We developed FinnacleDesk module by module, starting with the Gemini API connection and then adding handbook search, employee claims, the AI agent, receipt verification and manager approval. We used Kiro to help write the code and tested every module using automated tests. Git tags such as module-1, module-2, module-3a, module-3b, module-4, module-5 and module-6 help us track our progress and versions.
