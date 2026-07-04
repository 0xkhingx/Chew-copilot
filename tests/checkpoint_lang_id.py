"""Checkpoint: language detection."""
import sys
sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1)

from agent.language_id import detect_language

tests = [
    ("Pikin get fever since morning, e dey vomit", "pcm"),
    ("Omo mi ni iba lati owurọ", "yo"),
    ("How are you doing today?", "en"),
    ("Kedu ka i mere?", "ig"),
    ("Yaya dai? Ina kwana?", "ha"),
]

all_pass = True
for text, expected in tests:
    result = detect_language(text)
    status = "✅" if result == expected else "❌"
    if result != expected:
        all_pass = False
    print(f"{status} detect({text[:50]}) = {result} (expected {expected})")

print(f"\n{'All passed' if all_pass else 'SOME FAILED'}")
