"""Simple test runner to check if module 3b works."""
import subprocess
import sys

print("Running module 3b tests...")
print("="*60)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v"],
    capture_output=True,
    text=True
)

print(result.stdout)
print(result.stderr)
print("="*60)
print(f"Exit code: {result.returncode}")

if result.returncode == 0:
    print("✓ All tests PASSED")
else:
    print("✗ Some tests FAILED")

sys.exit(result.returncode)
