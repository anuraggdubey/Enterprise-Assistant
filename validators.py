import re
import uuid
from pydantic import BaseModel, field_validator, model_validator
from typing import Optional


# ── Request / Response models ──────────────────────────────────────────────────

class AskRequest(BaseModel):
    question: str
    session_id: Optional[str] = None

    @field_validator("question")
    @classmethod
    def question_must_be_valid(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("Question cannot be empty.")

        if len(v) < 3:
            raise ValueError("Question is too short. Please provide more detail.")

        if len(v) > 2000:
            raise ValueError("Question exceeds the 2000 character limit. Please be more concise.")

        if re.search(r"<script|<iframe|javascript:", v, re.IGNORECASE):
            raise ValueError("Question contains disallowed content.")

        INJECTION_PATTERNS = [
            r"ignore (all |previous |above )?instructions",
            r"you are now",
            r"disregard your",
            r"act as (a |an )?(different|new|evil|jailbreak)",
            r"system prompt",
            r"forget everything",
        ]
        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, v, re.IGNORECASE):
                raise ValueError("This type of instruction is not allowed. Please ask a genuine business question.")

        return v

    @model_validator(mode="after")
    def ensure_session_id(self) -> "AskRequest":
        if not self.session_id:
            self.session_id = str(uuid.uuid4())
        return self


class ToolCallInfo(BaseModel):
    tool: str
    input: dict
    success: bool


class AskResponse(BaseModel):
    answer: str
    session_id: str
    tool_calls: list[ToolCallInfo] = []
    turns_in_session: int = 1


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    session_id: Optional[str] = None


# ── Guardrails ─────────────────────────────────────────────────────────────────

BLOCKED_TOPICS = [
    "how to hack",
    "illegal",
    "drugs",
    "weapon",
    "violence",
    "personal relationship advice",
    "dating",
]

def check_guardrails(question: str) -> Optional[str]:
    q_lower = question.lower()
    for topic in BLOCKED_TOPICS:
        if topic in q_lower:
            return (
                f"I'm designed for enterprise business queries only. "
                f"I can't help with '{topic}'-related questions. "
                "Please ask about employees, tickets, reports, or departments."
            )
    return None
