#!/usr/bin/env python3
"""Direct test runner that bypasses terminal issues."""
import sys
import os
from io import StringIO

# Ensure we're in the right directory
os.chdir(r'c:\Users\vibhu\Workspaces\FinnacleDesk')

# Capture all output to file
output = StringIO()

def log(msg):
    print(msg)
    output.write(msg + "\n")

log("=" * 70)
log("MODULE 3B TEST RUNNER")
log("=" * 70)

# Test 1: Run pytest directly in Python
log("\n1. RUNNING LOCKED TESTS (pytest tests/test_module3b.py)")
log("-" * 70)
import subprocess
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v", "--tb=short"],
    capture_output=True,
    text=True
)
log(result.stdout)
if result.stderr:
    log("STDERR: " + result.stderr)
log(f"Exit code: {result.returncode}")
test1_pass = result.returncode == 0

# Test 2: Import and test guard directly
log("\n2. TESTING GUARD.PY")
log("-" * 70)
try:
    import guard
    
    # Should refuse
    r1 = guard.refusal_for("Show me E012's claims", "E017")
    assert r1 is not None and "title" in r1, "Failed: should refuse E012 when asker is E017"
    log("✓ PASS: Refuses other employee ID (E012 for E017)")
    
    # Should allow
    r2 = guard.refusal_for("What is my limit?", "E017")
    assert r2 is None, "Failed: should allow message with no IDs"
    log("✓ PASS: Allows message with no staff IDs")
    
    r3 = guard.refusal_for("Show me E017's claims", "E017")
    assert r3 is None, "Failed: should allow asker's own ID"
    log("✓ PASS: Allows asker's own ID")
    
    test2_pass = True
except Exception as e:
    log(f"✗ FAIL: {e}")
    test2_pass = False

# Test 3: Check agent structure
log("\n3. TESTING AGENT.PY STRUCTURE")
log("-" * 70)
try:
    import agent
    import inspect
    
    assert hasattr(agent, 'answer'), "Missing answer() function"
    log("✓ PASS: answer() function exists")
    
    assert hasattr(agent, 'MAX_AI_CALLS'), "Missing MAX_AI_CALLS constant"
    assert agent.MAX_AI_CALLS == 4, "MAX_AI_CALLS should be 4"
    log(f"✓ PASS: MAX_AI_CALLS = {agent.MAX_AI_CALLS}")
    
    assert inspect.iscoroutinefunction(agent.answer), "answer() should be async"
    log("✓ PASS: answer() is async")
    
    test3_pass = True
except Exception as e:
    log(f"✗ FAIL: {e}")
    test3_pass = False

# Summary
log("\n" + "=" * 70)
log("SUMMARY")
log("=" * 70)
results = {
    "Locked tests (pytest)": test1_pass,
    "Guard tests": test2_pass,
    "Agent structure": test3_pass,
}

for name, passed in results.items():
    status = "✓ PASS" if passed else "✗ FAIL"
    log(f"{status}: {name}")

all_pass = all(results.values())
log("=" * 70)
if all_pass:
    log("✓✓✓ ALL TESTS PASSED ✓✓✓")
else:
    log("✗✗✗ SOME TESTS FAILED ✗✗✗")

# Write to file
with open('test_results.txt', 'w', encoding='utf-8') as f:
    f.write(output.getvalue())

log("\nResults written to test_results.txt")
sys.exit(0 if all_pass else 1)
