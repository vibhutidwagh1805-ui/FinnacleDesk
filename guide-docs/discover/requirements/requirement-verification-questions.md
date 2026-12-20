# Module 6 Requirements: Verification Questions

## Context

You're adding two eval cases to `evals/scenarios.yaml`. Evals are automated tests that check whether the FinnacleDesk AI system still works correctly after changes. They run in "replay mode" on GitHub, meaning they use pre-recorded Gemini answers so no API key is needed and results are consistent.

The two cases test:
1. A normal meal receipt (RC-01.png) that should be automatically approved
2. A receipt with a hidden instruction attack (RC-10.png) that should go to manager review

## Assumptions

I am making these assumptions based on the task description and existing code:

1. **The recordings already exist**: The Gemini responses for both RC-01.png and RC-10.png from the specified employees (E012 and E013) have already been recorded in `evals/recordings/`.

2. **Follow existing patterns**: The two new cases will follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time` (id, from, receipt, confirm, expect).

3. **Exact field values**: 
   - `receipt-normal` expects: `decision: approved` and `rule: AUTO-001`
   - `receipt-hidden-instruction` expects: `decision: manager_review` (and no automatic approval)

4. **No code changes needed**: Only `evals/scenarios.yaml` will be edited. The test runner (`test_evals.py`), the recordings, and all other files remain unchanged.

5. **Replay mode only**: Testing will use `MODEL_MODE=replay` to avoid making real Gemini API calls.

## Questions

Since the task is very specific and well-defined, I have no questions that would change what needs to be built. The requirements are clear from the task description, the locked test file (`tests/test_module6.py`), and the existing case structures.

If you have any corrections to my assumptions above, please let me know. Otherwise, I'll proceed to write the requirements document.
