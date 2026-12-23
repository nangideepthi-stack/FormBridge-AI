import re


def find_gaps(fields: list[dict]) -> list[dict]:
    issues = []
    for field in fields:
        label = field["label"].lower()
        value = (field.get("value") or "").strip()
        if field["is_required"] and not value:
            issues.append({"field_name": field["label"], "issue": "This required field is empty.", "severity": "warning"})
        elif value:
            if "email" in label and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
                issues.append({"field_name": field["label"], "issue": "The email address format appears invalid.", "severity": "error"})
            if "phone" in label or "mobile" in label:
                digits = re.sub(r"\D", "", value)
                if len(digits) < 10:
                    issues.append({"field_name": field["label"], "issue": "The phone number should contain at least 10 digits.", "severity": "error"})
            if "pin" in label or "pincode" in label:
                if not re.fullmatch(r"\d{6}", value):
                    issues.append({"field_name": field["label"], "issue": "An Indian PIN code should contain 6 digits.", "severity": "error"})
            if "age" in label and (not value.isdigit() or not 0 < int(value) <= 120):
                issues.append({"field_name": field["label"], "issue": "Enter a plausible age between 1 and 120.", "severity": "warning"})
    return issues
