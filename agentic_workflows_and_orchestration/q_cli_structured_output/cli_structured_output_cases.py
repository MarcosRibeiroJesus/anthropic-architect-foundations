import json
import re
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT_DIR / "user_audit_schema.json"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def build_headless_command(prompt: str, schema_text: str, use_schema: bool = True) -> list[str]:
    cmd = ["claude", "-p", prompt, "--bare", "--output-format", "json"]
    if use_schema:
        cmd.extend(["--json-schema", schema_text])
    return cmd


def validate_semantic_rules(data: dict[str, Any]) -> None:
    """Regras semânticas que --json-schema não impõe sozinho (ex.: format: email)."""
    email = data.get("owner_email", "")
    if not isinstance(email, str) or not EMAIL_RE.match(email):
        raise ValueError(f"owner_email inválido pela validação semântica: {email!r}")

    issues = data.get("open_issues")
    if not isinstance(issues, int) or isinstance(issues, bool) or issues < 0:
        raise ValueError(f"open_issues inválido: {issues!r}")


def handle_cli_response(
    exit_code: int,
    raw_stdout: str,
    used_json_schema: bool = True,
) -> dict[str, Any]:
    # 1. Sempre checar exit code antes de tentar parsear o envelope
    if exit_code != 0:
        raise RuntimeError(f"CLI falhou com exit_code={exit_code}. Abortando pipeline.")

    envelope = json.loads(raw_stdout)

    # 2. Sempre checar is_error dentro do envelope JSON
    if envelope.get("is_error") is True:
        raise RuntimeError(
            f"Envelope retornou is_error=True: {envelope.get('result', 'sem detalhes')}"
        )

    # 3. Se usou --json-schema, isole structured_output (ignore texto livre em .result)
    if used_json_schema:
        structured = envelope.get("structured_output")
        if not isinstance(structured, dict):
            raise RuntimeError(
                "Ausência de 'structured_output' mesmo com --json-schema ativo."
            )
        validate_semantic_rules(structured)
        return {
            "source_field": "structured_output",
            "payload": structured,
            "human_log_ignored": envelope.get("result"),
        }

    # 4. Se NÃO usou --json-schema, os dados ficam em .result
    return {
        "source_field": "result",
        "payload": envelope.get("result"),
        "human_log_ignored": None,
    }


def run_case(title: str, exit_code: int, envelope: dict[str, Any], used_schema: bool) -> None:
    print(f"\n=== {title} ===")
    try:
        outcome = handle_cli_response(
            exit_code=exit_code,
            raw_stdout=json.dumps(envelope, ensure_ascii=False),
            used_json_schema=used_schema,
        )
        print("[OK]", json.dumps(outcome, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(f"[BLOQUEADO] {type(exc).__name__}: {exc}")


def main() -> None:
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de suporte não encontrado: {SCHEMA_PATH}. "
            "Crie user_audit_schema.json na pasta do exemplo."
        )

    schema_text = SCHEMA_PATH.read_text(encoding="utf-8")
    cmd = build_headless_command("Audit payments service", schema_text, use_schema=True)
    print("Comando CLI recomendado (CI/CD noturno):")
    print(" ", " ".join(cmd[:6]), "<json-schema>")

    # Caso 1: Sucesso com --json-schema (structured_output preenchido, result é só prosa)
    run_case(
        "1. Sucesso com --json-schema -> usar structured_output",
        exit_code=0,
        used_schema=True,
        envelope={
            "is_error": False,
            "result": "Auditoria concluída com sucesso (texto livre para log).",
            "structured_output": {
                "service": "payments-api",
                "status": "ok",
                "owner_email": "payments@empresa.com",
                "open_issues": 0,
            },
        },
    )

    # Caso 2: Edge case - exit_code != 0
    run_case(
        "2. Edge case: exit_code != 0 (interromper antes do jq)",
        exit_code=1,
        used_schema=True,
        envelope={
            "is_error": True,
            "result": "API timeout",
        },
    )

    # Caso 3: Edge case - exit_code 0, mas is_error=True no envelope
    run_case(
        "3. Edge case: is_error=True no envelope",
        exit_code=0,
        used_schema=True,
        envelope={
            "is_error": True,
            "result": "Falha ao validar schema na saída.",
            "structured_output": None,
        },
    )

    # Caso 4: Edge case - estrutura válida no schema, mas format:email inválido
    run_case(
        "4. Edge case: falha semântica (owner_email inválido)",
        exit_code=0,
        used_schema=True,
        envelope={
            "is_error": False,
            "result": "Auditoria concluída.",
            "structured_output": {
                "service": "payments-api",
                "status": "degraded",
                "owner_email": "nao-e-um-email",
                "open_issues": 2,
            },
        },
    )

    # Caso 5: Sem --json-schema -> saída vem em .result
    run_case(
        "5. Sem --json-schema -> ler de .result",
        exit_code=0,
        used_schema=False,
        envelope={
            "is_error": False,
            "result": "Resumo livre: 2 alertas encontrados em payments-api.",
        },
    )


if __name__ == "__main__":
    main()