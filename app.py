import os
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY") or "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"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

app = FastAPI(
    title="SHOFI-CODEX AI API",
    version="1.0.0",
    description="AI Chat API powered by Groq",
)


@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "SHOFI'S AI API is running!",
        "endpoint": "/api/ai/gpt?q=Hello",
    }


@app.get("/api/ai/gpt")
async def gpt_endpoint(
    q: str = Query(..., description="Your question or prompt")
):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "openai/gpt-oss-20b",
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful AI assistant. Always reply in the same language as the user.",
            },
            {
                "role": "user",
                "content": q,
            },
        ],
        "temperature": 0.7,
        "max_tokens": 1024,
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            res = await client.post(GROQ_URL, headers=headers, json=payload)
            res.raise_for_status()
            data = res.json()

        raw_reply = data["choices"][0]["message"].get("content") or ""
        reply = raw_reply.strip()

        return {
            "creator": "shofi codex",
            "status": True,
            "question": q,
            "reply": f"I'm shofi's Ai, {reply}",
        }

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=e.response.text,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )