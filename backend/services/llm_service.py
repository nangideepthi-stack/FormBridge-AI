import httpx

from config import get_settings

settings = get_settings()


async def explain_field(label: str, raw_context: str) -> dict:
    default = {
        "explanation": f"Provide the requested {label.lower()} clearly and accurately.",
        "example": f"Example for {label}: enter a valid value from your supporting document.",
    }
    if not settings.openai_api_key:
        return {**default, "status": "fallback"}

    prompt = (
        "Explain this government-form field in simple beginner-friendly English. "
        "Return JSON with keys explanation and example. "
        f"Field: {label}. Form context: {raw_context[:1500]}"
    )
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": settings.openai_model,
                    "temperature": 0.2,
                    "messages": [
                        {"role": "system", "content": "You explain government forms safely. Never invent official requirements."},
                        {"role": "user", "content": prompt},
                    ],
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            import json
            result = json.loads(response.json()["choices"][0]["message"]["content"])
            return {
                "explanation": str(result.get("explanation", default["explanation"])),
                "example": str(result.get("example", default["example"])),
                "status": "llm",
            }
    except Exception:
        return {**default, "status": "fallback"}
