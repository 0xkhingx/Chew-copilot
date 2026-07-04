"""
CLI demo runner using the new Session-based API.
"""

import sys, json
sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1)

from agent.session import Session

CASES = [
    {
        "name": "Case 1: Fever + vomiting (Pidgin) → REFER NOW",
        "turns": [
            "Pikin get fever since morning",
            "E dey vomit too, no wan chop",
        ],
    },
    {
        "name": "Case 2: Mild cough (English) → HOME CARE",
        "turns": [
            "My child has a mild cough, no fever, eating and playing normally",
            "Cough started 2 days ago, I counted 35 breaths per minute, he's 3 years old",
        ],
    },
    {
        "name": "Case 3: Diarrhea with some dehydration (Yoruba) → MONITOR",
        "turns": [
            "Omo mi ni igbe gbuuru",
            "O ngbiya lati mu omi, o si nira, sugbon ko si oju ti o wo",
        ],
    },
]


def run():
    for case in CASES:
        print(f"\n{'=' * 60}")
        print(f"  {case['name']}")
        print(f"{'=' * 60}")

        s = Session()
        for i, turn in enumerate(case["turns"]):
            print(f"\n  >>> Turn {i + 1}: {turn}")
            result = s.add_turn(turn)
            print(f"  Language: {result.get('language', '?')}")
            print(f"  Summary: {result.get('summary', '?')}")
            print(f"  Flag: {result.get('referral_flag', '?')}")
            print(f"  Protocol: {result.get('rationale_source', '?')}")
            if result.get("missing_info_questions"):
                for q in result["missing_info_questions"]:
                    print(f"    ? {q}")

        print(f"\n  Flags used: {[case['name'].split('→')[-1].strip() for case in CASES]}")
    print("\nDone.")


if __name__ == "__main__":
    run()
