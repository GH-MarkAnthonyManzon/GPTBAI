# api.py
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agent import SYSTEM, run_agent

FRONTEND = Path(__file__).parent / "gptbai.html"  # lives next to this file

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # the Vite dev server
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: dict[str, list[dict]] = {}  # in memory; lost on restart

class ChatIn(BaseModel):
    session_id: str
    message: str

@app.get("/")
def index():
    """Serve the chat UI so its relative /chat calls hit this same server."""
    return FileResponse(FRONTEND)

@app.post("/chat")
def chat(body: ChatIn):
    history = sessions.setdefault(
        body.session_id, [{"role": "system", "content": SYSTEM}]
    )
    history.append({"role": "user", "content": body.message})
    return {"answer": run_agent(history)}