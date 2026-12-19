# Requirements: Module 2 - RAG over the Handbook

## Goal
Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones, so the finance team can verify every answer.

## Functional Requirements

### FR1: Split handbook into searchable passages
The system splits the handbook into one passage per rule (12 rules total). Each passage contains the rule ID (e.g., FIN-001), title (e.g., "Meals"), the rule's text (content after the heading, whitespace trimmed), and full_content (formatted as "rule_id title\n\ntext" for embedding). The text starts immediately after the rule heading and ends immediately before the next valid rule heading, or at the end of the handbook.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes, showing 12 unique rule IDs. Test `test_each_rule_has_its_id_title_and_text` confirms FIN-001 has title "Meals", contains "2,500", and doesn't contain "FIN-003".

### FR2: Search by meaning, return closest passages
Given a question, the system embeds it, searches the index by cosine similarity, and returns the TOP_K (5) closest passages, best match first. Each result includes the rule metadata (rule_id, title, text, source) and a score from 0 to 1, calculated as 1 minus the cosine distance, clamped to stay between 0 and 1.

**Test:** `test_the_closest_rule_comes_first` checks the fake embedder points at FIN-003, which comes first with score > 0.99. Test `test_passages_are_best_first_with_all_their_fields` confirms scores descend, stay in 0.0-1.0, and all fields are present.

### FR3: Filter out made-up rule IDs from citations
The system extracts rule IDs from Gemini's reply (matching pattern `\b[A-Z]+-\d{3}\b`), keeps only those IDs that appear in the search results, and returns them in the order the reply first mentions them. Each ID appears once. If the reply cites FIN-099 but the search never found it, FIN-099 is excluded from the sources shown to the user.

**Test:** `test_only_rule_ids_the_search_found_are_kept` checks a reply mentioning "FIN-099 and FIN-001" with passages [FIN-001, FIN-003] returns only ["FIN-001"]. Test `test_a_made_up_rule_is_never_shown_as_a_source` runs the full handler with a reply citing both FIN-001 (found) and FIN-099 (not found), confirming only FIN-001 appears in citations.

## Guardrails

### G1: No secrets in code or commits
API keys stay in `.env` and never appear in code, logs, or git history. Before committing, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to check staged files. No output means no keys found (the check's red exit status is grep reporting "no match", which is the desired result).

**Enforcement:** The workflow's Finish stage runs the key check and shows the student the output before committing. Code never prints `.env` contents or embeds keys.

### G2: No changes to given code
The download, embedding, and storage in `build_index.py`; the helpers `open_collection()` and `embed_question()` in `handbook_search.py`; and the entire `handler.py`, `main.py`, `ui/` folder, and locked test file `tests/test_module2.py` remain unchanged. Only the three stub functions are filled.

**Enforcement:** The execution plan lists exactly which files change. The checklist at Code and test run checks that given parts are unchanged. `uv run check.py` checks code style and patterns across the project.

### G3: Errors propagate when the index is missing
If the index hasn't been built, `open_collection()` raises a clear FileNotFoundError asking the user to run `uv run build_index.py`. The search functions do not catch or hide this error; it surfaces immediately so the user knows what to fix.

**Enforcement:** The existing `open_collection()` already raises FileNotFoundError with a helpful message. The new `search()` function calls `open_collection()` without wrapping it in a try-except that would hide the error.
