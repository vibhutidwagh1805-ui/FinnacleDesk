# Code Generation Plan: Module 2

## Steps (tick each checkbox as you complete it)

### Part 1: Split handbook into rules

- [x] **1.1** Implement `split_into_rules()` in `build_index.py`:
  - [x] Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
  - [x] For each match, extract `rule_id` (group 1) and `title` (group 2)
  - [x] Extract text from end of heading to start of next valid rule heading matching RULE_ID_PATTERN (or end of handbook)
  - [x] Strip leading and trailing whitespace from text
  - [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

- [x] **1.2** Test the splitting function:
  - [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
  - [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
  - [x] Verify both pass

### Part 2: Search for closest passages

- [x] **2.1** Implement `search()` in `handbook_search.py`:
  - [x] Call `open_collection()` first (lets FileNotFoundError propagate if index missing)
  - [x] Call `embed_question(question)` to get query vector
  - [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
  - [x] Extract results from Chroma's response (ids, distances, metadatas are parallel lists)
  - [x] Return only actual results from Chroma (if no results, return []; if fewer than TOP_K, return only those without padding)
  - [x] For each result index, build passage dict with five fields:
    - [x] `rule_id` from `metadatas[0][i]["rule_id"]`
    - [x] `title` from `metadatas[0][i]["title"]`
    - [x] `text` from `metadatas[0][i]["text"]`
    - [x] `source` from `metadatas[0][i]["source"]`
    - [x] `score` as `max(0.0, min(1.0, 1 - distances[0][i]))`
  - [x] Return list of passage dicts (already in best-first order from Chroma)

- [ ] **2.2** Test the search function:
  - [ ] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
  - [ ] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
  - [ ] Verify both pass

- [ ] **2.3** Build the index and verify it works:
  - [ ] Run `uv run build_index.py`
  - [ ] Verify output ends with "Rules indexed: 12"

### Part 3: Filter rule IDs to keep only found ones

- [x] **3.1** Implement `found_rule_ids()` in `handbook_search.py`:
  - [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in reply
  - [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
  - [x] Filter reply IDs to keep only those in the passages set
  - [x] Preserve order and deduplicate (each ID once, at first occurrence)
  - [x] Return filtered list

- [ ] **3.2** Test the filtering function:
  - [ ] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
  - [ ] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
  - [ ] Verify both pass

### Part 4: Run all tests and checks

- [ ] **4.1** Run the full test suite:
  - [ ] Run `uv run pytest tests/test_module2.py`
  - [ ] Verify all pass except live test (skipped)
  - [ ] Copy and quote the summary line

- [ ] **4.2** Test through the CLI:
  - [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
  - [ ] Verify it cites FIN-001
  - [ ] Verify citations list only rules the reply actually names
  - [ ] Copy and quote relevant output

- [ ] **4.3** Test that made-up rules are filtered:
  - [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - [ ] Verify no citation for FIN-099 appears
  - [ ] Copy and quote relevant output

- [ ] **4.4** Run code quality checks:
  - [ ] Run `uv run check.py`
  - [ ] Verify every line passes
  - [ ] Copy and quote the output

- [ ] **4.5** Write test report with real output quotes for all checks above
