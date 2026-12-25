import json
import os

import httpx
from dotenv import load_dotenv

load_dotenv()


async def explain_field(label: str, raw_context: str) -> dict:
    default = {
        "explanation": f"Provide the requested {label.lower()} clearly and accurately.",
        "example": f"Example for {label}: enter a valid value from your supporting document.",
    }
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY not found")
        return {**default, "status": "fallback"}

    prompt = (
        "Explain this government-form field in simple beginner-friendly English. "
        "Return JSON with keys explanation and example. "
        f"Field: {label}. Form context: {raw_context[:1500]}"
    )
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": "gemini-3.8-flash",
                    "messages": [
                        {"role": "system", "content": "You explain government forms safely. Never invent official requirements."},
                        {"role": "user", "content": prompt},
                    ],
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            result = json.loads(response.json()["choices"][0]["message"]["content"])
            return {
                "explanation": str(result.get("explanation", default["explanation"])),
                "example": str(result.get("example", default["example"])),
                "status": "llm",
            }
    except Exception as error:
        print("Gemini error:", error)
        return {**default, "status": "fallback"}
