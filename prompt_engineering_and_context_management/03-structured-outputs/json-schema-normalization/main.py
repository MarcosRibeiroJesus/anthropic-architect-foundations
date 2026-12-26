import json
from pathlib import Path
from normalization import normalize_invoice, validate_invoice

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / "schema.json").read_text(encoding="utf-8"))


def process_invoice(raw):
    try:
        result = normalize_invoice(raw)
        validate_invoice(result, SCHEMA)
        return {"ok": True, "data": result, "error": None}
    except (ValueError, TypeError) as exc:
        return {"ok": False, "data": None, "error": str(exc)}


if __name__ == "__main__":
    cases = {
        "valid Brazilian input": {"invoice_date": "26/12/2026", "email": " CUSTOMER@EXAMPLE.COM ", "total": "R$ 1.234,56"},
        "missing information": {},
        "invalid date": {"invoice_date": "31/02/2026", "email": "customer@example.com", "total": 100},
        "invalid email": {"invoice_date": "2026-12-26", "email": "not-an-email", "total": 100},
        "negative total": {"invoice_date": "2026-12-26", "email": "customer@example.com", "total": -10},
        "unexpected property": {"invoice_date": "2026-12-26", "email": "customer@example.com", "total": 100, "currency": "BRL"},
    }
    for name, payload in cases.items():
        print(f"\n--- {name} ---")
        print(json.dumps(process_invoice(payload), indent=2, ensure_ascii=False))
