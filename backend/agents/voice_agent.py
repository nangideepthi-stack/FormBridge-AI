from services.voice_service import regional_response


def answer(question: str, language: str, form_context: str = "") -> dict:
    lowered = question.lower()
    if "required" in lowered or "document" in lowered:
        answer_text = "Check the document checklist. Mark a document only when you have a valid copy."
    elif "field" in lowered or "what" in lowered:
        answer_text = "Open the explanation page and read each field one by one."
    else:
        answer_text = "Please ask about a specific form field or required document."
    if form_context:
        answer_text += " This response is based on the uploaded form text."
    return regional_response(answer_text, language)
