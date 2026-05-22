from pydantic import BaseModel, Field
from typing import Literal

class ChatRequest(BaseModel):
    session_id: str = Field(default="default")
    message: str

class ChatResponse(BaseModel):
    session_id: str
    status: Literal["needs_validation", "answered", "no_data", "error"]
    assistant_message: str
    sources: list[dict] = []
    validation_token: str | None = None

class ConfirmRequest(BaseModel):
    session_id: str = Field(default="default")
    validation_token: str
    approved: bool = True
    correction: str | None = None
