"""Checkpoint: multi-turn session memory."""
import sys, json
sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1)

from agent.session import Session

s = Session()

print("=== Turn 1 ===")
r1 = s.add_turn("Pikin get fever since morning")
print(f"  Flag: {r1['referral_flag']}")
print(f"  Summary: {r1['summary']}")
print(f"  Questions: {r1['missing_info_questions']}")
print(f"  Protocol: {r1['rationale_source']}")

print("\n=== Turn 2 ===")
r2 = s.add_turn("E dey vomit too, no wan chop")
print(f"  Flag: {r2['referral_flag']}")
print(f"  Summary: {r2['summary']}")
print(f"  Questions: {r2['missing_info_questions']}")
print(f"  Protocol: {r2['rationale_source']}")

print("\n=== Turn 3 ===")
r3 = s.add_turn("Fever don tey since yesterday")
print(f"  Flag: {r3['referral_flag']}")
print(f"  Summary: {r3['summary']}")
print(f"  Questions: {r3['missing_info_questions']}")
print(f"  Protocol: {r3['rationale_source']}")

# Memory check: turn 3 should reflect ALL three pieces of info
summary3 = r3.get("summary", "").lower()
print("\n=== Memory Check ===")
checks = {
    "fever mentioned": "fever" in summary3,
    "vomiting mentioned": "vomit" in summary3,
    "duration mentioned": "yesterday" in summary3 or "morning" in summary3 or "since" in summary3 or "day" in summary3,
}
all_ok = True
for label, ok in checks.items():
    status = "✅" if ok else "❌"
    if not ok:
        all_ok = False
    print(f"  {status} {label}")

print(f"\n{'✅ All memory checks passed' if all_ok else '❌ Memory not wired correctly'}")
print(f"Symptoms accumulated: {len(s.symptoms)}")
print(f"Questions accumulated: {len(s.asked_questions)}")
