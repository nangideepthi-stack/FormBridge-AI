from services.llm_service import explain_field
from services.translation_service import translate


async def explain_fields(fields: list[dict], context: str, language: str) -> list[dict]:
    for field in fields:
        result = await explain_field(field["label"], context)
        translated, status = await translate(result["explanation"], language)
        field["explanation"] = result["explanation"]
        field["example"] = result["example"]
        field["translated_explanation"] = translated
        field["ai_status"] = status if status != "none" else result["status"]
    return fields
