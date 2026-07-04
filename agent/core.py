"""
Core triage logic: handle a single user turn, combining system prompt,
retrieved protocol chunks, and user message into a BTL call.
"""

import json
import re

from agent.btl_client import chat
from agent.system_prompt import SYSTEM_PROMPT


class TriageError(Exception):
    pass


def _strip_markdown_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*\n?", "", text)
        text = re.sub(r"\s*\n?```$", "", text)
    return text.strip()


def handle_turn(
    user_message: str,
    retrieved_chunks: list[dict],
    detected_lang: str,
    session_context: str | None = None,
) -> dict:
    protocol_context = "\n\n".join(
        f"[{c['id']}] ({c['section']}): {c['text']}" for c in retrieved_chunks
    )

    session_block = f"\n\n## SESSION CONTEXT\n{session_context}" if session_context else ""

    system_message = (
        SYSTEM_PROMPT
        + session_block
        + f"\n\n## RETRIEVED PROTOCOL CONTEXT (use these sections for grounding)\n{protocol_context}"
        + f"\n\n## TARGET LANGUAGE\nRespond in language code: {detected_lang}"
    )

    raw = chat(
        messages=[{"role": "user", "content": user_message}],
        system=system_message,
    )

    cleaned = _strip_markdown_fences(raw)

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise TriageError(
            f"Failed to parse model response as JSON: {e}\nRaw response: {raw[:500]}"
        )

    required = {"language", "summary", "missing_info_questions", "referral_flag", "rationale_source"}
    missing = required - set(result.keys())
    if missing:
        raise TriageError(f"Response missing required fields: {missing}. Got: {result}")

    if result.get("referral_flag") not in ("refer_now", "monitor", "home_care"):
        raise TriageError(
            f"Invalid referral_flag: '{result.get('referral_flag')}'. "
            f"Must be one of: refer_now, monitor, home_care"
        )

    return result
