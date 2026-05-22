import uuid
from app.services.vector_service import vector_service
from app.services.llm_service import llm_service

_sessions: dict[str, dict] = {}

def _is_confirm(text: str) -> bool:
    return text.strip().lower() in {"yes", "y", "confirm", "approved", "ok", "okay", "go ahead", "proceed"}

class TwoWayValidationAgent:
    """Two-way agent loop:
    1. User asks.
    2. Agent retrieves evidence and proposes an interpretation.
    3. User validates/corrects.
    4. Agent answers and asks the next validation question.
    """

    def chat(self, session_id: str, message: str) -> dict:
        state = _sessions.setdefault(session_id, {})

        if state.get("pending") and _is_confirm(message):
            return self.confirm(session_id, state["pending"]["token"], True)

        if state.get("pending") and not _is_confirm(message):
            state["pending"]["interpretation"] += f" User correction: {message}"
            return self.confirm(session_id, state["pending"]["token"], True)

        retrieved = vector_service.search(message, k=5)
        if not retrieved:
            return {
                "session_id": session_id,
                "status": "no_data",
                "assistant_message": "I do not have indexed data yet. Upload a PDF, CSV, TXT, or run the SEG Open Data helper script, then ask again.",
                "sources": [],
                "validation_token": None,
            }

        top_sources = sorted({r["source"] for r in retrieved[:3]})
        interpretation = (
            f"You want me to answer this research/operations question: '{message}'. "
            f"I will ground the answer in these indexed sources: {', '.join(top_sources)}. "
            "I will avoid unsupported operational claims and will mark assumptions."
        )
        token = str(uuid.uuid4())
        state["pending"] = {
            "token": token,
            "question": message,
            "interpretation": interpretation,
            "retrieved": retrieved,
        }
        return {
            "session_id": session_id,
            "status": "needs_validation",
            "assistant_message": interpretation + "\n\nPlease reply 'confirm' to proceed, or correct my interpretation/dataset focus.",
            "sources": self._sources(retrieved),
            "validation_token": token,
        }

    def confirm(self, session_id: str, validation_token: str, approved: bool, correction: str | None = None) -> dict:
        state = _sessions.setdefault(session_id, {})
        pending = state.get("pending")
        if not pending or pending["token"] != validation_token:
            return {
                "session_id": session_id,
                "status": "error",
                "assistant_message": "Validation token expired or not found. Please ask your question again.",
                "sources": [],
                "validation_token": None,
            }
        if not approved:
            state.pop("pending", None)
            return {
                "session_id": session_id,
                "status": "needs_validation",
                "assistant_message": "Got it. Please restate the question with the dataset, workflow, or assumption I should use.",
                "sources": [],
                "validation_token": None,
            }
        interpretation = pending["interpretation"]
        if correction:
            interpretation += f" Correction from user: {correction}"
        answer = llm_service.answer(pending["question"], interpretation, pending["retrieved"])
        sources = self._sources(pending["retrieved"])
        state.pop("pending", None)
        state["last_answer"] = answer
        return {
            "session_id": session_id,
            "status": "answered",
            "assistant_message": answer,
            "sources": sources,
            "validation_token": None,
        }

    def _sources(self, retrieved: list[dict]) -> list[dict]:
        return [
            {"source": r["source"], "chunk": r["chunk"], "score": round(r.get("score", 0), 3), "preview": r["text"][:180]}
            for r in retrieved
        ]

agent = TwoWayValidationAgent()
