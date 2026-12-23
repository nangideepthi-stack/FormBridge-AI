VERIFIED_CHECKLISTS = {
    "identity": [
        ("Identity proof", "Official identity document accepted by the issuing authority.", "Upload/office-issued identity proof"),
        ("Address proof", "Document showing the applicant's current residential address.", "Address record"),
    ],
    "general": [
        ("Application form", "The completed and signed form for the requested application.", "Completed form"),
        ("Identity proof", "A government-issued document that identifies the applicant.", "Identity document"),
    ],
}


def identify_application_type(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ("birth", "death", "certificate")):
        return "identity"
    return "general"


def build_checklist(text: str) -> tuple[str, list[dict]]:
    application_type = identify_application_type(text)
    items = [
        {"document_name": name, "description": description, "source": source, "required": True}
        for name, description, source in VERIFIED_CHECKLISTS[application_type]
    ]
    return application_type, items
