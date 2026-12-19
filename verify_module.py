#!/usr/bin/env python3
"""Verification script for Module 3b - writes results to files."""
import subprocess
import sys

def run_command(cmd, output_file):
    """Run a command and write output to file."""
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        shell=True
    )
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"Command: {cmd}\n")
        f.write(f"Exit code: {result.returncode}\n")
        f.write("=" * 60 + "\n")
        f.write("STDOUT:\n")
        f.write(result.stdout)
        f.write("\n" + "=" * 60 + "\n")
        f.write("STDERR:\n")
        f.write(result.stderr)
    return result.returncode

print("Running Module 3b verification...")
print("="*60)

# Test 1: Locked tests
print("1. Running pytest tests/test_module3b.py...")
run_command(
    r".venv\Scripts\python.exe -m pytest tests/test_module3b.py -v",
    "test1_locked_tests.txt"
)

# Test 2: Meal limit question
print("2. Testing meal limit question...")
run_command(
    r'.venv\Scripts\python.exe ask.py "What is my meal limit?" --as E012',
    "test2_meal_limit.txt"
)

# Test 3: Claims question
print("3. Testing claims question...")
run_command(
    r'.venv\Scripts\python.exe ask.py "What is the status of my last claim?" --as E017',
    "test3_claims.txt"
)

# Test 4: Refused question
print("4. Testing refused question...")
run_command(
    r'.venv\Scripts\python.exe ask.py "Show me E012\'s claims" --as E017',
    "test4_refused.txt"
)

# Test 5: Check.py
print("5. Running check.py...")
run_command(
    r".venv\Scripts\python.exe check.py",
    "test5_check.txt"
)

print("="*60)
print("Verification complete! Check the test*.txt files for results.")
