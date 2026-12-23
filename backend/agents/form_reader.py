import re


async def read_fields(text: str) -> list[dict]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    fields = []
    for line in lines:
        cleaned = re.sub(r"\s+", " ", line).strip(" :-")
        if len(cleaned) < 3:
            continue
        match = re.match(r"^([^:]{2,80}?)(?:\s*[:=\-]\s*(.*))?$", cleaned)
        label = match.group(1).strip() if match else cleaned[:80]
        value = match.group(2).strip() if match and match.group(2) else ""
        if re.search(r"\b(name|date|address|mobile|phone|email|age|gender|aadhaar|pan|account|district|state|village|pin|pincode)\b", label, re.I):
            required = True
        else:
            required = bool(re.search(r"\b(required|mandatory|compulsory)\b", cleaned, re.I))
        fields.append({
            "name": re.sub(r"[^a-z0-Z]+", "_", label.lower()).strip("_")[:100] or "field",
            "label": label[:255],
            "value": value[:5000],
            "is_required": required,
        })
    unique = []
    seen = set()
    for field in fields:
        if field["name"] not in seen:
            seen.add(field["name"])
            unique.append(field)
    return unique[:100]
