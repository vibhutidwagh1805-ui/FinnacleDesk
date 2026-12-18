"""Quick test of split_into_rules"""
from pathlib import Path
import build_index

HANDBOOK = Path("handbook/finance-policy.md")
text = build_index.clean_markdown(HANDBOOK.read_text(encoding="utf-8"))
rules = build_index.split_into_rules(text)

print(f"Found {len(rules)} rules")
print("\nFirst rule:")
print(f"  ID: {rules[0]['rule_id']}")
print(f"  Title: {rules[0]['title']}")
print(f"  Text length: {len(rules[0]['text'])}")
print(f"  Text preview: {rules[0]['text'][:100]}...")
print(f"  full_content starts with: {rules[0]['full_content'][:30]}")

print("\nLast rule:")
print(f"  ID: {rules[-1]['rule_id']}")
print(f"  Title: {rules[-1]['title']}")

print("\nAll rule IDs:")
for r in rules:
    print(f"  {r['rule_id']}: {r['title']}")
