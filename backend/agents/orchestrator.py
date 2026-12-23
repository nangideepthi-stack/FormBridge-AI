from agents.form_reader import read_fields
from agents.language_agent import explain_fields
from agents.document_agent import build_checklist
from agents.gap_finder import find_gaps


async def analyze_form(text: str, language: str) -> dict:
    fields = await read_fields(text)
    fields = await explain_fields(fields, text, language)
    application_type, documents = build_checklist(text)
    gaps = find_gaps(fields)
    return {
        "fields": fields,
        "application_type": application_type,
        "documents": documents,
        "gaps": gaps,
        "summary": f"Detected {len(fields)} fields, {len(documents)} document requirements, and {len(gaps)} issues.",
    }
