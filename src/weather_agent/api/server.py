# src/weather_agent/api/server.py
from fastapi import FastAPI
from weather_agent.api.routes.agent import router as agent_router

app = FastAPI(
    title="Weather Agent API",
    version="1.0.0",
)

app.include_router(agent_router, prefix="/agent", tags=["agent"])


@app.get("/health")
def health():
    return {"status": "ok"}