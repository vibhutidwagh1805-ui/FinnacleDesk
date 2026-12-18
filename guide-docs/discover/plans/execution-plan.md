# Execution Plan: Module 2

## Overview
Fill three stub functions to enable retrieval-augmented generation over the Finance handbook. No new files are added; only two existing files change.

## Files to change, in order

### 1. `build_index.py` - `split_into_rules()` function
**What changes:** Fill the stub function that splits cleaned handbook text into 12 rule passages.

**Why first:** The function is independent (no dependencies on other module work), and the tests for splitting run without needing the search functions. Building the index requires this function to work.

**How it works:** Use `RULE_ID_PATTERN` (already given) to find each heading. For each match, extract rule_id (group 1) and title (group 2). The text runs from after the heading to before the next heading (or end of file), with whitespace stripped. Build full_content as `f"{rule_id} {title}\n\n{text}"`. Return a list of dicts with keys: rule_id, title, text, full_content.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass.

### 2. `handbook_search.py` - `search()` function
**What changes:** Fill the stub function that finds the TOP_K closest passages for a question.

**Why second:** Depends on the index being built (which needs `split_into_rules()` working). The function uses given helpers `open_collection()` and `embed_question()`.

**How it works:** Call `open_collection()` first to get the Chroma collection (so a missing index raises FileNotFoundError before making an API call). Then call `embed_question(question)` to get the query vector. Query the collection with the vector and `n_results=TOP_K`. Chroma returns results already sorted best-first. For each result, build a dict with five fields: `rule_id`, `title`, `text`, and `source` (from the metadata), and `score` calculated as `max(0.0, min(1.0, 1 - distance))`. Return the list of passage dicts in Chroma's order (best-first).

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. After implementing, `uv run build_index.py` should complete successfully, ending with "Rules indexed: 12".

### 3. `handbook_search.py` - `found_rule_ids()` function
**What changes:** Fill the stub function that filters rule IDs from a reply to keep only those the search found.

**Why third:** Depends on `search()` working, as the handler passes its results to this function. This is pure Python string processing with no external dependencies.

**How it works:** Use the given `RULE_ID` regex pattern to find all rule IDs mentioned in the reply. Build a set of rule IDs from the passages list. Keep only IDs that appear in both, preserving the order they first appear in the reply (use a dict or seen-set to deduplicate). Return the filtered list.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass.

## Tests to run
1. **Unit tests:** `uv run pytest tests/test_module2.py` - all pass except the live test (skipped without RUN_LIVE=1)
2. **Index building:** `uv run build_index.py` - completes with "Rules indexed: 12"
3. **End-to-end via CLI:** `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. **Made-up rule filtered:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. **Code quality:** `uv run check.py` - all checks pass

## What we will NOT do
- Change any given code (download, embedding, storing, helpers, handler, main, ui, locked tests)
- Add new dependencies or change `chromadb` version from 1.5.9
- Add caching, logging, or optimization beyond the basic implementation
- Handle multimodal content, nested rules, or alternative handbook formats
- Build a UI for search results (the existing chat page already displays them)

## Explanation for the student
**What is RAG?** Retrieval-augmented generation combines search with AI. Instead of relying only on what the AI learned during training, we first search for relevant information (retrieval), then give it to the AI to generate an answer (augmentation). This ensures answers come from your company's current documents, not from the AI's memory.

**How embeddings work:** An embedding turns text into a vector (a list of numbers). Similar meanings produce similar vectors. We embed each rule once when building the index, then embed each question. Cosine similarity measures how close two vectors are: +1 means the same direction (very similar), 0 means perpendicular (unrelated), and -1 means opposite directions. The score we return is 1 minus the cosine distance, clamped to [0, 1].

**Why filter rule IDs:** AI models sometimes "hallucinate" (make up plausible-sounding information that isn't true). If Gemini mentions FIN-099 but we never found that rule in the handbook, showing it as a source would mislead the user. By filtering, we ensure every citation is real and verifiable.
