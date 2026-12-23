import httpx

from config import get_settings

settings = get_settings()
FALLBACK_LABEL = "[Translation unavailable - English shown]"


async def translate(text: str, target_language: str) -> tuple[str, str]:
    if target_language in {"", "en"}:
        return text, "none"
    if not settings.azure_translator_key:
        return f"{FALLBACK_LABEL}: {text}", "fallback"

    url = f"{settings.azure_translator_endpoint.rstrip('/')}/translate"
    headers = {
        "Ocp-Apim-Subscription-Key": settings.azure_translator_key,
        "Content-Type": "application/json",
    }
    if settings.azure_translator_region:
        headers["Ocp-Apim-Subscription-Region"] = settings.azure_translator_region

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                url,
                params={"api-version": "3.0", "to": target_language},
                headers=headers,
                json=[{"text": text}],
            )
            response.raise_for_status()
            data = response.json()
            return data[0]["translations"][0]["text"], "azure"
    except Exception:
        return f"{FALLBACK_LABEL}: {text}", "fallback"
