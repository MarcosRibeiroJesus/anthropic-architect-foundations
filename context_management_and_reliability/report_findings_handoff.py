import json
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
INPUT_PATH = ROOT_DIR / "subagent_findings.json"
OUTPUT_PATH = ROOT_DIR / "escalation_handoff.json"

INITIAL_FINDINGS = {
    "ticket_id": "SUP-9042",
    "subagent": "billing_dispute_agent",
    "findings": [
        {
            "claim": "Eligible for full refund under policy",
            "source_type": "policy_clause",
            "source_id": "REFUND-POL-4.2",
            "tool_ref": "lookup_policy:v3",
        },
        {
            "claim": "Duplicate charge of $62.40 detected",
            "source_type": "order_record",
            "source_id": "ORD-48213",
            "tool_ref": "lookup_order:tx_991",
        },
    ],
}


@dataclass(frozen=True)
class FindingEvidence:
    claim: str
    source_type: str
    source_id: str
    tool_ref: str


def ensure_sample_input(path: Path, payload: dict) -> None:
    # Mantém o exemplo sempre executável sem depender de criação manual prévia
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_self_contained_handoff(input_path: Path, output_path: Path) -> dict:
    # 1. Lê o arquivo JSON na raiz (equivalente ao Read do artefato estruturado)
    raw = json.loads(input_path.read_text(encoding="utf-8"))

    # 2. Valida e preserva cada par claim + evidence sem reescrever em prosa livre
    paired_findings: list[FindingEvidence] = []
    for item in raw.get("findings", []):
        missing = [k for k in ("claim", "source_type", "source_id", "tool_ref") if not item.get(k)]
        if missing:
            raise ValueError(f"Achado sem proveniência obrigatória ({missing}): {item}")
        paired_findings.append(
            FindingEvidence(
                claim=item["claim"],
                source_type=item["source_type"],
                source_id=item["source_id"],
                tool_ref=item["tool_ref"],
            )
        )

    handoff = {
        "ticket_id": raw["ticket_id"],
        "origin_subagent": raw["subagent"],
        "requires_human_review": True,
        "report_findings": [asdict(f) for f in paired_findings],
    }

    # 3. Persiste o handoff estruturado para o revisor humano
    output_path.write_text(json.dumps(handoff, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return handoff


def main() -> None:
    ensure_sample_input(INPUT_PATH, INITIAL_FINDINGS)
    handoff = build_self_contained_handoff(INPUT_PATH, OUTPUT_PATH)

    print(f"Arquivo de entrada: {INPUT_PATH}")
    print(f"Arquivo de handoff: {OUTPUT_PATH}\n")
    print("--- HANDOFF AUTOCONTIDO (PROVENIÊNCIA PRESERVADA) ---")
    print(json.dumps(handoff, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

# Saída esperada (exemplo):
                                  
# Arquivo de entrada: C:\Users\mrj84\Documents\Learning\Claude Architect Foundations\anthropic-architect-foundations\context_management_and_reliability\subagent_findings.json
# Arquivo de handoff: C:\Users\mrj84\Documents\Learning\Claude Architect Foundations\anthropic-architect-foundations\context_management_and_reliability\escalation_handoff.json

# --- HANDOFF AUTOCONTIDO (PROVENIÊNCIA PRESERVADA) ---
# {
#   "ticket_id": "SUP-9042",
#   "origin_subagent": "billing_dispute_agent",
#   "requires_human_review": true,
#   "report_findings": [
#     {
#       "claim": "Eligible for full refund under policy",
#       "source_type": "policy_clause",
#       "source_id": "REFUND-POL-4.2",
#       "tool_ref": "lookup_policy:v3"
#     },
#     {
#       "claim": "Duplicate charge of $62.40 detected",
#       "source_type": "order_record",
#       "source_id": "ORD-48213",
#       "tool_ref": "lookup_order:tx_991"
#     }
#   ]
# }
