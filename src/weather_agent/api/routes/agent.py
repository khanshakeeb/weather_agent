# src/weather_agent/api/routes/agent.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from weather_agent.agents.my_agent import build_agent

router = APIRouter()
agent = build_agent()  # build once, reuse across requests


# ── Request / Response models ─────────────────
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


# ── Endpoints ────────────────────────────────
@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = agent.invoke({
            "messages": [
                {"role": "user", "content": request.message}
            ]
        })
        return ChatResponse(response=result["messages"][-1].content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))