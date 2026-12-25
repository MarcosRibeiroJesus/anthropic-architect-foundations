import json
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
INPUT_PATH = ROOT_DIR / "session_orders_transcript.json"
OUTPUT_PATH = ROOT_DIR / "compacted_summary.json"


@dataclass(frozen=True)
class CompactionFact:
    order_id: str
    origin_tool: str
    fact: str


def build_compaction_instruction() -> str:
    # Instrução de compactação alinhada a threshold compaction / context editing:
    # proíbe resumo solto sem vínculo ao order_id e ao lookup_order de origem.
    return (
        "Summarize earlier turns for compaction, but preserve provenance for every "
        "retained fact: each item must explicitly include order_id, originating "
        "lookup_order result reference, and the verified claim. Never merge two "
        "orders into an unattributed summary."
    )


def compact_with_provenance(input_path: Path, output_path: Path) -> dict:
    raw = json.loads(input_path.read_text(encoding="utf-8"))

    retained_facts: list[CompactionFact] = []
    for entry in raw.get("messages", []):
        if entry.get("tool") != "lookup_order":
            continue

        order_id = entry.get("order_id")
        fact = entry.get("summary")
        if not order_id or not fact:
            raise ValueError(f"Registro de lookup_order sem proveniência: {entry}")

        retained_facts.append(
            CompactionFact(
                order_id=order_id,
                origin_tool="lookup_order",
                fact=fact,
            )
        )

    payload = {
        "session_id": raw["session_id"],
        "customer_id": raw["customer_id"],
        "compaction_instruction": build_compaction_instruction(),
        "retained_facts": [asdict(item) for item in retained_facts],
    }

    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return payload


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {INPUT_PATH}. "
            "Crie session_orders_transcript.json na raiz antes de executar."
        )

    payload = compact_with_provenance(INPUT_PATH, OUTPUT_PATH)
    print(f"Resumo compactado salvo em: {OUTPUT_PATH}\n")
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()


# Sample input structure for session_orders_transcript.json:
# Resumo compactado salvo em: C:\Users\mrj84\Documents\Learning\Claude Architect Foundations\anthropic-architect-foundations\context_management_and_reliability\compacted_summary.json

# {
#   "session_id": "SES-7741",
#   "customer_id": "CUST-309",
#   "compaction_instruction": "Summarize earlier turns for compaction, but preserve provenance for every retained fact: each item must explicitly include order_id, originating lookup_order result reference, and the verified claim. Never merge two orders into an unattributed summary.",
#   "retained_facts": [
#     {
#       "order_id": "ORD-1001",
#       "origin_tool": "lookup_order",
#       "fact": "Item arrived damaged; eligible for return; $62.40 refund agreed."
#     },
#     {
#       "order_id": "ORD-1002",
#       "origin_tool": "lookup_order",
#       "fact": "Delivered intact; no refund requested."
#     }
#   ]
# }