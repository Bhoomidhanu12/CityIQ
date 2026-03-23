import os
import sys
from typing import Any, Dict, List, Optional

import httpx
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")

from adk_agent.agent import run_query

app = FastAPI(
    title="CityIQ - City Intelligence Agent",
    description="AI agent using Azure OpenAI to answer city questions",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if os.path.exists("frontend"):
    app.mount("/static", StaticFiles(directory="frontend"), name="static")


class QueryRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatCompletionRequest(BaseModel):
    model: str = "gpt-4o-mini"
    messages: List[Dict[str, Any]]
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


@app.get("/", response_class=HTMLResponse)
async def root():
    frontend_path = "frontend/index.html"

    if os.path.exists(frontend_path):
        with open(frontend_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())

    return HTMLResponse("""
    <html><body>
    <h1>🌆 CityIQ is running!</h1>
    <p>POST to /query with {"message": "Tell me about Tokyo"}</p>
    <p><a href="/docs">API Docs</a></p>
    </body></html>
    """)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "CityIQ Azure Agent",
        "version": "2.0.0"
    }
@app.post("/query")
async def query_agent(request: QueryRequest):
    try:
        if not request.message.strip():
            return {
                "success": False,
                "response": "Message cannot be empty"
            }

        result = await run_query(request.message)

        # ✅ HANDLE ALL CASES
        if isinstance(result, dict):
            response_text = result.get("response", str(result))
            tool_calls = result.get("tool_calls", [])
        else:
            response_text = str(result)
            tool_calls = []

        return {
            "success": True,
            "response": response_text,
            "tool_calls": tool_calls
        }

    except Exception as e:
        print("🔥 ERROR:", e)  # ← VERY IMPORTANT (see terminal)
        return {
            "success": False,
            "response": f"Error: {str(e)}"
        }

@app.post("/v1/chat/completions")
async def openai_chat_completions(request: ChatCompletionRequest):
    try:
        if not AZURE_OPENAI_API_KEY or not AZURE_OPENAI_ENDPOINT:
            return {"error": "AZURE_OPENAI_API_KEY or AZURE_OPENAI_ENDPOINT not set"}

        async with httpx.AsyncClient() as client:
            headers = {
                "api-key": AZURE_OPENAI_API_KEY,
                "Content-Type": "application/json"
            }

            payload = {
                "model": request.model,
                "messages": request.messages,
                "temperature": request.temperature,
            }

            if request.max_tokens:
                payload["max_tokens"] = request.max_tokens

            if request.stream:
                payload["stream"] = True

            response = await client.post(
                AZURE_OPENAI_ENDPOINT,
                json=payload,
                headers=headers,
                timeout=60.0
            )

            response.raise_for_status()

            return response.json()

    except Exception as e:
        return {"error": str(e)}


@app.options("/v1/chat/completions")
async def chat_options():
    return {}


@app.get("/cities")
async def list_cities():
    return {
        "supported_cities": [
            "Hyderabad", "Tokyo", "Paris", "London", "New York",
            "Bangalore", "Mumbai", "Dubai", "Singapore", "Delhi", "Chennai"
        ]
    }


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    print(f"🚀 CityIQ running on port {port}")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )

