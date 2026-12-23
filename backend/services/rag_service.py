from pathlib import Path


def find_document_context(application_type: str) -> str:
    root = Path(__file__).resolve().parents[2] / "knowledge_base" / "scheme_documents"
    matches = []
    needle = application_type.lower()
    if root.exists():
        for path in sorted(root.glob("*")):
            if path.is_file():
                text = path.read_text(encoding="utf-8", errors="ignore")
                if needle in text.lower() or not matches:
                    matches.append(text[:3000])
    return "\n".join(matches[:3])
