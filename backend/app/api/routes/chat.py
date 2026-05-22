from fastapi import APIRouter
from app.models.chat_models import ChatRequest, ChatResponse, ConfirmRequest
from app.services.agent_service import agent

router = APIRouter(prefix="/api", tags=["chat"])

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    return agent.chat(req.session_id, req.message)

@router.post("/confirm", response_model=ChatResponse)
def confirm(req: ConfirmRequest):
    return agent.confirm(req.session_id, req.validation_token, req.approved, req.correction)
