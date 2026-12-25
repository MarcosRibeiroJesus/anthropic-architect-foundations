import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
INPUT_PATH = ROOT_DIR / "vendor_lookup_raw.json"
OUTPUT_PATH = ROOT_DIR / "vendor_lookup_trimmed.json"

# Apenas os 3 campos exigidos pelo passo de extração da Pergunta 47.
EXTRACTION_FIELDS = ("vendor_id", "legal_name", "tax_id")


def trim_vendor_lookup_response(raw_payload: dict, allowed_fields: tuple[str, ...]) -> dict:
    vendor = raw_payload.get("vendor_record", {})
    trimmed_vendor = {field: vendor.get(field) for field in allowed_fields}

    return {
        "tool": "vendor_lookup",
        "invoice_id": raw_payload["invoice_id"],
        "trimmed_fields": list(allowed_fields),
        "dropped_field_count": max(0, len(vendor) - len(trimmed_vendor)),
        "tool_result": trimmed_vendor,
    }


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {INPUT_PATH}. "
            "Crie vendor_lookup_raw.json na raiz antes de executar."
        )

    raw_payload = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    trimmed = trim_vendor_lookup_response(raw_payload, EXTRACTION_FIELDS)

    OUTPUT_PATH.write_text(
        json.dumps(trimmed, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    raw_chars = len(json.dumps(raw_payload["vendor_record"], ensure_ascii=False))
    trimmed_chars = len(json.dumps(trimmed["tool_result"], ensure_ascii=False))

    print(f"Saída salva em: {OUTPUT_PATH}")
    print(f"Tamanho do tool_result: {raw_chars} chars -> {trimmed_chars} chars\n")
    print(json.dumps(trimmed, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

# Saída esperada (exemplo):
# Tamanho do tool_result: 1217 chars -> 93 chars

# {
#   "tool": "vendor_lookup",
#   "invoice_id": "INV-2026-012",
#   "trimmed_fields": [
#     "vendor_id",
#     "legal_name",
#     "tax_id"
#   ],
#   "dropped_field_count": 36,
#   "tool_result": {
#     "vendor_id": "VND-884",
#     "legal_name": "Acme Supplies Ltda.",
#     "tax_id": "12.345.678/0001-90"
#   }
# }