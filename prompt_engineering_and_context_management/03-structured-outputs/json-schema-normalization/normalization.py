import math
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from jsonschema import Draft202012Validator, FormatChecker

ALLOWED_FIELDS = {"invoice_date", "email", "total"}


def blank_to_none(value):
    return None if isinstance(value, str) and not value.strip() else value


def normalize_date(value):
    value = blank_to_none(value)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("invoice_date must be a string or null")
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"Unsupported or invalid invoice_date: {value!r}")


def normalize_email(value):
    value = blank_to_none(value)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("email must be a string or null")
    return value.strip().lower()


def normalize_total(value):
    value = blank_to_none(value)
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid total")
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            raise ValueError("total must be finite")
        amount = Decimal(str(value))
    elif isinstance(value, Decimal):
        amount = value
    elif isinstance(value, str):
        raw = value.strip().replace("R$", "").replace(" ", "")
        if re.fullmatch(r"\d{1,3}(?:\.\d{3})+,\d{2}", raw):
            raw = raw.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d+,\d{2}", raw):
            raw = raw.replace(",", ".")
        elif not re.fullmatch(r"\d+(?:\.\d{1,2})?", raw):
            raise ValueError(f"Unsupported total format: {value!r}")
        try:
            amount = Decimal(raw)
        except InvalidOperation as exc:
            raise ValueError("Invalid total") from exc
    else:
        raise ValueError("total must be a number, supported string, or null")
    if not amount.is_finite():
        raise ValueError("total must be finite")
    return float(amount)


def normalize_invoice(data):
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object")
    unexpected = set(data) - ALLOWED_FIELDS
    if unexpected:
        raise ValueError(f"Unexpected properties: {sorted(unexpected)}")
    return {
        "invoice_date": normalize_date(data.get("invoice_date")),
        "email": normalize_email(data.get("email")),
        "total": normalize_total(data.get("total")),
    }


def validate_invoice(data, schema):
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: (list(e.path), e.message))
    if errors:
        details = [f"{'.'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in errors]
        raise ValueError("Schema validation failed:\n- " + "\n- ".join(details))
    return True
