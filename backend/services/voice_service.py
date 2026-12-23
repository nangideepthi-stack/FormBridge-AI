def regional_response(text: str, language: str) -> dict:
    prefix = {
        "te": "వాయిస్ సహాయం",
        "hi": "वॉइस सहायता",
        "ta": "குரல் உதவி",
        "kn": "ಧ್ವನಿ ಸಹಾಯ",
    }.get(language, "Voice assistance")
    return {
        "reply": f"{prefix}: {text}",
        "speech_language": {"te": "te-IN", "hi": "hi-IN", "ta": "ta-IN", "kn": "kn-IN"}.get(language, "en-US"),
    }
