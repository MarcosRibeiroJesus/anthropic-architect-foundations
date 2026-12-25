import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT_DIR / "dashboard_legacy_modules_schema.json"
OUTPUT_PATH = ROOT_DIR / "dashboard_payload.json"


def build_claude_print_command(prompt: str, schema_path: Path) -> list[str]:
    schema_text = schema_path.read_text(encoding="utf-8")
    return [
        "claude",
        "-p",
        prompt,
        "--bare",
        "--output-format",
        "json",
        "--json-schema",
        schema_text,
    ]


def validate_against_basic_schema(payload: dict[str, Any]) -> None:
    if not isinstance(payload.get("scanned_at"), str) or not payload["scanned_at"]:
        raise ValueError("Campo 'scanned_at' ausente ou inválido.")
    modules = payload.get("modules")
    if not isinstance(modules, list):
        raise ValueError("Campo 'modules' deve ser uma lista.")
    for item in modules:
        if not isinstance(item, dict):
            raise ValueError("Item de 'modules' deve ser um objeto.")
        for key in ("name", "risk_level", "owner"):
            if key not in item:
                raise ValueError(f"Chave obrigatória '{key}' ausente em module: {item}")
        if item["risk_level"] not in {"low", "medium", "high"}:
            raise ValueError(f"risk_level inválido: {item['risk_level']}")


def parse_cli_envelope(raw_stdout: str) -> dict[str, Any]:
    envelope = json.loads(raw_stdout)

    # Em --output-format json + --json-schema, o dado validado fica em structured_output
    # (não em 'result', que pode conter texto livre ou envelope de execução).
    structured = envelope.get("structured_output")
    if not isinstance(structured, dict):
        raise RuntimeError(
            "Execução não retornou 'structured_output' válido. "
            "Verifique exit status e schema antes de atualizar o dashboard."
        )

    validate_against_basic_schema(structured)
    return {
        "session_id": envelope.get("session_id"),
        "is_error": envelope.get("is_error", False),
        "structured_output": structured,
    }


def simulate_cli_envelope() -> str:
    # Simula o envelope retornado por `claude -p --bare --output-format json --json-schema ...`
    simulated = {
        "session_id": "sess_q18_demo",
        "is_error": False,
        "result": "Relatório gerado com sucesso (texto livre ignorado pelo parser).",
        "structured_output": {
            "scanned_at": "2026-12-24T22:10:00-03:00",
            "modules": [
                {"name": "billing-core", "risk_level": "high", "owner": "payments-team"},
                {"name": "legacy-notifier", "risk_level": "medium", "owner": None},
            ],
        },
    }
    return json.dumps(simulated, ensure_ascii=False)


def main() -> None:
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema não encontrado: {SCHEMA_PATH}")

    prompt = "List legacy modules in this repository and classify their risk_level."
    cmd = build_claude_print_command(prompt, SCHEMA_PATH)
    print("Comando equivalente (CLI):")
    print(" ", " ".join(cmd[:6]), "<json-schema>\n")

    if shutil.which("claude") and False:
        # Troque `and False` para rodar de fato na CLI quando quiser testar com API/auth.
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=False)
        if proc.returncode != 0:
            raise RuntimeError(f"CLI falhou (exit {proc.returncode}): {proc.stderr}")
        raw_stdout = proc.stdout
    else:
        raw_stdout = simulate_cli_envelope()

    parsed = parse_cli_envelope(raw_stdout)
    OUTPUT_PATH.write_text(
        json.dumps(parsed, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Payload salvo em: {OUTPUT_PATH}\n")
    print(json.dumps(parsed, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

# Exemplo de saída (simulada):
# Comando equivalente (CLI):
#   claude -p List legacy modules in this repository and classify their risk_level. --bare --output-format json <json-schema>

# Payload salvo em: C:\Users\mrj84\Documents\Learning\Claude Architect Foundations\anthropic-architect-foundations\claude_code_configuration_and_workflows\dashboard_payload.json

# {
#   "session_id": "sess_q18_demo",
#   "is_error": false,
#   "structured_output": {
#     "scanned_at": "2026-12-24T22:10:00-03:00",
#     "modules": [
#       {
#         "name": "billing-core",
#         "risk_level": "high",
#         "owner": "payments-team"
#       },
#       {
#         "name": "legacy-notifier",
#         "risk_level": "medium",
#         "owner": null
#       }
#     ]
#   }
# }