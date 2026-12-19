# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook, should the rule's text include the heading itself, or only the content after the heading?

A. Include the heading in the text field (the full rule starting from "### **FIN-001 Meals**")  
B. Text starts after the heading (only the paragraphs explaining the rule) ✓ **Recommended**  
C. Text includes heading but without markdown formatting  
D. Other (please describe)

**Why B:** The test checks that `full_content` starts with "FIN-001 Meals" (formatted), and the existing code shows separate `rule_id`, `title`, and `text` fields, suggesting they're distinct parts.

[Answer]:B. Text starts after the heading. Keep the heading information separately in rule_id and title. The full_content should contain the complete rule, including its heading.

## Question 2: Whitespace handling in rule text
How should leading and trailing whitespace be handled in each rule's text?

A. Keep all whitespace exactly as it appears in the markdown  
B. Strip leading and trailing whitespace from each rule's text ✓ **Recommended**  
C. Normalize all whitespace to single spaces  
D. Other (please describe)

**Why B:** The module prompt says "with spaces trimmed", and clean text makes for better embeddings.

[Answer]:B. Strip leading and trailing whitespace from each rule's text. Do not unnecessarily change the internal formatting or spacing.

## Question 3: Search score boundaries
When a cosine distance from Chroma is negative (vectors pointing in opposite directions) or greater than 1 (shouldn't happen but could with floating point errors), how should the score be calculated?

A. Allow negative scores (1 - distance can be negative)  
B. Clamp the final score between 0 and 1 ✓ **Recommended**  
C. Clamp the distance between 0 and 1 before subtracting  
D. Other (please describe)

**Why B:** The module prompt says "kept between 0 and 1", and the test checks scores are within 0.0 to 1.0.

[Answer]:B. Calculate the score as 1 - cosine_distance, then clamp the final score between 0 and 1.

## Question 4: Rule ID matching in found_rule_ids
When searching for rule IDs in the reply, should we match case-sensitively?

A. Case-sensitive only (FIN-001 matches, fin-001 doesn't) ✓ **Recommended**  
B. Case-insensitive (both match)  
C. Normalize to uppercase before matching  
D. Other (please describe)

**Why A:** The handbook uses uppercase rule IDs consistently (FIN-001, AUTO-001), and the given `RULE_ID` pattern in `handbook_search.py` requires uppercase letters.

[Answer]:A. Case-sensitive matching only. FIN-001 should match, but fin-001 should not.

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "Per FIN-001, meals are covered (FIN-001)"), should it appear once or multiple times in the returned list?

A. Return each ID only once, at its first position ✓ **Recommended**  
B. Return each occurrence separately  
C. Return unique IDs in alphabetical order  
D. Other (please describe)

**Why A:** The module prompt says "in the order the reply first names them", and showing FIN-001 twice would confuse the sources list in the UI.

[Answer]:A. Return each ID only once, in the order it first appears in the reply.

## Question 6: Empty search results
If Chroma returns fewer than TOP_K results (or none at all), what should search() return?

A. Return exactly TOP_K results, padding with empty dicts if needed  
B. Return only the actual results found, possibly fewer than TOP_K ✓ **Recommended**  
C. Raise an exception if fewer than TOP_K found  
D. Other (please describe)

**Why B:** The test says "len(passages) <= handbook_search.TOP_K", accepting fewer results, and an empty index should return an empty list, not crash.

[Answer]:B. Return only the actual results found, possibly fewer than TOP_K. If no results are found, return an empty list. However, if the handbook index has not been built, do not hide the error: the existing open_collection() should raise its clear error asking the user to run uv run build_index.py, and search() should allow that error to propagate.

---

## Assumptions

Based on the module prompt, existing code, and tests, I'm assuming:

1. **The handbook structure is fixed:** Each rule has exactly one heading matching `RULE_ID_PATTERN`, and rules appear in sequential order with no nesting.

2. **Chroma query returns standard format:** The `query()` method returns a dict with keys like `ids`, `distances`, `metadatas`, and `documents` as lists.

3. **No multimodal content:** All rules are text-only; no images or tables need special handling.

4. **The given embedding model works:** `embed_question()` returns a valid vector compatible with the passages' embeddings (same dimensionality, same model).

5. **Handler integration is complete:** `handler.py` already correctly calls these functions and formats the response; I only implement the three stub functions.
