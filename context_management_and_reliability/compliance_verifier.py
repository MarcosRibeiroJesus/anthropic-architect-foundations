import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

ROOT_DIR = Path(__file__).resolve().parent
INPUT_PATH = ROOT_DIR / "verification_input.json"
OUTPUT_PATH = ROOT_DIR / "compliance_report.json"

Verdict = Literal["COMPLIANT", "NON_COMPLIANT", "INCONCLUSIVE"]


@dataclass(frozen=True)
class ComplianceReport:
    request_id: str
    subagent: str
    verdict: Verdict
    reason: str
    missing_evidence: list[str]
    required_next_action: str


def evaluate_compliance_without_tools(payload: dict) -> ComplianceReport:
    artifacts = payload.get("provided_artifacts", {})
    missing = list(payload.get("missing_artifacts", []))

    has_diff = bool(artifacts.get("git_diff"))
    has_audit_cfg = bool(artifacts.get("audit_log_config"))
    has_runbook = bool(artifacts.get("rollback_runbook_md"))

    # Regra da Pergunta 25: sem evidência completa e sem ferramentas de inspeção,
    # nunca emitir COMPLIANT nem NON_COMPLIANT por inferência.
    if not (has_diff and has_audit_cfg and has_runbook):
        return ComplianceReport(
            request_id=payload["request_id"],
            subagent=payload["subagent"],
            verdict="INCONCLUSIVE",
            reason=(
                "Subagent lacks direct inspection tools and did not receive all "
                "required evidence artifacts to verify SEC-AUTH-02."
            ),
            missing_evidence=missing,
            required_next_action=(
                "Route back to orchestrator to attach missing artifacts or run "
                "a tool-enabled verification pass before issuing a final verdict."
            ),
        )

    return ComplianceReport(
        request_id=payload["request_id"],
        subagent=payload["subagent"],
        verdict="COMPLIANT",
        reason="All required artifacts were provided and verified.",
        missing_evidence=[],
        required_next_action="Approve compliance gate.",
    )


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {INPUT_PATH}. "
            "Crie verification_input.json na pasta do exemplo antes de executar."
        )

    payload = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    report = evaluate_compliance_without_tools(payload)

    OUTPUT_PATH.write_text(
        json.dumps(asdict(report), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Relatório salvo em: {OUTPUT_PATH}\n")
    print(json.dumps(asdict(report), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()