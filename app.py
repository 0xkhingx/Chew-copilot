"""
CHEW Copilot — Gradio chat interface.
One session per chat, multi-turn memory, structured triage output.
"""

import gradio as gr
from agent.session import Session

LANG_NAMES = {"en": "English", "pcm": "Pidgin", "yo": "Yoruba", "ig": "Igbo", "ha": "Hausa"}

FLAG_LABELS = {
    "refer_now": "REFER NOW",
    "monitor": "MONITOR",
    "home_care": "HOME CARE",
}

FLAG_ICONS = {
    "refer_now": "🔴",
    "monitor": "🟡",
    "home_care": "🟢",
}

DISCLAIMER = (
    "Decision support only — not a substitute for clinical judgment."
)

TITLE = "CHEW Copilot"
DESCRIPTION = (
    "Multilingual triage assistant for Community Health Extension Workers (CHEWs). "
    "Describe a child's symptoms in English, Pidgin, Yoruba, Igbo, or Hausa. "
    "This tool does NOT diagnose disease or prescribe medication — it provides "
    "protocol-based referral guidance only."
)

_current_session: Session | None = None


def format_response(result: dict) -> str:
    lang = result.get("language", "en")
    lang_name = LANG_NAMES.get(lang, lang.upper())
    summary = result.get("summary", "")
    questions = result.get("missing_info_questions", [])
    flag = result.get("referral_flag", "monitor")
    rationale = result.get("rationale_source", "")

    flag_label = FLAG_LABELS.get(flag, flag.upper())
    flag_icon = FLAG_ICONS.get(flag, "⚪")

    lines = [
        f"🗣️ **Language:** {lang_name}",
        f"📋 **Summary:** {summary}",
    ]

    if questions:
        questions_text = "\n".join(f"  • {q}" for q in questions)
        lines.append(f"❓ **Still need to know:**\n{questions_text}")

    lines.append(f"🚦 **Referral:** {flag_icon} **{flag_label}**")

    if rationale:
        lines.append(f"📖 **Based on:** {rationale}")

    lines.append(f"⚕️ {DISCLAIMER}")

    return "\n\n".join(lines)


def respond(message: str, history: list):
    global _current_session
    if _current_session is None:
        _current_session = Session()

    result = _current_session.add_turn(message)
    return format_response(result)


demo = gr.ChatInterface(
    fn=respond,
    title=TITLE,
    description=DESCRIPTION,
    examples=[
        ["Pikin get fever since morning, e dey vomit"],
        ["My child has a mild cough, no fever, eating well"],
        ["Omo mi ni igbe gbuuru lati ana"],
    ],
)

if __name__ == "__main__":
    demo.launch()
