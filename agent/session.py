"""
Multi-turn session memory for CHEW Copilot.
Accumulates symptoms, tracks asked questions, injects full context each turn.
"""

import uuid
import json

from agent.language_id import detect_language
from agent.translate import translate_query
from agent.core import handle_turn
from rag.retrieve import retrieve

_sessions: dict[str, "Session"] = {}


class Session:
    def __init__(self):
        self.session_id: str = uuid.uuid4().hex[:8]
        self.detected_language: str | None = None
        self.symptoms: list[str] = []
        self.asked_questions: list[str] = []
        self.turn_history: list[dict] = []

    def add_turn(self, user_message: str) -> dict:
        # 1. Detect language on first turn only; reuse thereafter
        if self.detected_language is None:
            self.detected_language = detect_language(user_message)

        # 2. Translate query to English for retrieval, then retrieve
        if self.symptoms:
            symptom_summary = "; ".join(self.symptoms[-3:])
            retrieval_query = f"{symptom_summary}. {user_message}"
        else:
            retrieval_query = user_message

        retrieval_query_en = translate_query(retrieval_query, self.detected_language)
        chunks = retrieve(retrieval_query_en, k=4)

        # 3. Build combined user message with session history
        if self.symptoms:
            history_lines = [f"{i+1}. {s}" for i, s in enumerate(self.symptoms[-6:])]
            combined_message = (
                "Previous reports from this session:\n"
                + "\n".join(history_lines)
                + f"\n\nNew report: {user_message}\n\n"
                "Provide triage guidance incorporating ALL symptoms reported so far in this session."
            )
        else:
            combined_message = user_message

        # 4. Build session_context for system prompt (lightweight, just questions asked)
        session_context = None
        if self.asked_questions:
            session_context = (
                "Questions already asked this session: "
                + "; ".join(self.asked_questions[-6:])
                + "\nDo not repeat these questions unless the caregiver didn't answer them."
            )

        # 5. Call handle_turn with full context
        result = handle_turn(
            user_message=combined_message,
            retrieved_chunks=chunks,
            detected_lang=self.detected_language,
            session_context=session_context,
        )

        # 5. Update session state from the structured response
        self.symptoms.append(user_message)
        new_questions = result.get("missing_info_questions", [])
        for q in new_questions:
            if q not in self.asked_questions:
                self.asked_questions.append(q)

        self.turn_history.append({"role": "user", "content": user_message})
        self.turn_history.append({"role": "assistant", "content": json.dumps(result, ensure_ascii=False)})

        return result


def create_session() -> str:
    session = Session()
    _sessions[session.session_id] = session
    return session.session_id


def get_session(session_id: str) -> Session | None:
    return _sessions.get(session_id)
